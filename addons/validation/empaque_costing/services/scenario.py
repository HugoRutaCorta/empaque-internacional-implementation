"""Carga el periodo de costeo usando exclusivamente modelos estándar."""

from math import isclose


DATE_OPENING = "2026-08-01"
DATE_PURCHASE = "2026-08-02"
DATE_PRODUCTION = "2026-08-03"
DATE_SALE = "2026-08-04"

OPENING_RAW_VALUE = 461_309.15
OPENING_FINISHED_VALUE = 956_852.8827372456
LABOR_HOURLY_COST = 13.245742698422755
CIF_HOURLY_COST = 1_958.477670409651


def _one(records, label):
    if len(records) != 1:
        raise RuntimeError(f"{label}: se esperaba un registro y existen {len(records)}")
    return records


def _uom_field(model):
    return "product_uom_id" if "product_uom_id" in model._fields else "product_uom"


def _account_by_code(env, code):
    return _one(
        env["account.account"].search(
            [("code", "=", code), ("company_ids", "in", env.company.id)],
            limit=2,
        ),
        f"Cuenta {code}",
    )


def _products(env):
    refs = {
        "mp1": "product_raw_1",
        "mp2": "product_raw_2",
        "mp3": "product_raw_3",
        "mp4": "product_raw_4",
        "pt1": "product_finished_1",
        "pt2": "product_finished_2",
        "pt3": "product_finished_3",
    }
    products = {
        key: env.ref(f"empaque_costing.{xml_id}").product_variant_id
        for key, xml_id in refs.items()
    }
    opening_costs = {
        "mp1": 1.14,
        "mp2": 1.11,
        "mp3": 0.79,
        "mp4": 13.53,
        "pt1": 2.1536696437067548,
        "pt2": 2.3103081712273834,
        "pt3": 2.5901934396367743,
    }
    for key, cost in opening_costs.items():
        # The normal manual-price path stores product.value as Monetary and
        # rounds these opening unit costs to cents.  Opening inventory must
        # retain the source precision so AVCO can derive its unit cost from
        # each stock move's total value instead.
        products[key].with_company(env.company).with_context(
            disable_auto_revaluation=True
        ).write({"standard_price": cost})
    return products


def _locations(env):
    warehouse = env.ref("stock.warehouse0")
    parent = warehouse.lot_stock_id
    result = {"warehouse": warehouse}
    for key, name in (
        ("raw", "Costeo / Materia prima"),
        ("finished", "Costeo / Producto terminado"),
    ):
        location = env["stock.location"].search(
            [
                ("name", "=", name),
                ("location_id", "=", parent.id),
                ("company_id", "=", env.company.id),
            ],
            limit=2,
        )
        if not location:
            location = env["stock.location"].create(
                {
                    "name": name,
                    "location_id": parent.id,
                    "usage": "internal",
                    "company_id": env.company.id,
                }
            )
        result[key] = _one(location, f"Ubicación {name}")
    result["inventory"] = _one(
        env["stock.location"].search(
            [("usage", "=", "inventory"), ("company_id", "=", env.company.id)],
            limit=2,
        ),
        "Ubicación de ajuste de inventario",
    )
    return result


def _date_picking(picking, date):
    stamp = f"{date} 12:00:00"
    values = {"scheduled_date": stamp}
    if "date_done" in picking._fields:
        values["date_done"] = stamp
    picking.write(values)
    picking.move_ids.write({"date": stamp})


def _finish_picking(picking):
    if picking.state in ("done", "cancel"):
        return
    if picking.state == "draft":
        picking.action_confirm()
    picking.action_assign()
    for move in picking.move_ids.filtered(lambda item: item.state not in ("done", "cancel")):
        move.write({"quantity": move.product_uom_qty, "picked": True})
    result = picking.with_context(skip_sms=True).button_validate()
    if isinstance(result, dict) and result.get("res_model") and result.get("res_id"):
        wizard = picking.env[result["res_model"]].browse(result["res_id"])
        if hasattr(wizard, "process"):
            wizard.process()
    if picking.state != "done":
        raise RuntimeError(f"La transferencia {picking.name} no quedó terminada")


def _ensure_picking(env, *, origin, picking_type, source, destination, lines, date):
    picking = env["stock.picking"].search(
        [("origin", "=", origin), ("company_id", "=", env.company.id)],
        limit=2,
    )
    if not picking:
        picking = env["stock.picking"].create(
            {
                "picking_type_id": picking_type.id,
                "location_id": source.id,
                "location_dest_id": destination.id,
                "origin": origin,
                "scheduled_date": f"{date} 12:00:00",
                "company_id": env.company.id,
            }
        )
        move_uom = _uom_field(env["stock.move"])
        for product, quantity in lines:
            env["stock.move"].create(
                {
                    "picking_id": picking.id,
                    "product_id": product.id,
                    "product_uom_qty": quantity,
                    move_uom: product.uom_id.id,
                    "location_id": source.id,
                    "location_dest_id": destination.id,
                    "company_id": env.company.id,
                }
            )
    picking = _one(picking, f"Transferencia {origin}")
    _date_picking(picking, date)
    _finish_picking(picking)
    return picking


