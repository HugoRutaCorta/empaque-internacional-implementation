"""Escenario mínimo construido exclusivamente con servicios estándar de Odoo."""

from odoo import fields


PURCHASE_REFERENCE = "VALIDATION-PO-001"
MANUFACTURING_ORIGIN = "VALIDATION-MO-001"
SALE_REFERENCE = "VALIDATION-SO-001"


def _one(recordset, label):
    if len(recordset) != 1:
        raise RuntimeError(f"{label}: se esperaba un registro y existen {len(recordset)}")
    return recordset


def _validate_picking(picking):
    if picking.state in ("done", "cancel"):
        return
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


def _ensure_bom(env, raw, finished):
    bom = env["mrp.bom"].search(
        [("product_tmpl_id", "=", finished.product_tmpl_id.id)], limit=2
    )
    if bom:
        return _one(bom, "Lista de materiales de validación")

    bom_uom_field = (
        "product_uom_id" if "product_uom_id" in env["mrp.bom"]._fields else "product_uom"
    )
    line_uom_field = (
        "product_uom_id"
        if "product_uom_id" in env["mrp.bom.line"]._fields
        else "product_uom"
    )
    bom = env["mrp.bom"].create(
        {
            "product_tmpl_id": finished.product_tmpl_id.id,
            "product_qty": 1.0,
            bom_uom_field: finished.uom_id.id,
            "bom_line_ids": [
                (
                    0,
                    0,
                    {
                        "product_id": raw.id,
                        "product_qty": 2.0,
                        line_uom_field: raw.uom_id.id,
                    },
                )
            ],
        }
    )

    direct_labor_expense = env["account.account"].search(
        [
            ("code", "=", "0.511306"),
            ("company_ids", "in", env.company.id),
        ],
        limit=1,
    )
    workcenter = env["mrp.workcenter"].search(
        [("name", "=", "Centro de trabajo de validación")], limit=1
    )
    values = {
        "name": "Centro de trabajo de validación",
        "company_id": env.company.id,
        "costs_hour": 6000.0,
    }
    if direct_labor_expense and "expense_account_id" in env["mrp.workcenter"]._fields:
        values["expense_account_id"] = direct_labor_expense.id
    if workcenter:
        workcenter.write(values)
    else:
        workcenter = env["mrp.workcenter"].create(values)
    env["mrp.routing.workcenter"].create(
        {
            "name": "Transformación de validación",
            "bom_id": bom.id,
            "workcenter_id": workcenter.id,
            "time_mode": "manual",
            "time_cycle_manual": 3.0,
            "cost_mode": "estimated",
        }
    )
    return bom


def _ensure_purchase(env, supplier, raw):
    order = env["purchase.order"].search(
        [
            ("partner_ref", "=", PURCHASE_REFERENCE),
            ("company_id", "=", env.company.id),
        ],
        limit=2,
    )
    if not order:
        line_uom_field = (
            "product_uom_id"
            if "product_uom_id" in env["purchase.order.line"]._fields
            else "product_uom"
        )
        order = env["purchase.order"].create(
            {
                "partner_id": supplier.id,
                "partner_ref": PURCHASE_REFERENCE,
                "order_line": [
                    (
                        0,
                        0,
                        {
                            "product_id": raw.id,
                            "product_qty": 100.0,
                            line_uom_field: raw.uom_id.id,
                            "price_unit": 1000.0,
                            "tax_ids": [(6, 0, [])],
                        },
                    )
                ],
            }
        )
    order = _one(order, "Compra de validación")
    if order.state in ("draft", "sent"):
        order.button_confirm()
    for picking in order.picking_ids:
        _validate_picking(picking)
    if not order.invoice_ids:
        order.action_create_invoice()
    invoice = _one(order.invoice_ids, "Factura de compra de validación")
    if invoice.state == "draft":
        invoice.invoice_date = fields.Date.context_today(invoice)
        invoice.action_post()
    return order


def _ensure_manufacturing(env, bom, finished):
    production = env["mrp.production"].search(
        [
            ("origin", "=", MANUFACTURING_ORIGIN),
            ("company_id", "=", env.company.id),
        ],
        limit=2,
    )
    if not production:
        uom_field = (
            "product_uom_id"
            if "product_uom_id" in env["mrp.production"]._fields
            else "product_uom"
        )
        production = env["mrp.production"].create(
            {
                "product_id": finished.id,
                "bom_id": bom.id,
                "product_qty": 20.0,
                uom_field: finished.uom_id.id,
                "origin": MANUFACTURING_ORIGIN,
            }
        )
    production = _one(production, "Orden de fabricación de validación")
    if production.state == "draft":
        production.action_confirm()
    if production.state not in ("done", "cancel"):
        production.action_assign()
        quantity_field = (
            "qty_producing"
            if "qty_producing" in production._fields
            else "quantity_producing"
        )
        production.write({quantity_field: 20.0})
        production.set_qty_producing()
        result = production.button_mark_done()
        if isinstance(result, dict) and result.get("res_model") and result.get("res_id"):
            wizard = env[result["res_model"]].browse(result["res_id"])
            if hasattr(wizard, "process"):
                wizard.process()
    if production.state != "done":
        raise RuntimeError("La orden de fabricación de validación no quedó terminada")
    return production


def _ensure_sale(env, customer, finished):
    order = env["sale.order"].search(
        [
            ("client_order_ref", "=", SALE_REFERENCE),
            ("company_id", "=", env.company.id),
        ],
        limit=2,
    )
    if not order:
        line_uom_field = (
            "product_uom_id"
            if "product_uom_id" in env["sale.order.line"]._fields
            else "product_uom"
        )
        order = env["sale.order"].create(
            {
                "partner_id": customer.id,
                "client_order_ref": SALE_REFERENCE,
                "order_line": [
                    (
                        0,
                        0,
                        {
                            "product_id": finished.id,
                            "product_uom_qty": 10.0,
                            line_uom_field: finished.uom_id.id,
                            "price_unit": 2500.0,
                            "tax_ids": [(6, 0, [])],
                        },
                    )
                ],
            }
        )
    order = _one(order, "Venta de validación")
    if order.state in ("draft", "sent"):
        order.action_confirm()
    for picking in order.picking_ids:
        _validate_picking(picking)
    if not order.invoice_ids:
        order._create_invoices()
    invoice = _one(order.invoice_ids, "Factura de venta de validación")
    if invoice.state == "draft":
        invoice.invoice_date = fields.Date.context_today(invoice)
        invoice.action_post()
    return order


def ensure_scenario(env):
    if env.company.currency_id.name not in ("CRC", "USD"):
        raise RuntimeError("El escenario mínimo requiere una moneda soportada")
    supplier = env.ref("empaque_validation.partner_supplier")
    customer = env.ref("empaque_validation.partner_customer")
    raw = env.ref("empaque_validation.product_raw_template").product_variant_id
    finished = env.ref(
        "empaque_validation.product_finished_template"
    ).product_variant_id

    bom = _ensure_bom(env, raw, finished)
    _ensure_purchase(env, supplier, raw)
    _ensure_manufacturing(env, bom, finished)
    _ensure_sale(env, customer, finished)
