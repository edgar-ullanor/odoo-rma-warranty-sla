from odoo import fields, models


class ProductTemplate(models.Model):
    _inherit = "product.template"

    warranty_months = fields.Integer(
        string="Warranty Duration (Months)",
        default=12,
        help="Standard warranty period in months for this product.",
    )