def _ensure_opening_entry(env):
    reference = "COSTEO-SALDOS-INICIALES-2026-08"
    move = env["account.move"].search(
        [
            ("move_type", "=", "entry"),
            ("ref", "=", reference),
            ("company_id", "=", env.company.id),
        ],
        limit=2,
    )
    if not move:
        journal = _one(
            env["account.journal"].search(
                [("type", "=", "general"), ("company_id", "=", env.company.id)],
                limit=1,
            ),
            "Diario de operaciones diversas",
        )
        raw = round(OPENING_RAW_VALUE, 2)
        finished = round(OPENING_FINISHED_VALUE, 2)
        move = env["account.move"].create(
            {
                "move_type": "entry",
                "journal_id": journal.id,
                "date": DATE_OPENING,
                "ref": reference,
                "line_ids": [
                    (0, 0, {"name": "Inventario inicial de materia prima", "account_id": _account_by_code(env, "0.113102").id, "debit": raw}),
                    (0, 0, {"name": "Inventario inicial de producto terminado", "account_id": _account_by_code(env, "0.113101").id, "debit": finished}),
                    (0, 0, {"name": "Contrapartida de saldos iniciales", "account_id": _account_by_code(env, "0.380001").id, "credit": raw + finished}),
                ],
            }
        )
    move = _one(move, "Asiento de saldos iniciales")
    if move.state == "draft":
        move.action_post()


def _ensure_opening_balances(env, products, locations):
    _ensure_picking(
        env,
        origin="COSTEO-SALDO-INICIAL-MP",
        picking_type=locations["warehouse"].in_type_id,
        source=locations["inventory"],
        destination=locations["raw"],
        lines=[
            (products["mp1"], 34_825),
            (products["mp2"], 41_250),
            (products["mp3"], 78_215),
            (products["mp4"], 23_210),
        ],
        date=DATE_OPENING,
    )
    _ensure_picking(
        env,
        origin="COSTEO-SALDO-INICIAL-PT",
        picking_type=locations["warehouse"].in_type_id,
        source=locations["inventory"],
        destination=locations["finished"],
        lines=[
            (products["pt1"], 102_385),
            (products["pt2"], 226_452),
            (products["pt3"], 82_301),
        ],
        date=DATE_OPENING,
    )
    env["product.product"].concat(*products.values())._update_standard_price()
    _ensure_opening_entry(env)


def _ensure_purchase(env, products, locations):
    reference = "COSTEO-COMPRA-2026-08"
    order = env["purchase.order"].search(
        [("partner_ref", "=", reference), ("company_id", "=", env.company.id)],
        limit=2,
    )
    if not order:
        line_uom = _uom_field(env["purchase.order.line"])
        order = env["purchase.order"].create(
            {
                "partner_id": env.ref("empaque_costing.partner_supplier").id,
                "partner_ref": reference,
                "date_order": f"{DATE_PURCHASE} 09:00:00",
                "company_id": env.company.id,
                "order_line": [
                    (0, 0, {"product_id": products["mp2"].id, "product_qty": 15_000, line_uom: products["mp2"].uom_id.id, "price_unit": 1.32, "tax_ids": [(6, 0, [])]}),
                    (0, 0, {"product_id": products["mp4"].id, "product_qty": 2_500, line_uom: products["mp4"].uom_id.id, "price_unit": 12.45, "tax_ids": [(6, 0, [])]}),
                ],
            }
        )
    order = _one(order, "Orden de compra del periodo")
    if order.state in ("draft", "sent"):
        order.button_confirm()
    for picking in order.picking_ids:
        picking.write({"location_dest_id": locations["raw"].id})
        picking.move_ids.write({"location_dest_id": locations["raw"].id})
        _date_picking(picking, DATE_PURCHASE)
        _finish_picking(picking)
    if not order.invoice_ids:
        order.action_create_invoice()
    invoice = _one(order.invoice_ids, "Factura de compra del periodo")
    if invoice.state == "draft":
        invoice.write({"invoice_date": DATE_PURCHASE, "invoice_date_due": DATE_PURCHASE, "ref": "COSTEO-FACTURA-COMPRA-2026-08"})
        invoice.action_post()
    if not isclose(invoice.amount_total, 50_925.0, abs_tol=0.01):
        raise RuntimeError(f"Factura de compra={invoice.amount_total}; esperado=50925")


