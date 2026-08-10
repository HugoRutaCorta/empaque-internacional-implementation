{
    "name": "Empaque Internacional - Escenario de costeo",
    "summary": "Datos y operaciones del periodo de costeo para validación",
    "version": "19.0.1.0.0",
    "author": "Ruta Corta",
    "license": "LGPL-3",
    "depends": [
        "empaque_configuration",
        "mrp_account_enterprise",
        "mrp_workorder_hr_account",
        "stock_accountant",
    ],
    "data": ["data/master_data.xml"],
    "post_init_hook": "post_init_hook",
    "installable": True,
    "application": False,
}
