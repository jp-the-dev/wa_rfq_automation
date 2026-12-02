# WA RFQ Automation

Automates inbound WhatsApp RFQs (`frappe_whatsapp`) through a 60-second debounce window into **Frappe Flow** to create ERPNext Draft `Quotation`s (`docstatus = 0`), with human review and outbound PDF dispatch via `WhatsApp Notification`.

## Components

- **DocType:** `WhatsApp RFQ Batch` (`whatsapp_number`, `combined_message`, `attachments`, `status`, `linked_quotation`, `error_log`).
- **Custom Fields:**
  - `WhatsApp Message`: `custom_rfq_processed`
  - `Quotation`: `custom_whatsapp_number`, `custom_raw_rfq_text`, `custom_whatsapp_sent`, `custom_rfq_batch`
- **Debounce Layer:** `wa_rfq_automation.whatsapp.debounce` (`on_incoming_message` + 1-minute cron `flush_ready_batches`).
- **Flow `@tool`:** `wa_rfq_automation.flow.tools.match_erpnext_items`.
- **Service User & Role:** `rfq-bot@example.com` (`RFQ Automation Bot` + `Flow User`) with `Create`/`Write` on `Quotation` and `Lead`, and **no `Submit` permission**.

## Post-Install Configuration

1. **Frappe Flow Model:** Configure a `Flow Provider` and `Flow Model` in Desk, then run:
   ```bash
   bench --site <site> execute wa_rfq_automation.setup.setup_flow_agent
   ```
   This creates the `WhatsApp RFQ Processor` `Flow Agent` and `Process WhatsApp RFQ Batch` `Flow Trigger`.

2. **Outbound `WhatsApp Notification`:**
   - Ensure the Meta-approved Utility template `quotation_pdf_dispatch` (with a **Document** header and body variables `{{1}}=customer_name`, `{{2}}=name`, `{{3}}=grand_total`, `{{4}}=valid_till`) is synced in `WhatsApp Templates`.
   - Run:
     ```bash
     bench --site <site> execute wa_rfq_automation.setup.setup_whatsapp_notification
     ```
   - Or create it manually in `WhatsApp Notification`:
     - **Reference DocType:** `Quotation`
     - **Event:** `After Submit`
     - **Field Name:** `custom_whatsapp_number`
     - **Condition:** `doc.custom_whatsapp_number and not doc.custom_whatsapp_sent`
     - **Attach Document Print:** `1` (Print Format: `Standard`)
     - **Set Property After Alert:** `custom_whatsapp_sent = 1`
     - **Template:** `quotation_pdf_dispatch`