def _ensure_workcenters(env):
    definitions = {
        "labor": ("Mano de obra directa", LABOR_HOURLY_COST, "0.511306"),
        "cif": (
            "Costos indirectos de fabricación",
            CIF_HOURLY_COST,
            "0.511307",
        ),
    }
    result = {}
    for key, (name, hourly_cost, expense_code) in definitions.items():
        workcenter = env["mrp.workcenter"].search(
            [("name", "=", name), ("company_id", "=", env.company.id)], limit=2
        )
        values = {"name": name, "company_id": env.company.id, "costs_hour": hourly_cost}
        if "expense_account_id" in env["mrp.workcenter"]._fields:
            values["expense_account_id"] = _account_by_code(
                env, expense_code
            ).id
        if workcenter:
            workcenter.write(values)
        else:
            workcenter = env["mrp.workcenter"].create(values)
        result[key] = _one(workcenter, f"Centro de trabajo {name}")
    return result


def _ensure_bom(env, product, products, workcenters):
    bom = env["mrp.bom"].search(
        [("product_tmpl_id", "=", product.product_tmpl_id.id), ("company_id", "=", env.company.id)],
        limit=2,
    )
    if bom:
        return _one(bom, f"Lista de materiales {product.default_code}")
    bom_uom = _uom_field(env["mrp.bom"])
    line_uom = _uom_field(env["mrp.bom.line"])
    bom = env["mrp.bom"].create(
        {
            "product_tmpl_id": product.product_tmpl_id.id,
            "product_qty": 1.0,
            bom_uom: product.uom_id.id,
            "company_id": env.company.id,
            "bom_line_ids": [
                (0, 0, {"product_id": products[key].id, "product_qty": ratio, line_uom: products[key].uom_id.id})
                for key, ratio in (("mp1", 0.46), ("mp2", 0.28), ("mp3", 0.22), ("mp4", 0.04))
            ],
        }
    )
    for sequence, (name, workcenter) in enumerate(
        (("Mano de obra directa", workcenters["labor"]), ("Costos indirectos de fabricación", workcenters["cif"])),
        start=1,
    ):
        env["mrp.routing.workcenter"].create(
            {"name": name, "bom_id": bom.id, "workcenter_id": workcenter.id, "sequence": sequence, "time_mode": "manual", "time_cycle_manual": 1.0, "cost_mode": "estimated"}
        )
    return bom


def _finish_production(production):
    if production.state == "draft":
        production.action_confirm()
    if production.state in ("done", "cancel"):
        return
    production.action_assign()
    quantity_field = "qty_producing" if "qty_producing" in production._fields else "quantity_producing"
    production.write({quantity_field: production.product_qty})
    production.set_qty_producing()
    production.workorder_ids.write({"duration_expected": production.product_qty, "duration": production.product_qty})
    result = production.button_mark_done()
    if isinstance(result, dict) and result.get("res_model") and result.get("res_id"):
        wizard = production.env[result["res_model"]].browse(result["res_id"])
        if hasattr(wizard, "process"):
            wizard.process()
    if production.state != "done":
        raise RuntimeError(f"La fabricación {production.name} no quedó terminada")


def _ensure_manufacturing(env, products, locations):
    workcenters = _ensure_workcenters(env)
    boms = {
        "pt1": _ensure_bom(env, products["pt1"], products, workcenters),
        "pt3": _ensure_bom(env, products["pt3"], products, workcenters),
    }
    production_uom = _uom_field(env["mrp.production"])
    for origin, product_key, quantity in (
        ("COSTEO-OP-01", "pt1", 1_386.52),
        ("COSTEO-OP-02", "pt1", 522.01),
        ("COSTEO-OP-03", "pt3", 2_401.83),
    ):
        production = env["mrp.production"].search(
            [("origin", "=", origin), ("company_id", "=", env.company.id)], limit=2
        )
        if not production:
            product = products[product_key]
            production = env["mrp.production"].create(
                {"product_id": product.id, "bom_id": boms[product_key].id, "product_qty": quantity, production_uom: product.uom_id.id, "location_src_id": locations["raw"].id, "location_dest_id": locations["finished"].id, "origin": origin, "date_start": f"{DATE_PRODUCTION} 08:00:00", "company_id": env.company.id}
            )
        production = _one(production, f"Orden {origin}")
        moves = production.move_raw_ids | production.move_finished_ids
        moves.write({"date": f"{DATE_PRODUCTION} 12:00:00"})
        _finish_production(production)
    (products["pt1"] | products["pt3"])._update_standard_price()


