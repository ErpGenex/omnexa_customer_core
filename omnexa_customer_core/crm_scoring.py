# Copyright (c) 2026, Omnexa and contributors
# License: MIT. See license.txt

"""Rule-based lead scoring engine.

``CRM Lead Score Rule`` rows define field/operator/points conditions scoped by
company/branch/activity. ``score_lead`` evaluates all matching active rules in
deterministic priority order and returns a clamped 0-100 score plus a JSON
breakdown snapshot stored on the lead.
"""

from __future__ import annotations

import json

import frappe
from frappe.utils import flt, cint

def _rules_for_scope(company=None, branch=None, activity=None) -> list[dict]:
	"""Active rules visible to the given org scope, lowest priority first."""
	rules = frappe.get_all(
		"CRM Lead Score Rule",
		filters={"is_active": 1},
		fields=["name", "rule_name", "fieldname", "operator", "value", "points",
				"priority", "company", "branch", "activity"],
		order_by="priority asc, creation asc",
	)
	out = []
	for r in rules:
		ok = True
		for scope_field, scope_val in (
			("company", company), ("branch", branch), ("activity", activity)
		):
			if r.get(scope_field) and scope_val and r[scope_field] != scope_val:
				ok = False
				break
		if ok:
			out.append(r)
	return out


def _match(rule: dict, doc) -> bool:
	op = rule["operator"]
	raw = doc.get(rule["fieldname"])
	val = rule.get("value") or ""
	if op == "Is Set":
		return bool(raw not in (None, "", 0))
	if op == "Is Not Set":
		return raw in (None, "", 0)
	s = "" if raw is None else str(raw).strip().lower()
	v = val.strip().lower()
	if op == "Equals":
		return s == v
	if op == "Not Equals":
		return s != v
	if op == "Contains":
		return v in s
	if op == "Not Contains":
		return v not in s
	if op in ("Greater Than", "Less Than"):
		try:
			a, b = flt(raw), flt(val)
		except Exception:
			return False
		return a > b if op == "Greater Than" else a < b
	return False


def score_lead(doc) -> tuple[float, str]:
	"""Return (score, breakdown_json) for a CRM Lead document."""
	total = 0.0
	breakdown = []
	for rule in _rules_for_scope(
		getattr(doc, "company", None),
		getattr(doc, "branch", None),
		getattr(doc, "activity", None),
	):
		if _match(rule, doc):
			total += cint(rule["points"])
			breakdown.append({
				"rule": rule["name"],
				"label": rule["rule_name"],
				"points": cint(rule["points"]),
			})
	score = max(0.0, min(100.0, total))
	return score, json.dumps(breakdown, ensure_ascii=False)


def apply_score(doc) -> None:
	"""Set lead_score + breakdown unless the user locked a manual score."""
	if cint(getattr(doc, "score_locked", 0)):
		return
	score, breakdown = score_lead(doc)
	doc.lead_score = score
	doc.score_breakdown = breakdown
