# Copyright (c) 2026, Jaypal and contributors
# For license information, please see license.txt

from __future__ import annotations

import frappe
from frappe.query_builder import DocType
from frappe.query_builder.functions import Coalesce
from frappe.utils import get_datetime, now_datetime

DEBOUNCE_SECONDS = 60
LAST_MSG_TTL_SECONDS = 86400
LOCK_TIMEOUT_SECONDS = 30


def on_incoming_message(doc, method: str | None = None) -> None:
	"""Record the latest incoming message timestamp per sender in Redis."""
	if doc.type != "Incoming":
		return

	from_no = doc.get("from")
	if not from_no:
		return

	frappe.cache.set_value(
		_last_msg_key(from_no),
		str(now_datetime()),
		expires_in_sec=LAST_MSG_TTL_SECONDS,
	)


def flush_ready_batches() -> None:
	"""Flush debounced incoming WhatsApp messages into WhatsApp RFQ Batch records."""
	for from_no in _get_pending_senders():
		if not from_no or not _is_silence_window_elapsed(from_no):
			continue
		_flush_sender_batch(from_no)


def _get_pending_senders() -> list[str]:
	wa_msg = DocType("WhatsApp Message")
	return (
		frappe.qb.from_(wa_msg)
		.select(wa_msg["from"])
		.distinct()
		.where((wa_msg.type == "Incoming") & (Coalesce(wa_msg.custom_rfq_processed, 0) == 0))
	).run(pluck=True)


def _is_silence_window_elapsed(from_no: str) -> bool:
	last_msg_str = frappe.cache.get_value(_last_msg_key(from_no))
	if last_msg_str:
		last_msg_dt = get_datetime(last_msg_str)
	else:
		last_msg_dt = _get_latest_message_creation(from_no)

	if not last_msg_dt:
		return False

	elapsed = (now_datetime() - last_msg_dt).total_seconds()
	return elapsed >= DEBOUNCE_SECONDS


def _get_latest_message_creation(from_no: str):
	rows = frappe.get_all(
		"WhatsApp Message",
		filters={"from": from_no, "type": "Incoming", "custom_rfq_processed": 0},
		fields=["creation"],
		order_by="creation desc",
		limit=1,
	)
	return get_datetime(rows[0].creation) if rows else None


def _flush_sender_batch(from_no: str) -> None:
	lock = frappe.cache.lock(
		_lock_key(from_no),
		timeout=LOCK_TIMEOUT_SECONDS,
		blocking_timeout=1,
	)
	if not lock.acquire(blocking=False):
		return

	try:
		messages = frappe.get_all(
			"WhatsApp Message",
			filters={"from": from_no, "type": "Incoming", "custom_rfq_processed": 0},
			fields=["name", "message", "attach", "creation"],
			order_by="creation asc",
		)
		if not messages:
			return

		combined_message, attachments = _stitch_messages(messages)
		batch = frappe.get_doc(
			{
				"doctype": "WhatsApp RFQ Batch",
				"whatsapp_number": from_no,
				"combined_message": combined_message,
				"attachments": attachments,
				"status": "Pending",
			}
		)
		batch.insert(ignore_permissions=True)

		_mark_messages_processed([m.name for m in messages])
		if not frappe.flags.in_test:
			frappe.db.commit()
	finally:
		try:
			lock.release()
		except Exception:
			pass


def _stitch_messages(messages: list[dict]) -> tuple[str, str]:
	lines: list[str] = []
	attachments: list[str] = []

	for msg in messages:
		timestamp = get_datetime(msg.creation).strftime("%H:%M")
		text = (msg.message or "").strip()
		if text:
			lines.append(f"[{timestamp}] {text}")
		elif msg.attach:
			lines.append(f"[{timestamp}] [Attachment]")

		if msg.attach:
			attachments.append(msg.attach.strip())

	return "\n".join(lines), "\n".join(attachments)


def _mark_messages_processed(message_names: list[str]) -> None:
	if not message_names:
		return
	wa_msg = DocType("WhatsApp Message")
	(
		frappe.qb.update(wa_msg)
		.set(wa_msg.custom_rfq_processed, 1)
		.where(wa_msg.name.isin(message_names))
	).run()


def _last_msg_key(from_no: str) -> str:
	return f"wa_last_msg:{from_no}"


def _lock_key(from_no: str) -> str:
	return f"wa_batch_lock:{from_no}"
