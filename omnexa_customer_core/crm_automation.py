# Copyright (c) 2026, Omnexa and contributors
# License: MIT. See license.txt

"""CRM automation — scheduled alerts and dedupe helpers.

Daily job raises ToDos for overdue follow-ups so sales owners see them in
their standard Frappe task list. Idempotent: skips when an open ToDo for
the same record already exists.
"""

from __future__ import annotations

import frappe
from frappe.utils import getdate, nowdate


def _todo_exists(reference_type: str, reference_name: str) -> bool:
	return bool(
		frappe.db.exists(
			"ToDo",
			{
				"reference_type": reference_type,
				"reference_name": reference_name,
				"status": "Open",
			},
		)
	)


def _raise_todo(allocate_to, reference_type, reference_name, description):
	if not allocate_to or _todo_exists(reference_type, reference_name):
		return False
	frappe.get_doc(
		{
			"doctype": "ToDo",
			"allocated_to": allocate_to,
			"reference_type": reference_type,
			"reference_name": reference_name,
			"description": description,
			"date": nowdate(),
			"status": "Open",
		}
	).insert(ignore_permissions=True)
	return True


def daily_followup_alerts() -> dict:
	"""Raise ToDos for overdue CRM follow-ups. Safe to run daily."""
	today = getdate(nowdate())
	created = 0

	# 1) Leads whose next_follow_up_date has passed and are still open
	leads = frappe.get_all(
		"CRM Lead",
		filters={
			"next_follow_up_date": ["<", today],
			"lead_status": ["not in", ["Converted", "Disqualified", "Lost"]],
		},
		fields=["name", "lead_name", "assigned_to", "owner", "next_follow_up_date"],
	)
	for lead in leads:
		who = lead.assigned_to or lead.owner
		if _raise_todo(
			who,
			"CRM Lead",
			lead.name,
			f"CRM Lead {lead.lead_name or lead.name}: "
			f"follow-up overdue since {lead.next_follow_up_date}",
		):
			created += 1

	# 2) Customer Follow Up rows still open past due_date
	followups = frappe.get_all(
		"Customer Follow Up",
		filters={
			"due_date": ["<", today],
			"status": ["in", ["Open", "In Progress"]],
		},
		fields=["name", "follow_up_owner", "owner", "customer_profile", "due_date"],
	)
	for fu in followups:
		who = fu.follow_up_owner or fu.owner
		if _raise_todo(
			who,
			"Customer Follow Up",
			fu.name,
			f"Follow-up {fu.name} overdue since {fu.due_date}"
			+ (f" — profile {fu.customer_profile}" if fu.customer_profile else ""),
		):
			created += 1

	# 3) Opportunities approaching/past expected closing date while still Open
	opps = frappe.get_all(
		"CRM Opportunity",
		filters={
			"expected_closing_date": ["<", today],
			"status": "Open",
		},
		fields=["name", "opportunity_title", "opportunity_owner", "owner", "expected_closing_date"],
	)
	for opp in opps:
		who = opp.opportunity_owner or opp.owner
		if _raise_todo(
			who,
			"CRM Opportunity",
			opp.name,
			f"Opportunity {opp.opportunity_title or opp.name}: "
			f"expected close {opp.expected_closing_date} has passed",
		):
			created += 1

	frappe.db.commit()
	return {"todos_created": created, "leads": len(leads), "followups": len(followups), "opportunities": len(opps)}


_PIPELINE_COLUMNS = [
	("Prospect", "Blue"),
	("Qualified", "Cyan"),
	("Proposal", "Light Blue"),
	("Negotiation", "Orange"),
	("Won", "Green"),
	("Lost", "Red"),
]

_DEFAULT_STAGES = [
	# (stage_name, order, stage_type, default_probability, kanban_indicator)
	("Prospect", 1, "Open", 10, "Blue"),
	("Qualified", 2, "Open", 25, "Cyan"),
	("Proposal", 3, "Open", 50, "Light Blue"),
	("Negotiation", 4, "Open", 75, "Orange"),
	("Won", 5, "Won", 100, "Green"),
	("Lost", 6, "Lost", 0, "Red"),
]


