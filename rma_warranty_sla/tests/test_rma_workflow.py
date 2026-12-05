from datetime import timedelta
from dateutil.relativedelta import relativedelta
from odoo import fields
from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase, tagged


@tagged("post_install", "-at_install")
class TestRmaWorkflow(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create({"name": "Test Customer"})
        cls.product = cls.env["product.product"].create({
            "name": "Test Laptop",
            "warranty_months": 12,
        })
        cls.sla_policy = cls.env["rma.sla.policy"].create({
            "name": "Test SLA 24h",
            "priority": "2",
            "response_hours": 2.0,
            "resolution_hours": 24.0,
        })
        cls.warranty = cls.env["rma.warranty"].create({
            "serial_number": "SN-TEST-001",
            "partner_id": cls.partner.id,
            "product_id": cls.product.id,
            "purchase_date": fields.Date.context_today(cls.env.user),
        })

    def test_01_warranty_expiration_computation(self):
        expected_date = self.warranty.purchase_date + relativedelta(months=12)
        self.assertEqual(self.warranty.expiration_date, expected_date)

    def test_02_block_ticket_on_void_warranty(self):
        self.warranty.action_void()
        ticket = self.env["rma.ticket"].create({
            "warranty_id": self.warranty.id,
            "sla_policy_id": self.sla_policy.id,
            "reported_issue": "Screen not turning on",
        })
        with self.assertRaises(UserError):
            ticket.action_receive()

    def test_03_ticket_workflow_and_diagnosis_validation(self):
        ticket = self.env["rma.ticket"].create({
            "warranty_id": self.warranty.id,
            "sla_policy_id": self.sla_policy.id,
            "reported_issue": "Battery drains quickly",
        })
        ticket.action_receive()
        self.assertEqual(ticket.state, "received")
        self.assertTrue(ticket.deadline_date)

        ticket.action_start_diagnosis()
        ticket.action_start_repair()

        with self.assertRaises(UserError):
            ticket.action_mark_ready()

        ticket.diagnosis = "Replaced defective battery cell."
        ticket.action_mark_ready()
        self.assertEqual(ticket.state, "ready")

        ticket.action_deliver()
        self.assertEqual(ticket.state, "delivered")

    def test_04_sla_breach_cron(self):
        ticket = self.env["rma.ticket"].create({
            "warranty_id": self.warranty.id,
            "sla_policy_id": self.sla_policy.id,
            "reported_issue": "Keyboard failure",
        })
        ticket.action_receive()
        ticket.deadline_date = fields.Datetime.now() - timedelta(hours=2)

        self.env["rma.ticket"]._cron_check_sla_breaches()
        self.assertTrue(ticket.is_sla_breached)
