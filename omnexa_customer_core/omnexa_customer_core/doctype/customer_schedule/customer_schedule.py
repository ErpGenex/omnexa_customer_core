# Copyright (c) 2026, Omnexa and contributors
# License: MIT. See license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import get_time, get_datetime


class CustomerSchedule(Document):
	def validate(self):
		self._validate_branch_company()
		self._validate_times()
		self._compute_slot_datetimes()
		self._check_conflicts()

	def _validate_branch_company(self):
		if not self.branch:
			return
		branch_company = frappe.db.get_value("Branch", self.branch, "company")
		if branch_company and branch_company != self.company:
			frappe.throw(_("Branch must belong to the same company."), title=_("Validation"))

	def _validate_times(self):
		if self.schedule_date and self.start_time and self.end_time:
			if get_time(self.end_time) <= get_time(self.start_time):
				frappe.throw(_("End Time must be after Start Time."), title=_("Validation"))

	def _compute_slot_datetimes(self):
		if self.schedule_date and self.start_time and self.end_time:
			self.slot_start = get_datetime(f"{self.schedule_date} {self.start_time}")
			self.slot_end = get_datetime(f"{self.schedule_date} {self.end_time}")

	def _check_conflicts(self):
		if self.status == "Cancelled" or not self.slot_start:
			return
		from omnexa_core.omnexa_core.schedule_engine import find_conflicts

		conflicts = find_conflicts(
			"Customer Schedule",
			self.slot_start,
			self.slot_end,
			customer=self.customer,
			exclude_name=None if self.is_new() else self.name,
		)
		if conflicts:
			frappe.throw(
				_("Customer already has an active schedule overlapping this slot."),
				title=_("Schedule Conflict"),
			)
