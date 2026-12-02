# Copyright (c) 2026, Jaypal and contributors
# For license information, please see license.txt

from __future__ import annotations

from datetime import timedelta

import frappe
from frappe.tests import IntegrationTestCase
from frappe.utils import now_datetime

from wa_rfq_automation.setup import BOT_USER, setup_rfq_automation
from wa_rfq_automation.whatsapp.debounce import _last_msg_key, flush_ready_batches


class TestDebounceAndGuardrails(IntegrationTestCase):
	def setUp(self) -> None:
		super().setUp()
		self.sender = "919999888877"
		self.wa_account = self._ensure_whatsapp_account()
		frappe.cache.delete_value(_last_msg_key(self.sender))

	def _ensure_whatsapp_account(self) -> str:
		existing = frappe.get_all("WhatsApp Account", limit=1, pluck="name")
		if existing:
			return existing[0]
		acc = frappe.get_doc(
			{
				"doctype": "WhatsApp Account",
				"account_name": "Test WA Account",
				"status": "Active",
				"url": "https://graph.facebook.com",
				"version": "v17.0",
				"phone_id": "1234567890",
				"business_id": "0987654321",
				"app_id": "1122334455",
				"webhook_verify_token": "test_token",
				"is_default_incoming": 1,
				"is_default_outgoing": 1,
			}
		)
		acc.insert(ignore_permissions=True)
		return acc.name

	def _insert_incoming_message(self, text: str, attach: str | None = None):
		doc = frappe.get_doc(
			{
				"doctype": "WhatsApp Message",
				"type": "Incoming",
				"from": self.sender,
				"message": text,
				"attach": attach,
				"whatsapp_account": self.wa_account,
			}
		)
		doc.insert(ignore_permissions=True)
		return doc

	def test_debounce_waits_60s_and_stitches_messages(self) -> None:
		m1 = self._insert_incoming_message("Hi, need quote for")
		m2 = self._insert_incoming_message("10x Steel Bolts")
		m3 = self._insert_incoming_message("Please share price", attach="/files/spec.pdf")

		# Before 60s silence window: 0 batches created
		flush_ready_batches()
		batches = frappe.get_all("WhatsApp RFQ Batch", filters={"whatsapp_number": self.sender})
		self.assertEqual(len(batches), 0)

		# Simulate 65 seconds elapsed since last message
		expired_ts = str(now_datetime() - timedelta(seconds=65))
		frappe.cache.set_value(_last_msg_key(self.sender), expired_ts, expires_in_sec=3600)

		flush_ready_batches()
		batches = frappe.get_all(
			"WhatsApp RFQ Batch",
			filters={"whatsapp_number": self.sender},
			fields=["name", "combined_message", "attachments", "status"],
		)
		self.assertEqual(len(batches), 1)
		batch = batches[0]
		self.assertEqual(batch.status, "Pending")
		self.assertIn("Hi, need quote for", batch.combined_message)
		self.assertIn("10x Steel Bolts", batch.combined_message)
		self.assertIn("Please share price", batch.combined_message)
		self.assertEqual(batch.attachments, "/files/spec.pdf")

		for msg_name in (m1.name, m2.name, m3.name):
			self.assertEqual(
				frappe.db.get_value("WhatsApp Message", msg_name, "custom_rfq_processed"),
				1,
			)

		# Idempotency: re-running flush_ready_batches must not create a duplicate batch
		flush_ready_batches()
		batches_after = frappe.get_all("WhatsApp RFQ Batch", filters={"whatsapp_number": self.sender})
		self.assertEqual(len(batches_after), 1)

	def test_rfq_bot_cannot_submit_quotation(self) -> None:
		setup_rfq_automation()

		company = frappe.get_all("Company", limit=1, pluck="name")
		if not company:
			self.skipTest("No Company configured on test site")

		item_code = "TEST-RFQ-ITEM-001"
		if not frappe.db.exists("Item", item_code):
			frappe.get_doc(
				{
					"doctype": "Item",
					"item_code": item_code,
					"item_name": "Test RFQ Bolt",
					"item_group": frappe.get_all("Item Group", limit=1, pluck="name")[0],
					"stock_uom": "Nos",
					"is_sales_item": 1,
				}
			).insert(ignore_permissions=True)

		customer_name = "Test RFQ Customer"
		if not frappe.db.exists("Customer", customer_name):
			frappe.get_doc(
				{
					"doctype": "Customer",
					"customer_name": customer_name,
					"customer_group": frappe.get_all("Customer Group", limit=1, pluck="name")[0],
					"territory": frappe.get_all("Territory", limit=1, pluck="name")[0],
				}
			).insert(ignore_permissions=True)

		frappe.set_user(BOT_USER)
		try:
			quotation = frappe.get_doc(
				{
					"doctype": "Quotation",
					"quotation_to": "Customer",
					"party_name": customer_name,
					"company": company[0],
					"custom_whatsapp_number": self.sender,
					"items": [{"item_code": item_code, "qty": 5, "rate": 100}],
				}
			)
			quotation.insert()
			self.assertEqual(quotation.docstatus, 0)

			with self.assertRaises(frappe.PermissionError):
				quotation.submit()
		finally:
			frappe.set_user("Administrator")

	def test_whatsapp_notification_condition(self) -> None:
		condition = "doc.custom_whatsapp_number and not doc.custom_whatsapp_sent"

		doc_ready = frappe._dict({"custom_whatsapp_number": "919999888877", "custom_whatsapp_sent": 0})
		doc_sent = frappe._dict({"custom_whatsapp_number": "919999888877", "custom_whatsapp_sent": 1})
		doc_no_number = frappe._dict({"custom_whatsapp_number": "", "custom_whatsapp_sent": 0})

		self.assertTrue(bool(frappe.safe_eval(condition, None, {"doc": doc_ready})))
		self.assertFalse(bool(frappe.safe_eval(condition, None, {"doc": doc_sent})))
		self.assertFalse(bool(frappe.safe_eval(condition, None, {"doc": doc_no_number})))
