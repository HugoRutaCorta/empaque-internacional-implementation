#!/usr/bin/env python3
"""Comprueba, sin modificar la base, la configuración y el escenario mínimo."""

from __future__ import annotations

import subprocess
from decimal import Decimal
from pathlib import Path


ROOT = Path(__file__).resolve().parent.parent
DB_NAME = "empaque_validation"


def sql(query: str) -> str:
    result = subprocess.run(
        (
            "docker",
            "compose",
            "exec",
            "-T",
            "db",
            "psql",
            "-U",
            "odoo",
            "-d",
            DB_NAME,
            "-At",
            "-v",
            "ON_ERROR_STOP=1",
            "-c",
            query,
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


def main() -> int:
    expect(
        "módulos de la implementación instalados",
        "SELECT count(*) FROM ir_module_module "
        "WHERE name IN ('empaque_configuration', 'empaque_validation') "
        "AND state = 'installed';",
        "2",
    )
    expect(
        "categorías administradas por configuración",
        "SELECT count(*) FROM ir_model_data "
        "WHERE module = 'empaque_configuration' AND model = 'product.category';",
        "3",
    )
    expect(
        "modelos funcionales personalizados",
        "SELECT count(*) FROM ir_model WHERE model LIKE 'empaque.%';",
        "0",
    )
    expect(
        "compra de validación única",
        "SELECT count(*) FROM purchase_order "
        "WHERE partner_ref = 'VALIDATION-PO-001';",
        "1",
    )
    expect(
        "orden de fabricación única",
        "SELECT count(*) FROM mrp_production "
        "WHERE origin = 'VALIDATION-MO-001';",
        "1",
    )
    expect(
        "venta de validación única",
        "SELECT count(*) FROM sale_order "
        "WHERE client_order_ref = 'VALIDATION-SO-001';",
        "1",
    )
    expect(
        "flujo compra/recepción/factura",
        "SELECT po.state || '|' || sp.state || '|' || am.state "
        "FROM purchase_order po "
        "JOIN stock_picking sp ON sp.origin = po.name "
        "JOIN account_move am ON am.invoice_origin = po.name "
        "AND am.move_type = 'in_invoice' "
        "WHERE po.partner_ref = 'VALIDATION-PO-001';",
        "purchase|done|posted",
    )
    expect(
        "orden de fabricación terminada",
        "SELECT state FROM mrp_production WHERE origin = 'VALIDATION-MO-001';",
        "done",
    )
    expect(
        "flujo venta/entrega/factura",
        "SELECT so.state || '|' || sp.state || '|' || am.state "
        "FROM sale_order so "
        "JOIN stock_picking sp ON sp.origin = so.name "
        "JOIN account_move am ON am.invoice_origin = so.name "
        "AND am.move_type = 'out_invoice' "
        "WHERE so.client_order_ref = 'VALIDATION-SO-001';",
        "sale|done|posted",
    )
    expect_decimal(
        "materia prima disponible",
        "SELECT SUM(sq.quantity) FROM stock_quant sq "
        "JOIN product_product pp ON pp.id = sq.product_id "
        "JOIN product_template pt ON pt.id = pp.product_tmpl_id "
        "JOIN stock_location sl ON sl.id = sq.location_id "
        "WHERE pt.default_code = 'VAL-MP-001' AND sl.usage = 'internal';",
        "60",
    )
    expect_decimal(
        "producto terminado disponible",
        "SELECT SUM(sq.quantity) FROM stock_quant sq "
        "JOIN product_product pp ON pp.id = sq.product_id "
        "JOIN product_template pt ON pt.id = pp.product_tmpl_id "
        "JOIN stock_location sl ON sl.id = sq.location_id "
        "WHERE pt.default_code = 'VAL-PT-001' AND sl.usage = 'internal';",
        "10",
    )
    expect_decimal(
        "costo AVCO de materia prima",
        "SELECT (pp.standard_price->>'1')::numeric FROM product_product pp "
        "JOIN product_template pt ON pt.id = pp.product_tmpl_id "
        "WHERE pt.default_code = 'VAL-MP-001';",
        "1000",
    )
    expect_decimal(
        "costo unitario del producto terminado",
        "SELECT (pp.standard_price->>'1')::numeric FROM product_product pp "
        "JOIN product_template pt ON pt.id = pp.product_tmpl_id "
        "WHERE pt.default_code = 'VAL-PT-001';",
        "2300",
    )
    print("\nTodas las verificaciones finalizaron correctamente.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
