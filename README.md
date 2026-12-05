# Odoo 18: Warranty & Technical Support (RMA + SLA)

Custom Odoo 18 enterprise module designed to manage product warranties, Return Merchandise Authorization (RMA) technical support tickets, and automated Service Level Agreement (SLA) compliance tracking.

## Key Features

- **Product Warranty Inheritance:** Extends `product.template` with configurable warranty periods (in months) and automatic expiration date computation.
- **Unique Serial Tracking:** Enforces SQL-level uniqueness per serial number (`rma.warranty`) and blocks ticket reception on expired or void warranties.
- **RMA Ticket State Machine:** Structured workflow (`Draft` -> `Received` -> `In Diagnosis` -> `In Repair` -> `Ready for Delivery` -> `Delivered`) with mandatory technical diagnosis validation before completion.
- **Automated SLA Engine:** Calculates resolution deadlines upon equipment reception and runs an hourly Scheduled Action (`ir.cron`) to flag breached tickets and post automated alerts in the Chatter.
- **Role-Based Access Control (RBAC):** Separates permissions and record rules between `Technician` (own/unassigned tickets, no deletion) and `Manager` (full visibility, SLA configuration, warranty voiding).
- **QWeb PDF Reporting:** Generates printable reception and delivery receipts directly from the ticket form.
- **Automated Unit Tests:** Includes `TransactionCase` test suite covering expiration logic, state validations, and SLA breach detection.

## Architecture

- `product.template` (inherited): Adds `warranty_months`.
- `rma.sla.policy`: Defines response/resolution hours by priority.
- `rma.warranty`: Links customers, products, serial numbers, and computed expiration dates.
- `rma.ticket`: Inherits `mail.thread` and `mail.activity.mixin` for full auditability and Chatter integration.

## Installation

1. Clone this repository into your Odoo custom addons directory:
   ```bash
   git clone [https://github.com/edgarG1999/odoo-rma-warranty-sla.git](https://github.com/edgarG1999/odoo-rma-warranty-sla.git)
