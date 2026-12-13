# Copyright (c) 2026, Omnexa and contributors
# License: MIT. See license.txt

"""Backend API for the CRM Command Center page.

Role-aware aggregation only — every figure is computed live from existing
DocTypes; no duplicated business logic. Org scope (company/branch/activity)
comes from the desk top-bar context via ``session_context.get_view_context``.
"""

from __future__ import annotations

from datetime import date, timedelta

import frappe
from frappe import _
from frappe.utils import flt

_SALES_ROLES = {"Sales Manager", "Sales User", "Sales Master Manager"}
_SUPPORT_ROLES = {"Support Manager", "Support User", "Support Agent"}
_MANAGER_ROLES = _SALES_ROLES | _SUPPORT_ROLES | {"Marketing Manager", "Company Admin"}
_CRM_DOCTYPES = [
	"CRM Lead",
	"CRM Opportunity",
	"CRM Case Ticket",
	"CRM Campaign",
	"CRM Interaction Log",
	"Customer Follow Up",
	"Customer Feedback",
	"Customer Profile",
	"Party",
]

_OPEN_LEAD_STATUSES = ("New", "Contacted", "Qualified", "Nurturing")
_OPEN_CASE_STATUSES = ("Open", "Assigned", "Investigating", "Escalated")
_CLOSED_CASE_STATUSES = ("Resolved", "Closed")
_OPEN_OPP_STAGES = ("Prospect", "Qualified", "Proposal", "Negotiation")


def _roles() -> set[str]:
	return set(frappe.get_roles())


def _can_sales() -> bool:
	return bool(_roles() & (_SALES_ROLES | _SUPPORT_ROLES | {"Marketing Manager"})) or "System Manager" in _roles()


def _can_manager() -> bool:
	return bool(_roles() & _MANAGER_ROLES) or "System Manager" in _roles()


def _company(companies: list[str] | None) -> str:
	company = companies[0] if companies else frappe.defaults.get_user_default("Company")
	if not company:
		companies = frappe.get_all("Company", pluck="name", limit=1)
		company = companies[0] if companies else None
	if company and not frappe.db.exists("Company", company):
		company = frappe.get_all("Company", pluck="name", limit=1) or [None]
		company = company[0]
	return company


def _counts(doctype: str, filters: dict | None = None) -> int:
	return frappe.db.count(doctype, filters or {})


def _session_scope() -> dict:
	"""Top-bar org context (company/branch/activity) persisted in user defaults."""
	try:
		from omnexa_core.omnexa_core.session_context import get_view_context
		return get_view_context() or {}
	except Exception:
		return {}


