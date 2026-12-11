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
