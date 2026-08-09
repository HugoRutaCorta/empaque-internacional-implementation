"""Configuración que depende de registros generados por Odoo y l10n_cr."""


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
    usd = env.ref("base.USD")
    if not usd.active:
        usd.active = True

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
