from dateutil.relativedelta import relativedelta
from odoo import api, fields, models


class RmaWarranty(models.Model):
    _name = "rma.warranty"
    _description = "Product Warranty"
    _rec_name = "serial_number"
    _order = "expiration_date desc"

    serial_number = fields.Char(string="Serial Number", required=True, copy=False)
    partner_id = fields.Many2one(
        comodel_name="res.partner",
        string="Customer",
        required=True,
    )
    product_id = fields.Many2one(
        comodel_name="product.product",
        string="Product",
        required=True,
    )
    purchase_date = fields.Date(
        string="Purchase Date",
        default=fields.Date.context_today,
        required=True,
    )
    expiration_date = fields.Date(
        string="Expiration Date",
        compute="_compute_expiration_date",
        store=True,
    )
    state = fields.Selection(
        selection=[
            ("active", "Active"),
            ("expired", "Expired"),
            ("void", "Void"),
        ],
        string="Status",
        default="active",
        required=True,
    )

    _sql_constraints = [
        (
            "serial_number_unique",
            "UNIQUE(serial_number)",
            "The serial number must be unique per warranty record.",
        )
    ]

    @api.depends("purchase_date", "product_id", "product_id.warranty_months")
    def _compute_expiration_date(self):
        for record in self:
            if record.purchase_date and record.product_id:
                months = record.product_id.warranty_months or 0
                record.expiration_date = record.purchase_date + relativedelta(months=months)
            else:
                record.expiration_date = False

    def action_void(self):
        self.write({"state": "void"})
