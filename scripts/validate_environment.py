#!/usr/bin/env python3
"""Comprueba sin modificar la base el escenario seleccionado."""

from __future__ import annotations

import argparse
import subprocess
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DB_NAME = "empaque_internacional"


def sql(query: str) -> str:
    result = subprocess.run(
        (
            "docker", "compose", "exec", "-T", "db", "psql", "-U", "odoo",
            "-d", DB_NAME, "-At", "-v", "ON_ERROR_STOP=1", "-c", query,
        ),
        cwd=ROOT,
        check=True,
        text=True,
        capture_output=True,
    )
    return result.stdout.strip()


def expect(label: str, query: str, expected: str) -> None:
    actual = sql(query)
    if actual != expected:
        raise SystemExit(f"FALLÓ {label}: esperado={expected!r}, obtenido={actual!r}")
    print(f"OK  {label}: {actual}")


def expect_decimal(label: str, query: str, expected: str) -> None:
    actual = Decimal(sql(query))
    target = Decimal(expected)
    if actual != target:
        raise SystemExit(f"FALLÓ {label}: esperado={target}, obtenido={actual}")
    print(f"OK  {label}: {actual}")


def validate_common(module: str, other: str, currency: str) -> None:
    expect(
        "aplicación Contabilidad Enterprise",
        "SELECT count(*) FROM ir_module_module "
        "WHERE name='accountant' AND state='installed';",
        "1",
    )
    expect(
        "configuración y escenario instalados",
        "SELECT count(*) FROM ir_module_module "
        f"WHERE name IN ('empaque_configuration', '{module}') AND state='installed';",
        "2",
    )
    expect(
        "escenario alternativo ausente",
        f"SELECT count(*) FROM ir_module_module WHERE name='{other}' AND state='installed';",
        "0",
    )
    expect(
        "moneda común",
        "SELECT rc.name FROM res_company c JOIN res_currency rc ON rc.id=c.currency_id "
        "WHERE c.id=1;",
        currency,
    )
    expect(
        "modelos funcionales personalizados",
        "SELECT count(*) FROM ir_model WHERE model LIKE 'empaque.%';",
        "0",
    )
    expect(
        "política de valoración",
        "SELECT inventory_valuation || '|' || cost_method || '|' || inventory_period "
        "FROM res_company WHERE id=1;",
        "real_time|average|manual",
    )
    expect(
        "cuentas simuladas de costeo",
        "SELECT count(*) FROM account_account aa "
        "JOIN account_account_res_company_rel rel "
        "ON rel.account_account_id=aa.id "
        "WHERE rel.res_company_id=1 AND aa.code_store->>'1' IN "
        "('0.113103','0.113104','0.113105','0.511306','0.511307','0.511308');",
        "6",
    )
    expect(
        "cuentas WIP",
        "SELECT (wip.code_store->>'1') || '|' || "
        "(overhead.code_store->>'1') "
        "FROM res_company company "
        "JOIN account_account wip ON wip.id=company.account_production_wip_account_id "
        "JOIN account_account overhead "
        "ON overhead.id=company.account_production_wip_overhead_account_id "
        "WHERE company.id=1;",
        "0.113103|0.113104",
    )
    expect(
        "cuenta de la ubicación de producción",
        "SELECT count(*) FROM stock_location location "
        "JOIN account_account account ON account.id=location.valuation_account_id "
        "WHERE location.company_id=1 AND location.usage='production' "
        "AND account.code_store->>'1'='0.113103';",
        "1",
    )


def validate_minimal(currency: str) -> None:
    validate_common("empaque_validation", "empaque_costing", currency)
    expect("productos mínimos", "SELECT count(*) FROM product_template WHERE default_code LIKE 'VAL-%';", "2")
    expect("compra única", "SELECT count(*) FROM purchase_order WHERE partner_ref='VALIDATION-PO-001';", "1")
    expect("fabricación única", "SELECT count(*) FROM mrp_production WHERE origin='VALIDATION-MO-001';", "1")
    expect("venta única", "SELECT count(*) FROM sale_order WHERE client_order_ref='VALIDATION-SO-001';", "1")
    expect_decimal(
        "materia prima disponible",
        "SELECT SUM(sq.quantity) FROM stock_quant sq JOIN product_product pp ON pp.id=sq.product_id "
        "JOIN product_template pt ON pt.id=pp.product_tmpl_id JOIN stock_location sl ON sl.id=sq.location_id "
        "WHERE pt.default_code='VAL-MP-001' AND sl.usage='internal';",
        "60",
    )
    expect_decimal(
        "producto terminado disponible",
        "SELECT SUM(sq.quantity) FROM stock_quant sq JOIN product_product pp ON pp.id=sq.product_id "
        "JOIN product_template pt ON pt.id=pp.product_tmpl_id JOIN stock_location sl ON sl.id=sq.location_id "
        "WHERE pt.default_code='VAL-PT-001' AND sl.usage='internal';",
        "10",
    )


