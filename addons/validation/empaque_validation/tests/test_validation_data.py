from odoo.tests.common import TransactionCase


class TestValidationData(TransactionCase):
    def test_validation_uses_only_standard_models(self):
        self.assertEqual(
            self.env.ref("empaque_validation.product_raw_template").default_code,
            "VAL-MP-001",
        )
        self.assertEqual(
            self.env.ref("empaque_validation.product_finished_template").default_code,
            "VAL-PT-001",
        )
        self.assertFalse(self.env["ir.model"].search([("model", "like", "empaque.%")]))
