"""Configuración que depende de registros generados por Odoo y l10n_cr."""

import os

from odoo import Command


CURRENCY_ENVIRONMENT_VARIABLE = "EMPAQUE_CURRENCY"
CURRENCY_PARAMETER = "empaque_configuration.currency"
SUPPORTED_CURRENCIES = {"CRC", "USD"}
SIMULATED_ACCOUNTS = {
    "wip": ("0.113103", "Producción en proceso", "asset_current"),
    "wip_overhead": ("0.113104", "CIF en proceso", "asset_current"),
    "inventory_variation": (
        "0.113105",
        "Variación de inventario",
        "asset_current",
    ),
    "direct_labor": (
        "0.511306",
        "Mano de obra directa aplicada",
        "expense",
    ),
    "applied_overhead": ("0.511307", "CIF aplicado", "expense"),
    "manufacturing_variation": (
        "0.511308",
        "Variación de costos de fabricación",
        "expense",
    ),
}


def _account_by_code(env, code):
    account = env["account.account"].search(
        [
            ("code", "=", code),
            ("company_ids", "in", env.company.id),
        ],
        limit=1,
    )
    if not account:
        raise RuntimeError(f"No se encontró la cuenta estándar {code}")
    return account


def _ensure_account(env, code, name, account_type):
    accounts = env["account.account"].search(
        [
            ("code", "=", code),
            ("company_ids", "in", env.company.id),
        ],
        limit=2,
    )
    if len(accounts) > 1:
        raise RuntimeError(f"Existe más de una cuenta con el código {code}")
    if accounts:
        if accounts.account_type != account_type:
            raise RuntimeError(
                f"La cuenta {code} debe ser de tipo {account_type}, "
                f"pero es {accounts.account_type}"
            )
        return accounts
    return env["account.account"].with_company(env.company).create(
        {
            "name": name,
            "code": code,
            "account_type": account_type,
            "company_ids": [Command.link(env.company.id)],
        }
    )


def _ensure_simulated_accounts(env):
    return {
        key: _ensure_account(env, code, name, account_type)
        for key, (code, name, account_type) in SIMULATED_ACCOUNTS.items()
    }


def apply_configuration(env):
    parameters = env["ir.config_parameter"].sudo()
    requested_currency = os.environ.get(CURRENCY_ENVIRONMENT_VARIABLE)
    configured_currency = parameters.get_param(CURRENCY_PARAMETER)
    currency_name = requested_currency or configured_currency or "USD"
    if currency_name not in SUPPORTED_CURRENCIES:
        raise RuntimeError(f"Moneda no soportada: {currency_name}")

    currency = env.ref(f"base.{currency_name}")
    if not currency.active:
        currency.active = True

    company = env.company
    if company.currency_id != currency:
        posted_moves = env["account.move"].search_count(
            [("company_id", "=", company.id), ("state", "=", "posted")],
            limit=1,
        )
        if posted_moves:
            raise RuntimeError(
                "La moneda solo puede definirse sobre una base nueva sin "
                "asientos registrados"
            )
        company.currency_id = currency
    parameters.set_param(CURRENCY_PARAMETER, currency_name)

    accounts = _ensure_simulated_accounts(env)
    company.write(
        {
            "inventory_valuation": "real_time",
            "cost_method": "average",
            "inventory_period": "manual",
            "account_production_wip_account_id": accounts["wip"].id,
            "account_production_wip_overhead_account_id": accounts[
                "wip_overhead"
            ].id,
        }
    )

    settings = env["res.config.settings"].create(
        {
            "group_stock_multi_locations": True,
            "group_uom": True,
            "group_mrp_routings": True,
        }
    )
    settings.execute()

    kilogram = env.ref("uom.product_uom_kgm")
    kilogram.rounding = 0.0001
    precision = env["decimal.precision"].search(
        [("name", "=", "Product Unit")], limit=1
    )
    if precision:
        precision.digits = 4

    raw = env.ref("empaque_configuration.product_category_raw_material")
    finished = env.ref("empaque_configuration.product_category_finished_product")
    raw_valuation = _account_by_code(env, "0.113102")
    finished_valuation = _account_by_code(env, "0.113101")
    raw_expense = _account_by_code(env, "0.511302")
    finished_expense = _account_by_code(env, "0.511301")
    variation = accounts["inventory_variation"]
    raw_valuation.write(
        {
            "account_stock_variation_id": variation.id,
            "account_stock_expense_id": raw_expense.id,
        }
    )
    finished_valuation.write(
        {
            "account_stock_variation_id": variation.id,
            "account_stock_expense_id": finished_expense.id,
        }
    )
    raw.write(
        {
            "property_cost_method": "average",
            "property_valuation": "real_time",
            "property_stock_valuation_account_id": raw_valuation.id,
            "property_account_expense_categ_id": raw_expense.id,
        }
    )
    finished.write(
        {
            "property_cost_method": "average",
            "property_valuation": "real_time",
            "property_stock_valuation_account_id": finished_valuation.id,
            "property_account_expense_categ_id": finished_expense.id,
        }
    )

    production_locations = env["stock.location"].search(
        [("usage", "=", "production"), ("company_id", "=", company.id)]
    )
    if not production_locations:
        raise RuntimeError("No se encontró la ubicación estándar de producción")
    production_locations.write({"valuation_account_id": accounts["wip"].id})


def post_init_hook(env):
    apply_configuration(env)
