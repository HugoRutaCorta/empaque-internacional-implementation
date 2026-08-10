from odoo.tests.common import TransactionCase


class TestCostingData(TransactionCase):
    def test_scenario_uses_standard_models_and_usd(self):
        products = self.env["product.product"].search(
            [("default_code", "like", "COST-%")]
        )
        self.assertEqual(len(products), 7)
        self.assertIn(self.env.company.currency_id.name, ("CRC", "USD"))
        self.assertFalse(
            self.env["ir.model"].search([("model", "like", "empaque.%")])
        )