def _ensure_sale(env, products, locations):
    reference = "COSTEO-VENTA-2026-08"
    order = env["sale.order"].search(
        [("client_order_ref", "=", reference), ("company_id", "=", env.company.id)],
        limit=2,
    )
    if not order:
        line_uom = _uom_field(env["sale.order.line"])
        order = env["sale.order"].create(
            {
                "partner_id": env.ref("empaque_costing.partner_customer").id,
                "client_order_ref": reference,
                "date_order": f"{DATE_SALE} 09:00:00",
                "company_id": env.company.id,
                "order_line": [
                    (0, 0, {"product_id": products["pt2"].id, "product_uom_qty": 155_220, line_uom: products["pt2"].uom_id.id, "price_unit": 3.47, "tax_ids": [(6, 0, [])]}),
                    (0, 0, {"product_id": products["pt3"].id, "product_uom_qty": 17_603, line_uom: products["pt3"].uom_id.id, "price_unit": 5.24, "tax_ids": [(6, 0, [])]}),
                ],
            }
        )
    order = _one(order, "Orden de venta del periodo")
    if order.state in ("draft", "sent"):
        order.action_confirm()
    for picking in order.picking_ids:
        picking.write({"location_id": locations["finished"].id})
        picking.move_ids.write({"location_id": locations["finished"].id})
        _date_picking(picking, DATE_SALE)
        _finish_picking(picking)
    if not order.invoice_ids:
        order._create_invoices()
    invoice = _one(order.invoice_ids, "Factura de venta del periodo")
    if invoice.state == "draft":
        invoice.write({"invoice_date": DATE_SALE, "invoice_date_due": DATE_SALE, "ref": "COSTEO-FACTURA-VENTA-2026-08"})
        invoice.action_post()
    if not isclose(invoice.amount_untaxed, 630_853.12, abs_tol=0.01):
        raise RuntimeError(f"Factura de venta={invoice.amount_untaxed}; esperado=630853.12")


def _ensure_rounding_reconciliation(env):
    """Reconcile Odoo's per-move rounding with the period totals.

    The source workbook keeps more than two decimals while accumulating costs
    and rounds only the final totals. Odoo posts every stock and work-center
    movement in the company currency, so four one-cent residuals remain. This
    is a normal, visible journal entry; it does not change quantities or hide a
    difference in a custom report.
    """
    reference = "AJUSTE-REDONDEO-2026-08"
    move = env["account.move"].search(
        [
            ("move_type", "=", "entry"),
            ("ref", "=", reference),
            ("company_id", "=", env.company.id),
        ],
        limit=2,
    )
    if not move:
        journal = _one(
            env["account.journal"].search(
                [("type", "=", "general"), ("company_id", "=", env.company.id)],
                limit=1,
            ),
            "Diario de operaciones diversas",
        )
        move = env["account.move"].create(
            {
                "move_type": "entry",
                "journal_id": journal.id,
                "date": DATE_SALE,
                "ref": reference,
                "line_ids": [
                    (0, 0, {"name": "Redondeo de materia prima", "account_id": _account_by_code(env, "0.113102").id, "debit": 0.01}),
                    (0, 0, {"name": "Redondeo de mano de obra", "account_id": _account_by_code(env, "0.511306").id, "credit": 0.01}),
                    (0, 0, {"name": "Redondeo de producto terminado", "account_id": _account_by_code(env, "0.113101").id, "debit": 0.01}),
                    (0, 0, {"name": "Redondeo de costo de venta", "account_id": _account_by_code(env, "0.511301").id, "credit": 0.01}),
                ],
            }
        )
    move = _one(move, "Ajuste de redondeo del periodo")
    if move.state == "draft":
        move.action_post()


def _validate_ledger_totals(env):
    expected = {
        "0.113101": 685_140.66,
        "0.113102": 505_502.75,
        "0.511301": 420_090.92,
        "0.511306": -951.57,
        "0.511307": -140_695.73,
    }
    for code, target in expected.items():
        account = _account_by_code(env, code)
        lines = env["account.move.line"].search(
            [("account_id", "=", account.id), ("parent_state", "=", "posted")]
        )
        actual = round(sum(lines.mapped("balance")), 2)
        if not isclose(actual, target, abs_tol=0.001):
            raise RuntimeError(
                f"Saldo contable {code}={actual:.2f}; esperado={target:.2f}"
            )


def ensure_scenario(env):
    if env.company.currency_id.name not in ("CRC", "USD"):
        raise RuntimeError("El escenario de costeo requiere una moneda soportada")
    products = _products(env)
    locations = _locations(env)
    _ensure_opening_balances(env, products, locations)
    _ensure_purchase(env, products, locations)
    _ensure_manufacturing(env, products, locations)
    _ensure_sale(env, products, locations)
    _ensure_rounding_reconciliation(env)
    _validate_ledger_totals(env)
