# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _

from omnexa_core.omnexa_core.branch_access import get_allowed_branches


def _scope_conditions(filters):
	conditions = []
	params = {}
	if filters.get("company"):
		conditions.append("company = %(company)s")
		params["company"] = filters.company
	if filters.get("branch"):
		conditions.append("branch = %(branch)s")
		params["branch"] = filters.branch
	allowed = get_allowed_branches(company=filters.company) if filters.get("company") else None
	if allowed is not None:
		if not allowed:
			return ["1=0"], params
		params["allowed_branches"] = tuple(allowed)
		conditions.append("branch in %(allowed_branches)s")
	return conditions, params


def execute(filters=None):
	filters = frappe._dict(filters or {})
	if not filters.get("company"):
		frappe.throw(_("Company filter is required."), title=_("Filters"))

	conditions, params = _scope_conditions(filters)
	where = " AND ".join(conditions) if conditions else "1=1"
	date_clause = ""
	if filters.get("from_date"):
		date_clause += " AND modified >= %(from_date)s"
		params["from_date"] = filters.from_date
	if filters.get("to_date"):
		date_clause += " AND modified <= %(to_date)s 23:59:59"
		params["to_date"] = filters.to_date

	opp = frappe.db.sql(
		f"""
		SELECT
			COALESCE(NULLIF(loss_reason, ''), '(Not Specified)') AS reason,
			'Sales Opportunity' AS record_type,
			COUNT(*) AS lost_count,
			COALESCE(SUM(deal_value), 0) AS lost_value
		FROM `tabCRM Opportunity`
		WHERE {where}
		  AND status = 'Lost'{date_clause}
		GROUP BY reason
		""",
		params,
		as_dict=True,
	)
	lead = frappe.db.sql(
		f"""
		SELECT
			COALESCE(NULLIF(lost_reason, ''), '(Not Specified)') AS reason,
			'CRM Lead' AS record_type,
			COUNT(*) AS lost_count,
			0 AS lost_value
		FROM `tabCRM Lead`
		WHERE {where}
		  AND lead_status IN ('Lost', 'Disqualified'){date_clause}
		GROUP BY reason
		""",
		params,
		as_dict=True,
	)

	# merge reasons across both sources
	merged = {}
	for r in opp + lead:
		key = (r.record_type, r.reason)
		row = merged.setdefault(key, {
			"reason": r.reason, "record_type": r.record_type,
			"lost_count": 0, "lost_value": 0.0,
		})
		row["lost_count"] += r.lost_count
		row["lost_value"] += flt_value(r.lost_value)

	data = sorted(merged.values(),
				  key=lambda x: (-x["lost_count"], x["record_type"], x["reason"]))
	total_lost_value = sum(r["lost_value"] for r in data)
	for r in data:
		r["share_percent"] = round(r["lost_value"] / total_lost_value * 100, 1) \
			if total_lost_value else 0

	columns = [
		{"label": _("Record Type"), "fieldname": "record_type", "fieldtype": "Data", "width": 140},
		{"label": _("Loss Reason"), "fieldname": "reason", "fieldtype": "Data", "width": 220},
		{"label": _("Lost Count"), "fieldname": "lost_count", "fieldtype": "Int", "width": 100},
		{"label": _("Lost Value"), "fieldname": "lost_value", "fieldtype": "Currency", "width": 130},
		{"label": _("Value Share %"), "fieldname": "share_percent", "fieldtype": "Percent", "width": 110},
	]
	return columns, data, None, None


def flt_value(v):
	try:
		return float(v or 0)
	except (TypeError, ValueError):
		return 0.0
