# Copyright (c) 2026, Jaypal and contributors
# For license information, please see license.txt

from __future__ import annotations

import frappe
from frappe.permissions import add_permission, update_permission_property

BOT_ROLE = "RFQ Automation Bot"
BOT_USER = "rfq-bot@example.com"
AGENT_TITLE = "WhatsApp RFQ Processor"
TRIGGER_TITLE = "Process WhatsApp RFQ Batch"
INTERNAL_NOTIFICATION_NAME = "WhatsApp RFQ Review Alert"
WA_NOTIFICATION_NAME = "Quotation PDF Dispatch"
WA_TEMPLATE_NAME = "quotation_pdf_dispatch"

AGENT_INSTRUCTIONS = """You are an ERPNext RFQ processing assistant.

1. Use `read_records` to read the triggering `WhatsApp RFQ Batch` document.
2. Inspect `combined_message`. If it does not contain a product inquiry or quote request, update the `WhatsApp RFQ Batch` status to `Ignored` and stop.
3. Look up `Contact` by `whatsapp_number` (check `mobile_no` or `phone` or `Contact Phone`) to find a linked `Customer` (`Dynamic Link` with `link_doctype = 'Customer'`).
   - If a `Customer` is found, set `quotation_to = 'Customer'` and `party_name = <customer>`.
   - If no `Customer` is found, create a `Lead` with `lead_name = whatsapp_number` (or sender name if present in text) and `mobile_no = whatsapp_number`, then set `quotation_to = 'Lead'` and `party_name = <lead>`.
4. Extract requested items, quantities, and UOMs from `combined_message`. Call `match_erpnext_items` to resolve `item_code`.
   - Never invent or guess an `item_code`.
   - If an item cannot be confidently matched, prepend `[UNMAPPED ITEM: <original text>]` to `custom_raw_rfq_text`.
5. Check for an existing open Draft `Quotation` (`docstatus = 0`, `custom_whatsapp_number = whatsapp_number`, `creation >= 24 hours ago`).
   - If found, use `update` to append/update items and append the new RFQ text to `custom_raw_rfq_text`.
   - If not found, use `create` to insert a new Draft `Quotation` (`docstatus = 0`) with `custom_whatsapp_number`, `custom_raw_rfq_text`, and `custom_rfq_batch`.
6. Never submit a `Quotation`. Always leave `docstatus = 0` for human review.
7. Update the `WhatsApp RFQ Batch` with `linked_quotation` and `status = 'Processed'`. If an unrecoverable error occurs, set `status = 'Failed'` and record `error_log`."""

ROLE_PERMISSIONS: list[tuple[str, dict[str, int]]] = [
	("WhatsApp RFQ Batch", {"read": 1, "write": 1, "create": 0, "delete": 0}),
	("Contact", {"read": 1, "write": 0, "create": 0, "delete": 0}),
	("Customer", {"read": 1, "write": 0, "create": 0, "delete": 0}),
	("Item", {"read": 1, "write": 0, "create": 0, "delete": 0}),
	("Item Price", {"read": 1, "write": 0, "create": 0, "delete": 0}),
	("Account", {"read": 1, "write": 0, "create": 0, "delete": 0}),
	("Company", {"read": 1, "write": 0, "create": 0, "delete": 0}),
	("Price List", {"read": 1, "write": 0, "create": 0, "delete": 0}),
	("Lead", {"read": 1, "write": 1, "create": 1, "delete": 0}),
	("Quotation", {"read": 1, "write": 1, "create": 1, "delete": 0, "submit": 0, "cancel": 0}),
]


def setup_rfq_automation() -> None:
	"""Idempotently set up roles, permissions, service user, notifications, and Flow entities."""
	ensure_bot_role_and_permissions()
	ensure_bot_user()
	ensure_internal_notification()
	setup_flow_agent()
	setup_whatsapp_notification()


def ensure_bot_role_and_permissions() -> None:
	"""Create the RFQ Automation Bot role with strict non-submit permissions."""
	if not frappe.db.exists("Role", BOT_ROLE):
		frappe.get_doc({"doctype": "Role", "role_name": BOT_ROLE, "desk_access": 0}).insert(
			ignore_permissions=True
		)

	for doctype, perms in ROLE_PERMISSIONS:
		if not frappe.db.exists("DocType", doctype):
			continue
		add_permission(doctype, BOT_ROLE, 0)
		for perm_key, value in perms.items():
			update_permission_property(doctype, BOT_ROLE, 0, perm_key, value)


