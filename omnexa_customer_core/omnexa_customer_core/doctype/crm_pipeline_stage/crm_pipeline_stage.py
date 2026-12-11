# Copyright (c) 2026, Omnexa and contributors
# License: MIT. See license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class CRMPipelineStage(Document):
	def validate(self):
		if self.default_probability is not None and not (0 <= self.default_probability <= 100):
			frappe.throw(_("Default probability must be between 0 and 100"))

	def on_trash(self):
		if frappe.db.exists("CRM Opportunity", {"stage": self.name}):
			frappe.throw(
				_("Cannot delete stage {0}: it is used by existing opportunities").format(self.name)
			)
