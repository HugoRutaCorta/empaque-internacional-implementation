from odoo import SUPERUSER_ID, api


def migrate(cr, version):
    from odoo.addons.empaque_configuration.hooks import apply_configuration

    apply_configuration(api.Environment(cr, SUPERUSER_ID, {}))
