# Copyright (c) 2026, Jaypal and contributors
# For license information, please see license.txt

from __future__ import annotations

import re
from difflib import SequenceMatcher
from typing import Any

import frappe
from frappe.flow.lib.tool import ToolContext, tool
from frappe.query_builder import Criterion, DocType

MAX_CANDIDATES_PER_TERM = 3


@tool
def match_erpnext_items(
	query_terms: list[str], *, ctx: ToolContext | None = None
) -> dict[str, list[dict[str, Any]]]:
	"""Search active sales Items by item_code, item_name, and description, returning top 3 matches per term."""
	results: dict[str, list[dict[str, Any]]] = {}
	for raw_term in query_terms or []:
		term = (raw_term or "").strip()
		if not term:
			continue
		results[raw_term] = _find_top_matches(term)
	return results


def _find_top_matches(term: str) -> list[dict[str, Any]]:
	tokens = _tokenize(term)
	candidates = _query_candidate_items(term, tokens)
	if not candidates:
		return []

	scored = []
	for item in candidates:
		score = _score_item(term, tokens, item)
		if score > 0:
			scored.append(
				{
					"item_code": item.item_code,
					"item_name": item.item_name,
					"stock_uom": item.stock_uom,
					"confidence": round(min(score, 1.0), 3),
				}
			)

	scored.sort(key=lambda row: row["confidence"], reverse=True)
	return scored[:MAX_CANDIDATES_PER_TERM]


def _query_candidate_items(term: str, tokens: list[str]) -> list[dict[str, Any]]:
	item = DocType("Item")
	search_terms = [term, *tokens]
	like_conditions = []
	for token in search_terms:
		pattern = f"%{token}%"
		like_conditions.append(item.item_code.like(pattern))
		like_conditions.append(item.item_name.like(pattern))
		like_conditions.append(item.description.like(pattern))

	if not like_conditions:
		return []

	return (
		frappe.qb.from_(item)
		.select(item.item_code, item.item_name, item.description, item.stock_uom)
		.where((item.disabled == 0) & (item.is_sales_item == 1) & Criterion.any(like_conditions))
		.limit(50)
	).run(as_dict=True)


def _score_item(term: str, tokens: list[str], item: dict[str, Any]) -> float:
	term_lower = term.lower()
	code = (item.get("item_code") or "").lower()
	name = (item.get("item_name") or "").lower()
	desc = _strip_html(item.get("description") or "").lower()

	if term_lower == code or term_lower == name:
		return 1.0

	if term_lower in code:
		base = 0.85
	elif term_lower in name:
		base = 0.78
	elif term_lower in desc:
		base = 0.6
	else:
		base = 0.0

	token_score = _token_overlap_score(tokens, code, name, desc)
	seq_score = max(
		SequenceMatcher(None, term_lower, code).ratio(),
		SequenceMatcher(None, term_lower, name).ratio(),
	)

	return max(base, 0.7 * token_score + 0.3 * seq_score)


def _token_overlap_score(tokens: list[str], code: str, name: str, desc: str) -> float:
	if not tokens:
		return 0.0
	combined = f"{code} {name} {desc}"
	matched = sum(1 for tok in tokens if tok in combined)
	return matched / len(tokens)


def _tokenize(text: str) -> list[str]:
	return re.findall(r"[a-z0-9]+", text.lower())


def _strip_html(text: str) -> str:
	return re.sub(r"<[^>]+>", " ", text)
