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
        labor = self.env["mrp.workcenter"].search(
            [("name", "=", "Mano de obra directa")]
        )
        overhead = self.env["mrp.workcenter"].search(
            [("name", "=", "Costos indirectos de fabricación")]
        )
        self.assertEqual(labor.expense_account_id.code, "0.511306")
        self.assertEqual(overhead.expense_account_id.code, "0.511307")
