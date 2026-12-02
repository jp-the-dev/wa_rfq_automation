# Copyright (c) 2026, Jaypal and contributors
# For license information, please see license.txt

from __future__ import annotations

import frappe
from frappe.tests import IntegrationTestCase

from wa_rfq_automation.flow.tools import match_erpnext_items


class TestItemMatcher(IntegrationTestCase):
	def setUp(self) -> None:
		super().setUp()
		self.item_group = frappe.get_all("Item Group", limit=1, pluck="name")[0]
		self._ensure_item("RFQ-BOLT-M10", "Hex Bolt M10 Stainless", "Grade 304 steel hex bolt", 1, 0)
		self._ensure_item("RFQ-BOLT-M12", "Hex Bolt M12 Galvanized", "Heavy duty M12 bolt", 1, 0)
		self._ensure_item("RFQ-NUT-M10", "Hex Nut M10", "Matching M10 nut", 1, 0)
		self._ensure_item("RFQ-WASHER-M10", "Flat Washer M10", "Stainless M10 washer", 1, 0)
		self._ensure_item("RFQ-DISABLED-BOLT", "Hex Bolt M10 Disabled", "Disabled bolt", 1, 1)
		self._ensure_item("RFQ-NONSALES-BOLT", "Hex Bolt M10 Raw", "Non sales bolt", 0, 0)

	def _ensure_item(
		self, code: str, name: str, description: str, is_sales_item: int, disabled: int
	) -> None:
		if frappe.db.exists("Item", code):
			return
		frappe.get_doc(
			{
				"doctype": "Item",
				"item_code": code,
				"item_name": name,
				"description": description,
				"item_group": self.item_group,
				"stock_uom": "Nos",
				"is_sales_item": is_sales_item,
				"disabled": disabled,
			}
		).insert(ignore_permissions=True)

	def test_match_erpnext_items_ranks_and_filters(self) -> None:
		result = match_erpnext_items(query_terms=["Hex Bolt M10", "RFQ-NUT-M10"])

		bolt_matches = result["Hex Bolt M10"]
		self.assertGreater(len(bolt_matches), 0)
		self.assertLessEqual(len(bolt_matches), 3)
		self.assertEqual(bolt_matches[0]["item_code"], "RFQ-BOLT-M10")
		self.assertIn("stock_uom", bolt_matches[0])
		self.assertIn("confidence", bolt_matches[0])

		returned_codes = {m["item_code"] for m in bolt_matches}
		self.assertNotIn("RFQ-DISABLED-BOLT", returned_codes)
		self.assertNotIn("RFQ-NONSALES-BOLT", returned_codes)

		nut_matches = result["RFQ-NUT-M10"]
		self.assertEqual(nut_matches[0]["item_code"], "RFQ-NUT-M10")
		self.assertEqual(nut_matches[0]["confidence"], 1.0)