def validate_costing(currency: str) -> None:
    validate_common("empaque_costing", "empaque_validation", currency)
    expect("productos de costeo", "SELECT count(*) FROM product_template WHERE default_code LIKE 'COST-%';", "7")
    expect("compras del periodo", "SELECT count(*) FROM purchase_order WHERE partner_ref='COSTEO-COMPRA-2026-08';", "1")
    expect("fabricaciones del periodo", "SELECT count(*) FROM mrp_production WHERE origin LIKE 'COSTEO-OP-%';", "3")
    expect("ventas del periodo", "SELECT count(*) FROM sale_order WHERE client_order_ref='COSTEO-VENTA-2026-08';", "1")
    expect_decimal(
        "materia prima final",
        "SELECT SUM(sq.quantity) FROM stock_quant sq JOIN product_product pp ON pp.id=sq.product_id "
        "JOIN product_template pt ON pt.id=pp.product_tmpl_id JOIN stock_location sl ON sl.id=sq.location_id "
        "WHERE pt.default_code LIKE 'COST-MP-%' AND sl.usage='internal';",
        "190689.6400",
    )
    expect_decimal(
        "producto terminado final",
        "SELECT SUM(sq.quantity) FROM stock_quant sq JOIN product_product pp ON pp.id=sq.product_id "
        "JOIN product_template pt ON pt.id=pp.product_tmpl_id JOIN stock_location sl ON sl.id=sq.location_id "
        "WHERE pt.default_code LIKE 'COST-PT-%' AND sl.usage='internal';",
        "242625.3600",
    )
    expect_decimal("total comprado", "SELECT amount_untaxed FROM purchase_order WHERE partner_ref='COSTEO-COMPRA-2026-08';", "50925.00")
    expect_decimal("total vendido", "SELECT amount_untaxed FROM sale_order WHERE client_order_ref='COSTEO-VENTA-2026-08';", "630853.12")
    expect(
        "ajuste de redondeo trazable",
        "SELECT count(*) FROM account_move am "
        "WHERE am.ref='AJUSTE-REDONDEO-2026-08' AND am.state='posted' "
        "AND (SELECT SUM(aml.balance) FROM account_move_line aml "
        "WHERE aml.move_id=am.id)=0;",
        "1",
    )
    account_balance = (
        "SELECT ROUND(SUM(aml.balance), 2) FROM account_move_line aml "
        "JOIN account_move am ON am.id=aml.move_id "
        "JOIN account_account aa ON aa.id=aml.account_id "
        "WHERE am.state='posted' AND aa.code_store->>'1'='{code}';"
    )
    for label, code, expected in (
        ("inventario final de materia prima", "0.113102", "505502.75"),
        ("inventario final de producto terminado", "0.113101", "685140.66"),
        ("costo de venta", "0.511301", "420090.92"),
        ("mano de obra directa", "0.511306", "-951.57"),
        ("costos indirectos de fabricación", "0.511307", "-140695.73"),
    ):
        expect_decimal(label, account_balance.format(code=code), expected)
    expect_decimal(
        "margen del periodo",
        "SELECT ROUND("
        "-SUM(aml.balance) FILTER (WHERE aa.code_store->>'1'='0.410001') - "
        "SUM(aml.balance) FILTER (WHERE aa.code_store->>'1'='0.511301'), 2) "
        "FROM account_move_line aml "
        "JOIN account_move am ON am.id=aml.move_id "
        "JOIN account_account aa ON aa.id=aml.account_id "
        "WHERE am.state='posted' AND aa.code_store->>'1' IN ('0.410001','0.511301');",
        "210762.20",
    )


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("scenario", choices=("minimal", "costing"))
    parser.add_argument("--currency", choices=("USD", "CRC"), default="USD")
    args = parser.parse_args()
    if args.scenario == "minimal":
        validate_minimal(args.currency)
    else:
        validate_costing(args.currency)
    print("\nTodas las verificaciones finalizaron correctamente.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