def _period_window(key: str) -> dict:
	"""To-date window for the selected period plus the equal-length previous window."""
	today = date.today()
	if key == "month":
		start = today.replace(day=1)
		label = "هذا الشهر"
	elif key == "quarter":
		q_month = ((today.month - 1) // 3) * 3 + 1
		start = today.replace(month=q_month, day=1)
		label = "هذا الربع"
	elif key == "year":
		start = today.replace(month=1, day=1)
		label = "هذه السنة"
	else:
		return {"key": "all", "label": "كل الفترات", "from_date": None, "to_date": None,
				"prev_from": None, "prev_to": None}

	elapsed = (today - start).days
	prev_end = start - timedelta(days=1)
	prev_start = prev_end - timedelta(days=elapsed)
	return {
		"key": key,
		"label": label,
		"from_date": start,
		"to_date": today,
		"prev_from": prev_start,
		"prev_to": prev_end,
	}


def _scope_sql(alias: str, company, branch, activity, date_field=None,
			frm=None, to=None) -> tuple[str, list]:
	"""Shared WHERE fragments for org-scoped CRM queries."""
	sql, params = [], []
	if company:
		sql.append(f"{alias}.company = %s")
		params.append(company)
	if branch:
		sql.append(f"{alias}.branch = %s")
		params.append(branch)
	if activity:
		sql.append(f"{alias}.activity = %s")
		params.append(activity)
	if date_field and frm:
		sql.append(f"{alias}.{date_field} >= %s")
		params.append(frm)
	if date_field and to:
		sql.append(f"{alias}.{date_field} <= %s")
		params.append(to)
	return (" AND ".join(sql) if sql else "1=1"), params


def _in(values: tuple[str, ...]) -> str:
	return "(" + ",".join(frappe.db.escape(v) for v in values) + ")"


@frappe.whitelist()
def get_workspace_context() -> dict:
	"""Lightweight context for role gating on the CRM pages."""
	frappe.has_permission("CRM Lead", "read", throw=True)
	roles = _roles()
	return {
		"roles": sorted(roles),
		"is_sales": _can_sales(),
		"is_manager": _can_manager(),
		"can_setup": "System Manager" in roles or "Company Admin" in roles,
		"kpis": {
			"leads": _counts("CRM Lead"),
			"opportunities": _counts("CRM Opportunity"),
			"cases": _counts("CRM Case Ticket"),
			"profiles": _counts("Customer Profile"),
			"parties": _counts("Party"),
		},
	}


@frappe.whitelist()
def get_command_center(
	company: str | None = None,
	branch: str | None = None,
	activity: str | None = None,
	period: str = "month",
) -> dict:
	"""Full CRM Command Center payload — every figure computed live."""
	frappe.has_permission("CRM Lead", "read", throw=True)
	scope = _session_scope()
	if company is None:
		company = scope.get("company")
	if branch is None and not scope.get("view_all_branches"):
		branch = scope.get("branch")
	if activity is None:
		activity = scope.get("selected_activity")
	company = _company([company] if company else None)
	if not company:
		return {"meta": {"company": None}}

	period = period if period in ("month", "quarter", "year", "all") else "month"
	win = _period_window(period)
	frm, to = win["from_date"], win["to_date"]
	pfrm, pto = win["prev_from"], win["prev_to"]
	today = date.today()

	scope_bits = [company]
	if branch:
		scope_bits.append(scope.get("branch_label") or branch)
	elif scope.get("view_all_branches"):
		scope_bits.append("كل الفروع")
	if activity:
		scope_bits.append(scope.get("selected_activity_label") or activity)

	ctx = {
		"meta": {
			"company": company,
			"branch": branch or None,
			"activity": activity or None,
			"period": win,
			"currency": frappe.db.get_value("Company", company, "default_currency") or "",
			"scope_label": " · ".join(b for b in scope_bits if b),
			"scope": {
				"company": company,
				"branch": branch or None,
				"branch_label": (scope.get("branch_label") if branch else None),
				"all_branches": bool(not branch and scope.get("view_all_branches")),
				"activity": activity or None,
				"activity_label": (scope.get("selected_activity_label") if activity else None),
			},
		},
	}

	ctx["activities"] = [
		{"value": a.activity_code,
		 "label": a.activity_name_ar or a.activity_name_en or a.activity_code,
		 "label_ar": a.activity_name_ar or a.activity_name_en or a.activity_code,
		 "label_en": a.activity_name_en or a.activity_name_ar or a.activity_code}
		for a in frappe.get_all("Activity", filters={"status": "Active", "is_system": 0},
							fields=["activity_code", "activity_name_ar", "activity_name_en"],
							order_by="sort_order", limit=100)
	]

	if not _can_sales():
		ctx["restricted"] = True
		return ctx

	# ---------------- helpers bound to scope ----------------
	def cnt(dt, extra=None, date_field=None, frm_=None, to_=None):
		f = {}
		if company:
			f["company"] = company
		if branch:
			f["branch"] = branch
		if activity:
			f["activity"] = activity
		if extra:
			f.update(extra)
		if date_field and frm_:
			f[date_field] = [">=", frm_]
		if date_field and to_ and not frm_:
			f[date_field] = ["<=", to_]
		elif date_field and to_ and frm_:
			# frappe filters don't do ranges in one key; handled via SQL below
			pass
		return _counts(dt, f)

	# creation-based counts need a date range -> use SQL
	def cnt_created(dt, frm_=None, to_=None):
		w, p = _scope_sql("t", company, branch, activity)
		if frm_:
			w += " AND t.creation >= %s"
			p.append(str(frm_) + " 00:00:00")
		if to_:
			w += " AND t.creation <= %s"
			p.append(str(to_) + " 23:59:59")
		return frappe.db.sql(f"SELECT COUNT(*) FROM `tab{dt}` t WHERE {w}", p)[0][0]

	# ---------------- 10 KPIs ----------------
	new_leads = cnt_created("CRM Lead", frm, to)
	prev_new_leads = cnt_created("CRM Lead", pfrm, pto) if pfrm else None

	open_leads_w, open_leads_p = _scope_sql("t", company, branch, activity)
	open_leads = frappe.db.sql(
		f"SELECT COUNT(*) FROM `tabCRM Lead` t WHERE {open_leads_w} AND t.lead_status IN {_in(_OPEN_LEAD_STATUSES)}",
		open_leads_p,
	)[0][0]
	prev_open_leads = frappe.db.sql(
		f"SELECT COUNT(*) FROM `tabCRM Lead` t WHERE {open_leads_w} AND t.lead_status IN {_in(_OPEN_LEAD_STATUSES)} AND t.creation < %s",
		open_leads_p + [str(pto) + " 23:59:59" if pto else str(today) + " 23:59:59"],
	)[0][0] if pto else None

	# pipeline values from open opportunities
	pipe_w, pipe_p = _scope_sql("t", company, branch, activity)
	pipe_row = frappe.db.sql(
		f"""SELECT COUNT(*) cnt, COALESCE(SUM(t.deal_value),0) val,
				COALESCE(SUM(t.weighted_value),0) wval
			FROM `tabCRM Opportunity` t
			WHERE {pipe_w} AND t.status = 'Open' AND t.stage IN {_in(_OPEN_OPP_STAGES)}""",
		pipe_p, as_dict=True,
	)[0]
	pipeline_value = pipe_row.val or 0
	weighted_pipeline = pipe_row.wval or 0

	won_lost = frappe.db.sql(
		f"""SELECT
				SUM(CASE WHEN t.stage='Won' THEN 1 ELSE 0 END) won,
				SUM(CASE WHEN t.stage='Lost' THEN 1 ELSE 0 END) lost
			FROM `tabCRM Opportunity` t WHERE {pipe_w}""",
		pipe_p, as_dict=True,
	)[0]
	won, lost = (won_lost.won or 0), (won_lost.lost or 0)
	win_rate = round(100.0 * won / (won + lost), 1) if (won + lost) else None

	case_w, case_p = _scope_sql("t", company, branch, activity)
	open_cases = frappe.db.sql(
		f"SELECT COUNT(*) FROM `tabCRM Case Ticket` t WHERE {case_w} AND t.status IN {_in(_OPEN_CASE_STATUSES)}",
		case_p,
	)[0][0]
	sla_breaches = frappe.db.sql(
		f"SELECT COUNT(*) FROM `tabCRM Case Ticket` t WHERE {case_w} AND t.is_sla_breached = 1 AND t.status NOT IN {_in(_CLOSED_CASE_STATUSES)}",
		case_p,
	)[0][0]

	overdue_fu_w, overdue_fu_p = _scope_sql("t", company, branch, activity, "due_date", None, today)
	overdue_fu = frappe.db.sql(
		f"SELECT COUNT(*) FROM `tabCustomer Follow Up` t WHERE {overdue_fu_w} AND t.status = 'Open'",
		overdue_fu_p,
	)[0][0]

	camp_w, camp_p = _scope_sql("t", company, branch, activity)
	active_campaigns = frappe.db.sql(
		f"SELECT COUNT(*) FROM `tabCRM Campaign` t WHERE {camp_w} AND t.status = 'Active'",
		camp_p,
	)[0][0]

	# customer revenue: submitted Sales Invoices in period (scope-filtered)
	si_w, si_p = _scope_sql("t", company, branch, activity, "posting_date", frm, to)
	si_w = f"{si_w} AND t.docstatus = 1"
	revenue = frappe.db.sql(
		f"SELECT COALESCE(SUM(t.grand_total),0) FROM `tabSales Invoice` t WHERE {si_w}",
		si_p,
	)[0][0]
	prev_revenue = None
	if pfrm:
		psi_w, psi_p = _scope_sql("t", company, branch, activity, "posting_date", pfrm, pto)
		psi_w = f"{psi_w} AND t.docstatus = 1"
		prev_revenue = frappe.db.sql(
			f"SELECT COALESCE(SUM(t.grand_total),0) FROM `tabSales Invoice` t WHERE {psi_w}",
			psi_p,
		)[0][0]

	def _delta(cur, prev):
		if cur is None or prev is None or not prev:
			return None
		return round((cur - prev) / abs(prev) * 100, 1)

	ctx["kpis"] = [
		{"key": "new_leads", "value": new_leads, "prev": prev_new_leads,
		 "delta": _delta(new_leads, prev_new_leads), "target": "leads"},
		{"key": "open_leads", "value": open_leads, "prev": prev_open_leads,
		 "delta": _delta(open_leads, prev_open_leads), "target": "leads"},
		{"key": "pipeline", "value": pipeline_value, "prev": None, "delta": None,
		 "target": "opportunities"},
		{"key": "weighted", "value": weighted_pipeline, "prev": None, "delta": None,
		 "target": "opportunities"},
		{"key": "win_rate", "value": win_rate, "prev": None, "delta": None,
		 "target": "opportunities"},
		{"key": "open_cases", "value": open_cases, "prev": None, "delta": None,
		 "target": "cases"},
		{"key": "sla_breaches", "value": sla_breaches, "prev": None, "delta": None,
		 "target": "cases"},
		{"key": "overdue_fu", "value": overdue_fu, "prev": None, "delta": None,
		 "invert": True, "target": "followups"},
		{"key": "campaigns", "value": active_campaigns, "prev": None, "delta": None,
		 "target": "campaigns"},
		{"key": "revenue", "value": revenue, "prev": prev_revenue,
		 "delta": _delta(revenue, prev_revenue), "target": "revenue"},
	]

	# ---------------- alerts & required actions ----------------
	alerts = []

	if overdue_fu:
		alerts.append({"severity": "danger", "icon": "calendar-times-o", "key": "overdue_followups",
					   "params": {"count": overdue_fu},
					   "action": {"label_key": "open_followups", "type": "list", "target": "Customer Follow Up"}})

	stale_w, stale_p = _scope_sql("t", company, branch, activity)
	stale_cutoff = frappe.utils.get_datetime(today - timedelta(days=30))
	stale_leads = frappe.db.sql(
		f"""SELECT COUNT(*) FROM `tabCRM Lead` t
			WHERE {stale_w} AND t.lead_status IN {_in(("New", "Contacted"))}
			  AND (t.last_contact_date IS NULL OR t.last_contact_date < %s)""",
		stale_p + [stale_cutoff],
	)[0][0]
	if stale_leads:
		alerts.append({"severity": "warn", "icon": "hourglass-half", "key": "stale_leads",
					   "params": {"count": stale_leads},
					   "action": {"label_key": "open_leads", "type": "list", "target": "CRM Lead"}})

	od_opp_w, od_opp_p = _scope_sql("t", company, branch, activity)
	overdue_opps = frappe.db.sql(
		f"""SELECT COUNT(*) FROM `tabCRM Opportunity` t
			WHERE {od_opp_w} AND t.status = 'Open' AND t.stage IN {_in(_OPEN_OPP_STAGES)}
			  AND t.expected_closing_date IS NOT NULL AND t.expected_closing_date < %s""",
		od_opp_p + [today],
	)[0][0]
	if overdue_opps:
		alerts.append({"severity": "warn", "icon": "handshake-o", "key": "overdue_opportunities",
					   "params": {"count": overdue_opps},
					   "action": {"label_key": "open_opportunities", "type": "list", "target": "CRM Opportunity"}})

	if sla_breaches:
		alerts.append({"severity": "danger", "icon": "exclamation-triangle", "key": "sla_breaches",
					   "params": {"count": sla_breaches},
					   "action": {"label_key": "sla_report", "type": "report", "target": "CRM Case SLA Compliance"}})

	unassigned = 0
	_open_cond = {
		"CRM Lead": f"t.lead_status IN {_in(('New', 'Contacted'))}",
		"CRM Opportunity": "t.status = 'Open'",
		"CRM Case Ticket": f"t.status IN {_in(_OPEN_CASE_STATUSES)}",
	}
	for dt, fld in (("CRM Lead", "assigned_to"), ("CRM Opportunity", "opportunity_owner"),
					("CRM Case Ticket", "assigned_to")):
		uw, up = _scope_sql("t", company, branch, activity)
		uw += f" AND {_open_cond[dt]}"
		unassigned += frappe.db.sql(
			f"SELECT COUNT(*) FROM `tab{dt}` t WHERE {uw} AND (t.{fld} IS NULL OR t.{fld} = '')",
			up,
		)[0][0]
	if unassigned:
		alerts.append({"severity": "info", "icon": "user-times", "key": "unassigned",
					   "params": {"count": unassigned},
					   "action": {"label_key": "open_leads", "type": "list", "target": "CRM Lead"}})

	ending_soon = frappe.db.sql(
		f"""SELECT COUNT(*) FROM `tabCRM Campaign` t
			WHERE {camp_w} AND t.status = 'Active'
			  AND t.end_date IS NOT NULL AND t.end_date BETWEEN %s AND %s""",
		camp_p + [today, today + timedelta(days=14)],
	)[0][0]
	if ending_soon:
		alerts.append({"severity": "info", "icon": "bullhorn", "key": "campaigns_ending",
					   "params": {"count": ending_soon},
					   "action": {"label_key": "open_campaigns", "type": "list", "target": "CRM Campaign"}})

	new_feedback = cnt("Customer Feedback", {"status": "New"})
	if new_feedback:
		alerts.append({"severity": "info", "icon": "star-half-o", "key": "new_feedback",
					   "params": {"count": new_feedback},
					   "action": {"label_key": "open_feedback", "type": "list", "target": "Customer Feedback"}})

	ctx["alerts"] = alerts[:10]

	# ---------------- lead funnel ----------------
	funnel_w, funnel_p = _scope_sql("t", company, branch, activity)
	funnel_rows = frappe.db.sql(
		f"SELECT t.lead_status AS status, COUNT(*) AS count FROM `tabCRM Lead` t WHERE {funnel_w} GROUP BY t.lead_status",
		funnel_p, as_dict=True,
	)
	funnel_map = {r.status: r["count"] for r in funnel_rows}
	ctx["funnel"] = [
		{"status": s, "count": funnel_map.get(s, 0)}
		for s in ("New", "Contacted", "Qualified", "Nurturing", "Converted", "Disqualified", "Lost")
	]
	total_leads = sum(funnel_map.values())
	ctx["funnel_meta"] = {
		"total": total_leads,
		"converted": funnel_map.get("Converted", 0),
		"conversion_rate": round(100.0 * funnel_map.get("Converted", 0) / total_leads, 1) if total_leads else None,
	}

	# ---------------- pipeline by stage ----------------
	stage_rows = frappe.db.sql(
		f"""SELECT t.stage AS stage, COUNT(*) AS count,
				COALESCE(SUM(t.deal_value),0) AS value,
				COALESCE(SUM(t.weighted_value),0) AS weighted
			FROM `tabCRM Opportunity` t
			WHERE {pipe_w} AND t.status = 'Open'
			GROUP BY t.stage ORDER BY FIELD(t.stage,'Prospect','Qualified','Proposal','Negotiation','Won','Lost')""",
		pipe_p, as_dict=True,
	)
	ctx["pipeline_stages"] = stage_rows

	# ---------------- lead sources ----------------
	src_w, src_p = _scope_sql("t", company, branch, activity)
	ctx["lead_sources"] = frappe.db.sql(
		f"""SELECT COALESCE(NULLIF(t.lead_source,''),'غير محدد') AS source, COUNT(*) AS count
			FROM `tabCRM Lead` t WHERE {src_w}
			GROUP BY source ORDER BY count DESC LIMIT 8""",
		src_p, as_dict=True,
	)

	# ---------------- recent touches (unified timeline) ----------------
	touches = []

	ilog_w, ilog_p = _scope_sql("t", company, branch, activity, "interaction_date")
	for r in frappe.db.sql(
		f"""SELECT t.name, t.interaction_date AS dt, t.channel, t.subject,
				t.customer_profile, t.lead, t.interaction_owner AS owner
			FROM `tabCRM Interaction Log` t WHERE {ilog_w}
			ORDER BY t.interaction_date DESC LIMIT 8""",
		ilog_p, as_dict=True,
	):
		touches.append({"kind": "interaction", "name": r.name, "date": str(r.dt),
						"channel": r.channel, "subject": r.subject,
						"ref": r.customer_profile or r.lead or "", "owner": r.owner})

	fu_w, fu_p = _scope_sql("t", company, branch, activity, "due_date")
	for r in frappe.db.sql(
		f"""SELECT t.name, t.due_date AS dt, t.follow_up_type AS channel, t.subject,
				t.customer_profile, t.party, t.follow_up_owner AS owner, t.status
			FROM `tabCustomer Follow Up` t WHERE {fu_w}
			ORDER BY t.due_date DESC LIMIT 8""",
		fu_p, as_dict=True,
	):
		touches.append({"kind": "followup", "name": r.name, "date": str(r.dt),
						"channel": r.channel, "subject": r.subject,
						"ref": r.customer_profile or r.party or "", "owner": r.owner,
						"status": r.status})

	case_w2, case_p2 = _scope_sql("t", company, branch, activity, "creation")
	for r in frappe.db.sql(
		f"""SELECT t.name, t.creation AS dt, t.case_category AS channel, t.title AS subject,
				t.customer_profile, t.assigned_to AS owner, t.status, t.priority
			FROM `tabCRM Case Ticket` t WHERE {case_w2}
			ORDER BY t.creation DESC LIMIT 8""",
		case_p2, as_dict=True,
	):
		touches.append({"kind": "case", "name": r.name, "date": str(r.dt),
						"channel": r.channel, "subject": r.subject,
						"ref": r.customer_profile or "", "owner": r.owner,
						"status": r.status, "priority": r.priority})

	lead_w2, lead_p2 = _scope_sql("t", company, branch, activity, "creation")
	for r in frappe.db.sql(
		f"""SELECT t.name, t.creation AS dt, 'Lead' AS channel, t.lead_name AS subject,
				t.company AS ref, t.assigned_to AS owner, t.lead_status AS status
			FROM `tabCRM Lead` t WHERE {lead_w2}
			ORDER BY t.creation DESC LIMIT 8""",
		lead_p2, as_dict=True,
	):
		touches.append({"kind": "lead", "name": r.name, "date": str(r.dt),
						"channel": r.channel, "subject": r.subject,
						"ref": r.ref, "owner": r.owner, "status": r.status})

	opp_w2, opp_p2 = _scope_sql("t", company, branch, activity, "creation")
	for r in frappe.db.sql(
		f"""SELECT t.name, t.creation AS dt, t.stage AS channel, t.opportunity_title AS subject,
				t.customer_profile AS ref, t.opportunity_owner AS owner, t.status
			FROM `tabCRM Opportunity` t WHERE {opp_w2}
			ORDER BY t.creation DESC LIMIT 8""",
		opp_p2, as_dict=True,
	):
		touches.append({"kind": "opportunity", "name": r.name, "date": str(r.dt),
						"channel": r.channel, "subject": r.subject,
						"ref": r.ref, "owner": r.owner, "status": r.status})

	touches.sort(key=lambda x: x["date"] or "", reverse=True)
	ctx["recent_touches"] = touches[:15]

	# ---------------- open cases ----------------
	ctx["open_cases_rows"] = frappe.db.sql(
		f"""SELECT t.name, t.title, t.priority, t.status, t.case_category,
				t.customer_profile, t.assigned_to, t.sla_due_date,
				t.is_sla_breached, t.creation
			FROM `tabCRM Case Ticket` t
			WHERE {case_w} AND t.status IN {_in(_OPEN_CASE_STATUSES)}
			ORDER BY t.is_sla_breached DESC, t.sla_due_date ASC LIMIT 12""",
		case_p, as_dict=True,
	)

	# ---------------- campaigns ----------------
	ctx["campaigns"] = frappe.db.sql(
		f"""SELECT t.name, t.campaign_name, t.campaign_type, t.status,
				t.start_date, t.end_date, t.target_audience_size,
				t.campaign_cost, t.generated_revenue, t.campaign_owner
			FROM `tabCRM Campaign` t WHERE {camp_w}
			ORDER BY t.modified DESC LIMIT 12""",
		camp_p, as_dict=True,
	)

	# ---------------- pipeline table (open opportunities detail) ----------------
	ctx["opportunities"] = frappe.db.sql(
		f"""SELECT t.name, t.opportunity_title, t.stage, t.status, t.deal_value,
				t.weighted_value, t.expected_closing_date, t.expected_profit,
				t.customer_profile, t.lead, t.opportunity_owner
			FROM `tabCRM Opportunity` t
			WHERE {pipe_w} AND t.status = 'Open'
			ORDER BY t.deal_value DESC LIMIT 12""",
		pipe_p, as_dict=True,
	)

	# ---------------- top customers by revenue (period) ----------------
	top_w, top_p = _scope_sql("t", company, branch, activity, "posting_date", frm, to)
	top_w = f"{top_w} AND t.docstatus = 1 AND t.customer IS NOT NULL AND t.customer != ''"
	ctx["top_customers"] = frappe.db.sql(
		f"""SELECT t.customer AS name, COUNT(*) AS invoices,
				COALESCE(SUM(t.grand_total),0) AS revenue
			FROM `tabSales Invoice` t WHERE {top_w}
			GROUP BY t.customer ORDER BY revenue DESC LIMIT 8""",
		top_p, as_dict=True,
	)

	# ---------------- permissions for quick actions ----------------
	ctx["permissions"] = {
		dt: {
			"create": bool(frappe.has_permission(dt, "create")),
			"write": bool(frappe.has_permission(dt, "write")),
			"delete": bool(frappe.has_permission(dt, "delete")),
		}
		for dt in _CRM_DOCTYPES + ["Sales Invoice", "Sales Order"]
	}

	return ctx


# ---------------------------------------------------------------------------
# Customer 360
# ---------------------------------------------------------------------------


def _cp_filters(profile: str, **extra) -> dict:
	f = {"customer_profile": profile}
	f.update(extra)
	return f


@frappe.whitelist()
def search_customers(q: str = "", limit: int = 20) -> list[dict]:
	"""Picker search for the Customer 360 page — respects read permissions."""
	frappe.has_permission("Customer Profile", "read", throw=True)
	q = (q or "").strip()
	filters = {}
	if q:
		filters["customer_name"] = ["like", f"%{q}%"]
	rows = frappe.get_list(
		"Customer Profile",
		filters=filters,
		fields=["name", "customer_name", "customer_code", "linked_customer", "status"],
		order_by="customer_name",
		limit_page_length=min(int(limit or 20), 50),
	)
	return rows


@frappe.whitelist()
def get_customer_360(customer_profile: str) -> dict:
	"""Unified 360 view for one Customer Profile.

	Every section is permission-filtered via frappe.get_list; financial
	documents are only included when the user can read them.
	"""
	frappe.has_permission("Customer Profile", "read", throw=True)
	if not frappe.db.exists("Customer Profile", customer_profile):
		frappe.throw(_("Customer Profile not found"), frappe.DoesNotExistError)

	profile = frappe.get_doc("Customer Profile", customer_profile)
	out = {"profile": profile.as_dict()}

	party_name = profile.party or frappe.db.get_value(
		"Party", {"customer": profile.linked_customer} if profile.linked_customer else {"name": "__none__"}, "name"
	)
	if party_name:
		out["party"] = frappe.get_doc("Party", party_name).as_dict()

	customer = profile.linked_customer or (out["party"].get("customer") if out.get("party") else None)
	out["customer"] = customer

	# ---- CRM relationships ----
	# Leads link to a profile only after conversion (converted_profile).
	out["leads"] = frappe.get_list(
		"CRM Lead",
		filters={"converted_profile": customer_profile},
		fields=["name", "lead_name", "lead_status", "lead_source", "lead_score",
				"expected_deal_value", "assigned_to", "creation"],
		order_by="creation desc", limit_page_length=20,
	)

	out["opportunities"] = frappe.get_list(
		"CRM Opportunity",
		filters=_cp_filters(customer_profile),
		fields=["name", "opportunity_title", "stage", "status", "deal_value",
				"probability_percent", "expected_closing_date", "opportunity_owner", "creation"],
		order_by="creation desc", limit_page_length=20,
	)

	out["interactions"] = frappe.get_list(
		"CRM Interaction Log",
		filters=_cp_filters(customer_profile),
		fields=["name", "interaction_date", "channel", "subject", "direction",
				"interaction_owner", "opportunity", "lead"],
		order_by="interaction_date desc", limit_page_length=30,
	)

	out["follow_ups"] = frappe.get_list(
		"Customer Follow Up",
		filters=_cp_filters(customer_profile),
		fields=["name", "follow_up_type", "subject", "due_date", "status",
				"follow_up_owner", "outcome"],
		order_by="due_date desc", limit_page_length=30,
	)

	out["cases"] = frappe.get_list(
		"CRM Case Ticket",
		filters=_cp_filters(customer_profile),
		fields=["name", "title", "status", "priority", "case_category",
				"assigned_to", "sla_due_date", "is_sla_breached", "creation"],
		order_by="creation desc", limit_page_length=20,
	)

	out["feedback"] = frappe.get_list(
		"Customer Feedback",
		filters=_cp_filters(customer_profile),
		fields=["name", "rating", "channel", "feedback_date", "status", "comments"],
		order_by="feedback_date desc", limit_page_length=20,
	)
	ratings = [int(f.rating) for f in out["feedback"] if f.rating]
	out["satisfaction"] = round(sum(ratings) / len(ratings), 1) if ratings else None

	out["files"] = frappe.get_list(
		"File",
		filters={"attached_to_doctype": "Customer Profile", "attached_to_name": customer_profile},
		fields=["name", "file_name", "file_url", "file_type", "creation"],
		order_by="creation desc", limit_page_length=20,
	)

	# ---- commercial documents (only when readable) ----
	out["documents"] = {}
	if customer and frappe.has_permission("Sales Invoice", "read"):
		out["documents"]["invoices"] = frappe.get_list(
			"Sales Invoice",
			filters={"customer": customer},
			fields=["name", "posting_date", "due_date", "grand_total", "outstanding_amount",
					"status", "docstatus"],
			order_by="posting_date desc", limit_page_length=15,
		)
	if customer and frappe.has_permission("Sales Order", "read"):
		out["documents"]["sales_orders"] = frappe.get_list(
			"Sales Order",
			filters={"customer": customer},
			fields=["name", "transaction_date", "delivery_date", "grand_total",
					"status", "docstatus"],
			order_by="transaction_date desc", limit_page_length=15,
		)
	if customer and frappe.has_permission("Sales Invoice", "read"):
		out["documents"]["quotations"] = frappe.get_list(
			"Quotation",
			filters={"party_name": customer},
			fields=["name", "transaction_date", "grand_total", "status", "docstatus"],
			order_by="transaction_date desc", limit_page_length=15,
		) if frappe.db.exists("DocType", "Quotation") else []

	out["totals"] = {
		"invoiced": sum(flt(i.grand_total) for i in out["documents"].get("invoices", [])),
		"outstanding": sum(flt(i.outstanding_amount) for i in out["documents"].get("invoices", [])),
		"orders": sum(flt(s.grand_total) for s in out["documents"].get("sales_orders", [])),
		"open_opps_value": sum(flt(o.deal_value) for o in out["opportunities"] if o.status == "Open"),
		"open_followups": sum(1 for f in out["follow_ups"] if f.status in ("Open", "In Progress")),
		"open_cases": sum(1 for c in out["cases"] if c.status not in ("Resolved", "Closed")),
	}
	return out