def _ensure_default_pipeline() -> bool:
	"""Seed the default sales pipeline and its stages. Returns True if created."""
	created = False
	if not frappe.db.exists("CRM Pipeline", "Default Sales Pipeline"):
		frappe.get_doc(
			{
				"doctype": "CRM Pipeline",
				"pipeline_name": "Default Sales Pipeline",
				"is_default": 1,
			}
		).insert(ignore_permissions=True)
		created = True

	for name, order, stage_type, probability, _indicator in _DEFAULT_STAGES:
		if not frappe.db.exists("CRM Pipeline Stage", name):
			frappe.get_doc(
				{
					"doctype": "CRM Pipeline Stage",
					"stage_name": name,
					"pipeline": "Default Sales Pipeline",
					"stage_order": order,
					"stage_type": stage_type,
					"default_probability": probability,
					"is_active": 1,
				}
			).insert(ignore_permissions=True)
			created = True
	return created


def ensure_crm_pipeline_views() -> dict:
	"""Idempotently create the CRM Opportunity kanban board and calendar view.

	Runs from the after_migrate hook so every server gets the same pipeline
	views without manual setup.
	"""
	created = []
	if _ensure_default_pipeline():
		created.append("pipeline")

	if not frappe.db.exists("Kanban Board", "CRM Opportunity Pipeline"):
		frappe.get_doc(
			{
				"doctype": "Kanban Board",
				"kanban_board_name": "CRM Opportunity Pipeline",
				"reference_doctype": "CRM Opportunity",
				"field_name": "stage",
				"columns": [
					{
						"column_name": name,
						"status": "Active",
						"indicator": indicator,
						"order": str(idx),
					}
					for idx, (name, indicator) in enumerate(_PIPELINE_COLUMNS)
				],
				"fields": frappe.as_json(
					[
						"opportunity_title",
						"deal_value",
						"expected_closing_date",
						"probability_percent",
						"customer_profile",
						"opportunity_owner",
					]
				),
				"show_labels": 1,
				"private": 0,
			}
		).insert(ignore_permissions=True)
		created.append("kanban")

	if not frappe.db.exists("Calendar View", "CRM Opportunity Calendar"):
		frappe.get_doc(
			{
				"doctype": "Calendar View",
				"name": "CRM Opportunity Calendar",
				"reference_doctype": "CRM Opportunity",
				"subject_field": "opportunity_title",
				"start_date_field": "expected_closing_date",
				"end_date_field": "next_action_date",
				"all_day": 1,
			}
		).insert(ignore_permissions=True)
		created.append("calendar")

	if created:
		frappe.db.commit()
	return {"created": created}


# ---------------------------------------------------------------------------
# Automation rules engine
# ---------------------------------------------------------------------------

_TRIGGER_DOCTYPES = {
	"Lead Created": "CRM Lead",
	"Opportunity Created": "CRM Opportunity",
	"Opportunity Stage Changed": "CRM Opportunity",
	"Case Created": "CRM Case Ticket",
	"Feedback Created": "Customer Feedback",
}

_OWNER_FIELDS = {
	"CRM Lead": ("assigned_to", "owner"),
	"CRM Opportunity": ("opportunity_owner", "owner"),
	"CRM Case Ticket": ("assigned_to", "owner"),
	"Customer Feedback": ("feedback_owner", "owner"),
	"Customer Follow Up": ("follow_up_owner", "owner"),
}


def _rule_matches_scope(rule: dict, doc) -> bool:
	for field in ("company", "branch", "activity"):
		rule_val = rule.get(field)
		if rule_val and doc.get(field) != rule_val:
			return False
	cond_field = rule.get("condition_field")
	if cond_field:
		actual = doc.get(cond_field)
		if str(actual or "") != str(rule.get("condition_value") or ""):
			return False
	return True