def ensure_bot_user() -> None:
	"""Create the restricted service user for the Flow Trigger."""
	if not frappe.db.exists("User", BOT_USER):
		user = frappe.get_doc(
			{
				"doctype": "User",
				"email": BOT_USER,
				"first_name": "RFQ",
				"last_name": "Automation Bot",
				"enabled": 1,
				"user_type": "System User",
				"send_welcome_email": 0,
			}
		)
		user.insert(ignore_permissions=True)
	else:
		user = frappe.get_doc("User", BOT_USER)

	existing_roles = {r.role for r in user.roles}
	changed = False
	for role_name in (BOT_ROLE, "Flow User"):
		if role_name not in existing_roles and frappe.db.exists("Role", role_name):
			user.append("roles", {"role": role_name})
			changed = True
	if changed:
		user.save(ignore_permissions=True)


def ensure_internal_notification() -> None:
	"""Create the internal ERPNext Notification alerting Sales Managers on new WhatsApp Draft Quotations."""
	if frappe.db.exists("Notification", INTERNAL_NOTIFICATION_NAME):
		return

	frappe.get_doc(
		{
			"doctype": "Notification",
			"name": INTERNAL_NOTIFICATION_NAME,
			"subject": "New WhatsApp RFQ Draft Quotation: {{ doc.name }}",
			"document_type": "Quotation",
			"event": "New",
			"channel": "System Notification",
			"condition": "doc.custom_whatsapp_number",
			"message": (
				"A new Draft Quotation {{ doc.name }} was created from WhatsApp number "
				"{{ doc.custom_whatsapp_number }}. Please review line items against "
				"Raw RFQ Text before submitting."
			),
			"recipients": [{"receiver_by_role": "Sales Manager"}],
		}
	).insert(ignore_permissions=True)


def setup_flow_agent(model: str | None = None) -> None:
	"""Create or update the Flow Agent and Flow Trigger if a Flow Model is configured."""
	resolved_model = model or _get_default_flow_model()
	if not resolved_model:
		frappe.logger().info(
			"wa_rfq_automation: Skipping Flow Agent setup because no Flow Model is configured yet."
		)
		return

	tool_names = [
		"frappe/read_records",
		"frappe/create",
		"frappe/update",
		"wa_rfq_automation/match_erpnext_items",
	]
	available_tools = [t for t in tool_names if frappe.db.exists("Flow Tool", t)]

	if not frappe.db.exists("Flow Agent", AGENT_TITLE):
		agent = frappe.get_doc(
			{
				"doctype": "Flow Agent",
				"title": AGENT_TITLE,
				"description": "Processes debounced WhatsApp RFQ batches into ERPNext Draft Quotations.",
				"enabled": 1,
				"model": resolved_model,
				"instructions": AGENT_INSTRUCTIONS,
				"tools": [{"tool": t} for t in available_tools],
			}
		)
		agent.insert(ignore_permissions=True)
	else:
		agent = frappe.get_doc("Flow Agent", AGENT_TITLE)
		agent.instructions = AGENT_INSTRUCTIONS
		agent.set("tools", [{"tool": t} for t in available_tools])
		agent.save(ignore_permissions=True)

	if not frappe.db.exists("Flow Trigger", TRIGGER_TITLE):
		frappe.get_doc(
			{
				"doctype": "Flow Trigger",
				"title": TRIGGER_TITLE,
				"enabled": 1,
				"agent": AGENT_TITLE,
				"event": "DocType Event",
				"target_doctype": "WhatsApp RFQ Batch",
				"doc_event": "after_insert",
				"run_as": BOT_USER,
				"prompt_template": (
					"Process WhatsApp RFQ Batch {{ doc.name }} from {{ doc.whatsapp_number }}."
				),
			}
		).insert(ignore_permissions=True)


def setup_whatsapp_notification() -> None:
	"""Create the outbound WhatsApp Notification if the Utility template exists."""
	if frappe.db.exists("WhatsApp Notification", WA_NOTIFICATION_NAME):
		return
	if not frappe.db.exists("WhatsApp Templates", WA_TEMPLATE_NAME):
		frappe.logger().info(
			f"wa_rfq_automation: Skipping WhatsApp Notification setup; template '{WA_TEMPLATE_NAME}' not found."
		)
		return

	frappe.get_doc(
		{
			"doctype": "WhatsApp Notification",
			"notification_name": WA_NOTIFICATION_NAME,
			"notification_type": "DocType Event",
			"reference_doctype": "Quotation",
			"doctype_event": "After Submit",
			"field_name": "custom_whatsapp_number",
			"condition": "doc.custom_whatsapp_number and not doc.custom_whatsapp_sent",
			"attach_document_print": 1,
			"header_type": "DOCUMENT",
			"set_property_after_alert": "custom_whatsapp_sent",
			"property_value": "1",
			"template": WA_TEMPLATE_NAME,
			"fields": [
				{"field_name": "customer_name"},
				{"field_name": "name"},
				{"field_name": "grand_total"},
				{"field_name": "valid_till"},
			],
		}
	).insert(ignore_permissions=True)


def _get_default_flow_model() -> str | None:
	models = frappe.get_all("Flow Model", limit=1, pluck="name")
	return models[0] if models else None
