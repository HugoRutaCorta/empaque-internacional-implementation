from odoo.tests.common import TransactionCase


class TestEmpaqueConfiguration(TransactionCase):
    def _account(self, code):
        return self.env["account.account"].search(
            [("code", "=", code), ("company_ids", "in", self.env.company.id)]
        )

    def test_configuration_uses_standard_models(self):
        self.assertEqual(
            self.env["ir.module.module"].search(
                [("name", "=", "accountant")], limit=1
            ).state,
            "installed",
        )
        raw = self.env.ref(
            "empaque_configuration.product_category_raw_material"
        )
        finished = self.env.ref(
            "empaque_configuration.product_category_finished_product"
        )
        self.assertEqual(raw.property_cost_method, "average")
        self.assertEqual(finished.property_cost_method, "average")
        self.assertEqual(raw.property_valuation, "real_time")
        self.assertEqual(finished.property_valuation, "real_time")
        self.assertEqual(self.env.company.inventory_valuation, "real_time")
        self.assertEqual(self.env.company.cost_method, "average")
        self.assertEqual(self.env.company.inventory_period, "manual")
        self.assertEqual(self.env.ref("uom.product_uom_kgm").rounding, 0.0001)
        self.assertTrue(
            self.env["res.groups"]._is_feature_enabled("uom.group_uom")
        )
        self.assertTrue(
            self.env["res.groups"]._is_feature_enabled(
                "mrp.group_mrp_routings"
            )
        )
        self.assertTrue(self.env.company.currency_id.active)
        configured_currency = self.env["ir.config_parameter"].sudo().get_param(
            "empaque_configuration.currency"
        )
        self.assertIn(configured_currency, ("CRC", "USD"))
        self.assertEqual(self.env.company.currency_id.name, configured_currency)
        expected_accounts = {
            "0.113103": "asset_current",
            "0.113104": "asset_current",
            "0.113105": "asset_current",
            "0.511306": "expense",
            "0.511307": "expense",
            "0.511308": "expense",
        }
        for code, account_type in expected_accounts.items():
            account = self._account(code)
            self.assertEqual(len(account), 1)
            self.assertEqual(account.account_type, account_type)

        wip = self._account("0.113103")
        wip_overhead = self._account("0.113104")
        variation = self._account("0.113105")
        self.assertEqual(self.env.company.account_production_wip_account_id, wip)
        self.assertEqual(
            self.env.company.account_production_wip_overhead_account_id,
            wip_overhead,
        )
        self.assertEqual(
            raw.property_stock_valuation_account_id.account_stock_variation_id,
            variation,
        )
        self.assertEqual(
            finished.property_stock_valuation_account_id.account_stock_variation_id,
            variation,
        )
        production_locations = self.env["stock.location"].search(
            [
                ("usage", "=", "production"),
                ("company_id", "=", self.env.company.id),
            ]
        )
        self.assertTrue(production_locations)
        self.assertEqual(production_locations.mapped("valuation_account_id"), wip)
        self.assertTrue(
            self.env["account.tax"].search_count(
                [
                    ("name", "=", "0% Exento Exportación"),
                    ("type_tax_use", "=", "sale"),
                    ("company_id", "=", self.env.company.id),
                ]
            )
        )
