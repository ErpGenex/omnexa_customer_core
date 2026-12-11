# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class CRMLead(Document):
	def validate(self):
		self._validate_branch_company_match()
		self._validate_score()
		self._warn_duplicate()

	def _warn_duplicate(self):
		"""Non-blocking warning when another open lead shares mobile or email."""
		if not self.is_new() and not (
			self.has_value_changed("mobile_no") or self.has_value_changed("email")
		):
			return
		base = {
			"name": ["!=", self.name or ""],
			"lead_status": ["not in", ["Converted", "Disqualified", "Lost"]],
		}
		dup = None
		if self.mobile_no:
			dup = frappe.db.get_value("CRM Lead", {**base, "mobile_no": self.mobile_no}, "name")
		if not dup and self.email:
			dup = frappe.db.get_value("CRM Lead", {**base, "email": self.email}, "name")
		if dup:
			frappe.msgprint(
				_("Possible duplicate lead: {0} shares contact details.").format(dup),
				title=_("Duplicate Warning"),
				indicator="orange",
				alert=True,
			)

	def _validate_branch_company_match(self):
		branch_company = frappe.db.get_value("Branch", self.branch, "company")
		if not branch_company:
			frappe.throw(_("Branch does not exist."), title=_("Branch"))
		if branch_company != self.company:
			frappe.throw(_("Branch belongs to another company."), title=_("Branch"))

	def _validate_score(self):
		if flt(self.lead_score) < 0 or flt(self.lead_score) > 100:
			frappe.throw(_("Lead Score must be between 0 and 100."), title=_("Lead Score"))

