"""Configuración que depende de registros generados por Odoo y l10n_cr."""

import os


CURRENCY_ENVIRONMENT_VARIABLE = "EMPAQUE_CURRENCY"
CURRENCY_PARAMETER = "empaque_configuration.currency"
SUPPORTED_CURRENCIES = {"CRC", "USD"}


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
    raw.write(
        {
            "property_cost_method": "average",
            "property_valuation": "real_time",
            "property_stock_valuation_account_id": _account_by_code(
                env, "0.113102"
            ).id,
            "property_account_expense_categ_id": _account_by_code(
                env, "0.511302"
            ).id,
        }
    )
    finished.write(
        {
            "property_cost_method": "average",
            "property_valuation": "real_time",
            "property_stock_valuation_account_id": _account_by_code(
                env, "0.113101"
            ).id,
            "property_account_expense_categ_id": _account_by_code(
                env, "0.511301"
            ).id,
        }
    )


def post_init_hook(env):
    apply_configuration(env)
