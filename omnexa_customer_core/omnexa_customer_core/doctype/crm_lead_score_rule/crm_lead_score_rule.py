# Copyright (c) 2026, Omnexa and contributors
# License: MIT. See license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class CRMLeadScoreRule(Document):
	def validate(self):
		meta = frappe.get_meta("CRM Lead")
		if not meta.has_field(self.fieldname):
			frappe.throw(
				_("Field {0} does not exist on CRM Lead.").format(self.fieldname),
				title=_("Invalid Field"),
			)
		needs_value = self.operator not in ("Is Set", "Is Not Set")
		if needs_value and not (self.value or "").strip():
			frappe.throw(
				_("Value is required for operator {0}.").format(self.operator),
				title=_("Missing Value"),
			)
