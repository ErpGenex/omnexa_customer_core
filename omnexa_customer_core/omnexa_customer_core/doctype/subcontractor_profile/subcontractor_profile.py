# Copyright (c) 2026, Omnexa and contributors
# License: MIT. See license.txt

import frappe
from frappe import _
from frappe.model.document import Document


class SubcontractorProfile(Document):
	def validate(self):
		self._sync_party()
		self._guard_approval()
	def _guard_approval(self):
		"""approval_status transitions need an approver role; Approved stamps user/date."""
		before = self.get_doc_before_save()
		was = before.approval_status if before else None
		if self.approval_status == "Approved" and was != "Approved":
			roles = set(frappe.get_roles())
			if not ({"System Manager", "Projects Manager", "Purchase Manager"} & roles):
				frappe.throw(
					_("Only users with a manager role can approve a {0}.").format(self.doctype),
					title=_("Approval Required"),
				)
		if self.approval_status == "Approved":
			if not self.approved_by:
				self.approved_by = frappe.session.user
			if not self.approved_on:
				from frappe.utils import nowdate
				self.approved_on = nowdate()


	def _sync_party(self):
		if self.party:
			return
		for dt, fn in (("Customer", "linked_customer"), ("Supplier", "linked_supplier")):
			ref = self.get(fn)
			if ref:
				p = frappe.db.get_value(dt, ref, "party")
				if p:
					self.party = p
					return
