import frappe
from frappe.model.document import Document
from frappe.utils import add_days, cint, today


class CustomerFollowUp(Document):
	def on_update(self):
		if (
			self.is_recurring
			and cint(self.repeat_days) > 0
			and self.status == "Completed"
			and self.has_value_changed("status")
		):
			next_doc = frappe.copy_doc(self)
			next_doc.status = "Open"
			next_doc.outcome = None
			next_doc.due_date = add_days(today(), cint(self.repeat_days))
			next_doc.insert(ignore_permissions=True)
