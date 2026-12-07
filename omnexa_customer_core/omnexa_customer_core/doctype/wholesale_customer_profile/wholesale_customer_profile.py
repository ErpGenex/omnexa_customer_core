# Copyright (c) 2026, Omnexa and contributors
# License: MIT. See license.txt

import frappe
from frappe.model.document import Document


class WholesaleCustomerProfile(Document):
	def validate(self):
		self._sync_party()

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
