# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import cint, flt, today


class CustomerProfile(Document):
	def validate(self):
		self._validate_branch_company_match()
		self._validate_unique_code()
		self._sync_outstanding_balance()
		self._validate_credit_risk_bounds()
		self._compute_health_metrics()

	def _validate_branch_company_match(self):
		branch_company = frappe.db.get_value("Branch", self.branch, "company")
		if not branch_company:
			frappe.throw(_("Branch does not exist."), title=_("Branch"))
		if branch_company != self.company:
			frappe.throw(_("Branch belongs to another company."), title=_("Branch"))

	def _validate_unique_code(self):
		existing = frappe.db.get_value(
			"Customer Profile",
			{"company": self.company, "customer_code": self.customer_code
	},
			"name",
		)
		if existing and existing != self.name:
			frappe.throw(_("Customer Code must be unique per company."), title=_("Duplicate"))

	def _sync_outstanding_balance(self):
		if not self.linked_customer:
			self.outstanding_balance = 0
			return
		outstanding = frappe.db.sql(
			"""
			SELECT COALESCE(SUM(outstanding_amount), 0)
			FROM `tabSales Invoice`
			WHERE customer = %s AND company = %s AND docstatus = 1
			""",
			(self.linked_customer, self.company),
		)[0][0]
		self.outstanding_balance = flt(outstanding, 2)

	def _validate_credit_risk_bounds(self):
		if flt(self.risk_score) < 0 or flt(self.risk_score) > 100:
			frappe.throw(_("Risk Score must be between 0 and 100."), title=_("Risk Score"))

	def _compute_health_metrics(self):
		"""Derive retention metrics from real transactional data.

		Health score = recency (40) + ticket load (30) + revenue (30).
		"""
		last_interaction = frappe.db.get_value(
			"CRM Interaction Log",
			{"customer_profile": self.name},
			"MAX(interaction_date)",
		)
		self.last_interaction_date = last_interaction

		self.open_case_tickets = frappe.db.count(
			"CRM Case Ticket",
			{"customer_profile": self.name, "status": ["not in", ["Resolved", "Closed"]]},
		)

		self.lifetime_revenue = 0
		if self.linked_customer:
			self.lifetime_revenue = flt(
				frappe.db.sql(
					"""
					SELECT COALESCE(SUM(grand_total), 0)
					FROM `tabSales Invoice`
					WHERE customer = %s AND company = %s AND docstatus = 1
					""",
					(self.linked_customer, self.company),
				)[0][0],
				2,
			)

		days = None
		if last_interaction:
			from frappe.utils import datediff

			days = datediff(today(), last_interaction)
		if days is None:
			recency = 0
		elif days <= 30:
			recency = 40
		elif days <= 90:
			recency = 30
		elif days <= 180:
			recency = 20
		else:
			recency = 10

		open_tickets = cint(self.open_case_tickets)
		ticket_score = 30 if open_tickets == 0 else 20 if open_tickets == 1 else 10 if open_tickets == 2 else 0

		revenue_score = 30 if flt(self.lifetime_revenue) > 0 else 10

		self.health_score = min(100, recency + ticket_score + revenue_score)

