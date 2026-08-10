from odoo.tests.common import TransactionCase


class TestValidationData(TransactionCase):
    def test_company_uses_common_usd_configuration(self):
        self.assertIn(self.env.company.currency_id.name, ("CRC", "USD"))

    def test_validation_uses_only_standard_models(self):
        self.assertEqual(
            self.env.ref("empaque_validation.product_raw_template").default_code,
            "VAL-MP-001",
        )
        self.assertEqual(
            self.env.ref("empaque_validation.product_finished_template").default_code,
            "VAL-PT-001",
        )
        workcenter = self.env["mrp.workcenter"].search(
            [("name", "=", "Centro de trabajo de validación")]
        )
        self.assertEqual(workcenter.expense_account_id.code, "0.511306")
        self.assertFalse(self.env["ir.model"].search([("model", "like", "empaque.%")]))