def _render_template(text: str, doc) -> str:
	"""Replace {field_name} placeholders with document values."""
	out = text or ""
	for field in doc.meta.get_valid_columns():
		out = out.replace("{" + field + "}", str(doc.get(field) or ""))
	return out


def _execute_rule(rule: dict, doc, trigger_event: str) -> str:
	if rule.action_type == "Create ToDo":
		assignee = rule.get("assign_to")
		if not assignee:
			for f in _OWNER_FIELDS.get(doc.doctype, ("owner",)):
				assignee = doc.get(f)
				if assignee:
					break
		if not assignee:
			return "skipped: no assignee"
		description = _render_template(rule.todo_description, doc)
		frappe.get_doc(
			{
				"doctype": "ToDo",
				"allocated_to": assignee,
				"reference_type": doc.doctype,
				"reference_name": doc.name,
				"description": f"[CRM Automation: {rule.rule_name}] {description}",
				"date": nowdate(),
				"status": "Open",
			}
		).insert(ignore_permissions=True)
		return f"todo -> {assignee}"

	if rule.action_type == "Set Field":
		# db.set_value avoids recursion through validate hooks; guard against
		# rules that would retrigger the same event (e.g. setting stage).
		frappe.flags.crm_automation_setting = True
		try:
			frappe.db.set_value(doc.doctype, doc.name, rule.set_fieldname, rule.set_value)
		finally:
			frappe.flags.crm_automation_setting = False
		return f"set {rule.set_fieldname} = {rule.set_value}"

	return f"unknown action {rule.action_type}"


def _log_execution(rule: dict, doc, trigger_event: str, result: str | None, error: str | None):
	try:
		frappe.get_doc(
			{
				"doctype": "CRM Automation Log",
				"rule": rule.name,
				"trigger_event": trigger_event,
				"document_type": doc.doctype,
				"document": doc.name,
				"action_type": rule.action_type,
				"result": result,
				"error": error,
				"executed_at": frappe.utils.now_datetime(),
			}
		).insert(ignore_permissions=True)
	except Exception:
		pass  # logging must never break the triggering document


def run_automation_rules(trigger_event: str, doc) -> dict:
	"""Fire all active CRM Automation Rules matching the trigger event.

	Called from doc_events; each rule is isolated — failures are logged and
	never abort the triggering document's save.
	"""
	doctype = _TRIGGER_DOCTYPES.get(trigger_event)
	if not doctype or doc.doctype != doctype:
		return {"fired": 0}
	if getattr(frappe.flags, "crm_automation_setting", False):
		return {"fired": 0}

	rules = frappe.get_all(
		"CRM Automation Rule",
		filters={"is_active": 1, "trigger_event": trigger_event},
		fields=["name", "rule_name", "action_type", "assign_to", "todo_description",
				"set_fieldname", "set_value", "condition_field", "condition_value",
				"company", "branch", "activity"],
	)
	fired = 0
	for r in rules:
		if not _rule_matches_scope(r, doc):
			continue
		try:
			result = _execute_rule(r, doc, trigger_event)
			_log_execution(r, doc, trigger_event, result=result, error=None)
			fired += 1
		except Exception as exc:
			frappe.log_error(f"CRM automation rule {r.name} failed: {exc}")
			_log_execution(r, doc, trigger_event, result=None, error=str(exc)[:500])
	return {"fired": fired}


def on_opportunity_update(doc, method=None):
	"""doc_events on_update handler — fires stage-change rules only."""
	if doc.has_value_changed("stage"):
		run_automation_rules("Opportunity Stage Changed", doc)


def on_lead_created(doc, method=None):
	run_automation_rules("Lead Created", doc)


def on_opportunity_created(doc, method=None):
	run_automation_rules("Opportunity Created", doc)


def on_case_created(doc, method=None):
	run_automation_rules("Case Created", doc)


def on_feedback_created(doc, method=None):
	run_automation_rules("Feedback Created", doc)
