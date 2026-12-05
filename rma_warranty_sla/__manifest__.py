{
    "name": "Warranty & Technical Support (RMA + SLA)",
    "version": "18.0.1.0.0",  # Cambia 18.0 por 17.0 o 16.0 según tu versión de Odoo
    "category": "Services/Helpdesk",
    "summary": "Manage product warranties, RMA tickets, and SLA compliance tracking.",
    "description": """
Warranty & Technical Support (RMA + SLA)
========================================
Custom enterprise module for managing:
- Product warranties linked to serial numbers and customers.
- RMA technical support tickets with strict state workflows.
- Automated SLA deadline calculation and breach alerts via cron jobs.
- Role-based access control (Technician vs. Manager).
- QWeb PDF reception and delivery receipts.
    """,
    "author": "Edgar",
    "website": "https://github.com/TU_USUARIO/odoo-rma-warranty-sla",
    "license": "LGPL-3",
    "depends": [
        "base",
        "mail",
        "product",
    ],
    "data": [
        # "security/rma_security.xml",
        # "security/ir.model.access.csv",
        # "data/ir_sequence_data.xml",
        # "data/ir_cron_data.xml",
        # "views/product_template_views.xml",
        # "views/rma_warranty_views.xml",
        # "views/rma_sla_policy_views.xml",
        # "views/rma_ticket_views.xml",
        # "views/rma_menus.xml",
        # "report/rma_ticket_report.xml",
        # "report/rma_ticket_templates.xml",
    ],
    "installable": True,
    "application": True,
    "auto_install": False,
}
