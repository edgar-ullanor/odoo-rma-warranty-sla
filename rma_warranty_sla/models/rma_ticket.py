from datetime import timedelta
from odoo import _, api, fields, models
from odoo.exceptions import UserError


class RmaTicket(models.Model):
    _name = "rma.ticket"
    _description = "RMA Technical Support Ticket"
    _inherit = ["mail.thread", "mail.activity.mixin"]
    _order = "create_date desc"

    name = fields.Char(
        string="Ticket Reference",
        required=True,
        copy=False,
        readonly=True,
        default=lambda self: _("New"),
    )
    warranty_id = fields.Many2one(
        comodel_name="rma.warranty",
        string="Warranty / Serial",
        required=True,
        tracking=True,
    )
    partner_id = fields.Many2one(
        related="warranty_id.partner_id",
        string="Customer",
        store=True,
        readonly=True,
    )
    product_id = fields.Many2one(
        related="warranty_id.product_id",
        string="Product",
        store=True,
        readonly=True,
    )
    sla_policy_id = fields.Many2one(
        comodel_name="rma.sla.policy",
        string="SLA Policy",
        required=True,
        tracking=True,
    )
    technician_id = fields.Many2one(
        comodel_name="res.users",
        string="Assigned Technician",
        tracking=True,
    )
    deadline_date = fields.Datetime(
        string="SLA Deadline",
        readonly=True,
        tracking=True,
    )
    is_sla_breached = fields.Boolean(
        string="SLA Breached",
        default=False,
        readonly=True,
        tracking=True,
    )
    reported_issue = fields.Text(string="Reported Issue", required=True)
    diagnosis = fields.Text(string="Technical Diagnosis")
    state = fields.Selection(
        selection=[
            ("draft", "Draft"),
            ("received", "Received"),
            ("diagnosing", "In Diagnosis"),
            ("repairing", "In Repair"),
            ("ready", "Ready for Delivery"),
            ("delivered", "Delivered"),
            ("cancelled", "Cancelled"),
        ],
        string="Status",
        default="draft",
        required=True,
        tracking=True,
    )

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get("name", _("New")) == _("New"):
                vals["name"] = self.env["ir.sequence"].next_by_code("rma.ticket") or _("New")
        return super().create(vals_list)

    def action_receive(self):
        for ticket in self:
            if ticket.warranty_id.state != "active":
                raise UserError(_("Cannot open an RMA ticket for an expired or void warranty."))
            if ticket.warranty_id.expiration_date and ticket.warranty_id.expiration_date < fields.Date.context_today(self):
                ticket.warranty_id.state = "expired"
                raise UserError(_("The selected warranty has expired."))

            hours = ticket.sla_policy_id.resolution_hours
            ticket.write({
                "state": "received",
                "deadline_date": fields.Datetime.now() + timedelta(hours=hours),
            })

    def action_start_diagnosis(self):
        self.write({"state": "diagnosing"})

    def action_start_repair(self):
        self.write({"state": "repairing"})

    def action_mark_ready(self):
        for ticket in self:
            if not ticket.diagnosis:
                raise UserError(_("You must enter a technical diagnosis before marking the ticket as ready."))
            ticket.write({"state": "ready"})

    def action_deliver(self):
        self.write({"state": "delivered"})

    def action_cancel(self):
        self.write({"state": "cancelled"})

    @api.model
    def _cron_check_sla_breaches(self):
        now = fields.Datetime.now()
        open_tickets = self.search([
            ("state", "in", ["received", "diagnosing", "repairing"]),
            ("deadline_date", "<", now),
            ("is_sla_breached", "=", False),
        ])
        for ticket in open_tickets:
            ticket.is_sla_breached = True
            ticket.message_post(
                body=_("SLA Alert: This ticket has exceeded its resolution deadline."),
                message_type="notification",
            )
