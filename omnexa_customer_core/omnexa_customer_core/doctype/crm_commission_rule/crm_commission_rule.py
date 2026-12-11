# Copyright (c) 2026, Omnexa and contributors
# License: MIT. See license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class CRMCommissionRule(Document):
	def validate(self):
		if self.applies_to == "Sales Team" and not self.sales_team:
			frappe.throw(_("Sales Team is required when the rule applies to a sales team"))
		if self.commission_percent is not None and not (0 <= self.commission_percent <= 100):
			frappe.throw(_("Commission percent must be between 0 and 100"))
		if self.valid_from and self.valid_to and self.valid_to < self.valid_from:
			frappe.throw(_("Valid To cannot be before Valid From"))
