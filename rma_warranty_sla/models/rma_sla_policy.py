from odoo import fields, models


class RmaSlaPolicy(models.Model):
    _name = "rma.sla.policy"
    _description = "RMA SLA Policy"
    _order = "priority desc, id"

    name = fields.Char(string="Policy Name", required=True)
    priority = fields.Selection(
        selection=[
            ("0", "Low"),
            ("1", "Medium"),
            ("2", "High"),
            ("3", "Critical"),
        ],
        string="Priority",
        default="1",
        required=True,
    )
    response_hours = fields.Float(
        string="Response Time (Hours)",
        default=4.0,
        required=True,
    )
    resolution_hours = fields.Float(
        string="Resolution Time (Hours)",
        default=48.0,
        required=True,
    )
    active = fields.Boolean(default=True)
