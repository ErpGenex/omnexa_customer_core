# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _

from omnexa_core.omnexa_core.branch_access import get_allowed_branches
from omnexa_core.omnexa_core.utils.report_charts import auto_chart_for_columns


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

	# Open pipeline bucketed by expected closing month.
	# Commit = Negotiation-stage deals at full value (highest confidence);
	# Best-case = entire open pipeline (everything could close).
	open_rows = frappe.db.sql(
		f"""
		SELECT
			DATE_FORMAT(expected_closing_date, '%%Y-%%m') AS period_month,
			COUNT(*) AS open_count,
			COALESCE(SUM(deal_value), 0) AS pipeline_value,
			COALESCE(SUM(weighted_value), 0) AS weighted_value,
			SUM(CASE WHEN stage = 'Negotiation' THEN 1 ELSE 0 END) AS commit_count,
			COALESCE(SUM(CASE WHEN stage = 'Negotiation' THEN deal_value ELSE 0 END), 0) AS commit_value
		FROM `tabCRM Opportunity`
		WHERE {where}
		  AND status = 'Open'
		  AND stage IN ('Prospect','Qualified','Proposal','Negotiation')
		  AND expected_closing_date IS NOT NULL
		GROUP BY period_month
		ORDER BY period_month
		""",
		params,
		as_dict=True,
	)

	# Won/lost actuals inside the requested window (default: trailing 12 months)
	from_date = filters.get("from_date")
	to_date = filters.get("to_date")
	won_lost_conditions = list(conditions)
	won_lost_params = dict(params)
	if from_date:
		won_lost_conditions.append("expected_closing_date >= %(from_date)s")
		won_lost_params["from_date"] = from_date
	if to_date:
		won_lost_conditions.append("expected_closing_date <= %(to_date)s")
		won_lost_params["to_date"] = to_date
	wl_where = " AND ".join(won_lost_conditions) if won_lost_conditions else "1=1"

	outcomes = frappe.db.sql(
		f"""
		SELECT
			DATE_FORMAT(expected_closing_date, '%%Y-%%m') AS period_month,
			SUM(CASE WHEN stage = 'Won' THEN 1 ELSE 0 END) AS won_count,
			COALESCE(SUM(CASE WHEN stage = 'Won' THEN deal_value ELSE 0 END), 0) AS won_value,
			SUM(CASE WHEN stage = 'Lost' THEN 1 ELSE 0 END) AS lost_count
		FROM `tabCRM Opportunity`
		WHERE {wl_where}
		  AND stage IN ('Won','Lost')
		  AND expected_closing_date IS NOT NULL
		GROUP BY period_month
		""",
		won_lost_params,
		as_dict=True,
	)
	outcome_map = {r.period_month: r for r in outcomes}

	# merge onto the union of months
	months = sorted({r.period_month for r in open_rows} | set(outcome_map))
	open_map = {r.period_month: r for r in open_rows}
	data = []
	for m in months:
		o = open_map.get(m) or {}
		w = outcome_map.get(m) or {}
		data.append({
			"period_month": m,
			"open_count": o.get("open_count") or 0,
			"pipeline_value": o.get("pipeline_value") or 0,
			"weighted_value": o.get("weighted_value") or 0,
			"commit_count": o.get("commit_count") or 0,
			"commit_value": o.get("commit_value") or 0,
			"won_count": w.get("won_count") or 0,
			"won_value": w.get("won_value") or 0,
			"lost_count": w.get("lost_count") or 0,
		})

	columns = _columns()
	chart = auto_chart_for_columns(data, columns)
	return columns, data, None, chart


def _columns():
	return [
		{"label": _("Month"), "fieldname": "period_month", "fieldtype": "Data", "width": 100},
		{"label": _("Open Deals"), "fieldname": "open_count", "fieldtype": "Int", "width": 100},
		{"label": _("Best-Case Value"), "fieldname": "pipeline_value", "fieldtype": "Currency", "width": 130},
		{"label": _("Commit Deals"), "fieldname": "commit_count", "fieldtype": "Int", "width": 100},
		{"label": _("Commit Value"), "fieldname": "commit_value", "fieldtype": "Currency", "width": 120},
		{"label": _("Weighted Forecast"), "fieldname": "weighted_value", "fieldtype": "Currency", "width": 130},
		{"label": _("Won"), "fieldname": "won_count", "fieldtype": "Int", "width": 80},
		{"label": _("Won Value"), "fieldname": "won_value", "fieldtype": "Currency", "width": 120},
		{"label": _("Lost"), "fieldname": "lost_count", "fieldtype": "Int", "width": 80},
	]
