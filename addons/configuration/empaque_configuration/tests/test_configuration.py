from odoo.tests.common import TransactionCase


class TestEmpaqueConfiguration(TransactionCase):
    def test_configuration_uses_standard_models(self):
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
        self.assertTrue(
            self.env["account.tax"].search_count(
                [
                    ("name", "=", "0% Exento Exportación"),
                    ("type_tax_use", "=", "sale"),
                    ("company_id", "=", self.env.company.id),
                ]
            )
        )
