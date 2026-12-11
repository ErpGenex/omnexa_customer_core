# Copyright (c) 2026, Omnexa and contributors
# License: MIT. See license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class CRMAutomationRule(Document):
	def validate(self):
		if self.action_type == "Create ToDo" and not self.todo_description:
			frappe.throw(_("ToDo description is required for the Create ToDo action"))
		if self.action_type == "Set Field" and not (self.set_fieldname and self.set_value):
			frappe.throw(_("Field name and value are required for the Set Field action"))
