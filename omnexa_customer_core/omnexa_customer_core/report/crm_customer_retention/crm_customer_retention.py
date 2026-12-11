# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.utils import add_days, getdate, today

from omnexa_core.omnexa_core.branch_access import get_allowed_branches
from omnexa_core.omnexa_core.utils.report_charts import auto_chart_for_columns


def execute(filters=None):
	filters = frappe._dict(filters or {})
	if not filters.get("company"):
		frappe.throw(_("Company filter is required."), title=_("Filters"))

	# current vs previous window — defaults: last 90 days vs the 90 before
	to_date = getdate(filters.get("to_date") or today())
	span_days = 90
	from_date = getdate(filters.get("from_date") or add_days(to_date, -span_days + 1))
	span_days = (to_date - from_date).days + 1
	prev_to = add_days(from_date, -1)
	prev_from = add_days(prev_to, -span_days + 1)

	conditions = ["t.company = %(company)s", "t.docstatus = 1", "t.customer IS NOT NULL AND t.customer != ''"]
	params = {"company": filters.company, "cur_from": from_date, "cur_to": to_date,
			  "prev_from": prev_from, "prev_to": prev_to}
	if filters.get("branch"):
		conditions.append("t.branch = %(branch)s")
		params["branch"] = filters.branch
	allowed = get_allowed_branches(company=filters.company)
	if allowed is not None:
		if not allowed:
			return _columns(), []
		params["allowed_branches"] = tuple(allowed)
		conditions.append("t.branch in %(allowed_branches)s")
	where = " AND ".join(conditions)

	rows = frappe.db.sql(
		f"""
		SELECT
			t.customer AS name,
			SUM(CASE WHEN t.posting_date BETWEEN %(cur_from)s AND %(cur_to)s THEN 1 ELSE 0 END) AS invoices_current,
			COALESCE(SUM(CASE WHEN t.posting_date BETWEEN %(cur_from)s AND %(cur_to)s THEN t.grand_total ELSE 0 END), 0) AS revenue_current,
			SUM(CASE WHEN t.posting_date BETWEEN %(prev_from)s AND %(prev_to)s THEN 1 ELSE 0 END) AS invoices_previous,
			COALESCE(SUM(CASE WHEN t.posting_date BETWEEN %(prev_from)s AND %(prev_to)s THEN t.grand_total ELSE 0 END), 0) AS revenue_previous,
			MAX(t.posting_date) AS last_invoice_date
		FROM `tabSales Invoice` t
		WHERE {where}
		GROUP BY t.customer
		""",
		params,
		as_dict=True,
	)

	for r in rows:
		cur, prev = r.invoices_current or 0, r.invoices_previous or 0
		if cur and prev:
			r["status"] = "Retained"
		elif cur and not prev:
			r["status"] = "New"
		elif prev and not cur:
			r["status"] = "Churned"
		else:
			r["status"] = "—"

	order = {"Churned": 0, "Retained": 1, "New": 2, "—": 3}
	rows.sort(key=lambda r: (order.get(r["status"], 9), -(r["revenue_previous"] or 0)))

	columns = _columns()
	chart = auto_chart_for_columns(rows[:50], columns)
	return columns, rows, None, chart


def _columns():
	return [
		{"label": _("Customer"), "fieldname": "name", "fieldtype": "Link", "options": "Customer", "width": 200},
		{"label": _("Invoices (Current)"), "fieldname": "invoices_current", "fieldtype": "Int", "width": 120},
		{"label": _("Revenue (Current)"), "fieldname": "revenue_current", "fieldtype": "Currency", "width": 130},
		{"label": _("Invoices (Previous)"), "fieldname": "invoices_previous", "fieldtype": "Int", "width": 120},
		{"label": _("Revenue (Previous)"), "fieldname": "revenue_previous", "fieldtype": "Currency", "width": 130},
		{"label": _("Status"), "fieldname": "status", "fieldtype": "Data", "width": 100},
		{"label": _("Last Invoice"), "fieldname": "last_invoice_date", "fieldtype": "Date", "width": 110},
	]
