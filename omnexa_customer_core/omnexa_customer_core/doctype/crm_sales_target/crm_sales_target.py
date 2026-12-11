# Copyright (c) 2026, Omnexa and contributors
# License: MIT. See license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class CRMSalesTarget(Document):
	def validate(self):
		self._check_duplicate()

	def _check_duplicate(self):
		filters = {
			"user": self.user,
			"period_year": self.period_year,
			"period_month": self.period_month,
		}
		if self.sales_team:
			filters["sales_team"] = self.sales_team
		existing = frappe.db.get_value("CRM Sales Target", filters, "name")
		if existing and existing != self.name:
			frappe.throw(
				_("A sales target already exists for this user/team in the same period: {0}").format(
					existing
				)
			)
