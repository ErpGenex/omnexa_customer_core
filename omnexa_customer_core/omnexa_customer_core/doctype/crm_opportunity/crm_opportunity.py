# Copyright (c) 2026, Omnexa and contributors
# License: See license.txt

import frappe
from frappe import _
from frappe.model.document import Document
from frappe.utils import flt


class CRMOpportunity(Document):
	def validate(self):
		self._validate_branch_company_match()
		self._validate_probability()
		self._sync_status_from_stage()
		self._apply_stage_probability()
		self._derive_commercials()

	def _validate_branch_company_match(self):
		branch_company = frappe.db.get_value("Branch", self.branch, "company")
		if not branch_company:
			frappe.throw(_("Branch does not exist."), title=_("Branch"))
		if branch_company != self.company:
			frappe.throw(_("Branch belongs to another company."), title=_("Branch"))

	def _validate_probability(self):
		if flt(self.probability_percent) < 0 or flt(self.probability_percent) > 100:
			frappe.throw(_("Probability must be between 0 and 100."), title=_("Probability"))

	def _derive_commercials(self):
		"""expected_profit = deal_value - expected_cost; weighted_value = deal_value * probability/100."""
		self.expected_profit = flt(self.deal_value) - flt(self.expected_cost)
		self.weighted_value = flt(self.deal_value) * flt(self.probability_percent) / 100

	_STAGE_PROBABILITY = {
		"Prospect": 10,
		"Qualified": 25,
		"Proposal": 50,
		"Negotiation": 75,
		"Won": 100,
		"Lost": 0,
	}

	def _apply_stage_probability(self):
		"""Keep probability aligned with stage defaults.

		Fills empty values and follows stage changes while the probability
		still equals the previous stage's auto-default; a manually entered
		value is never overwritten.
		"""
		before = self.get_doc_before_save()
		target = self._STAGE_PROBABILITY.get(self.stage)
		if target is None:
			return
		if self.probability_percent in (None, 0):
			self.probability_percent = target
		elif before and flt(self.probability_percent) == flt(
			self._STAGE_PROBABILITY.get(before.stage, -1)
		):
			self.probability_percent = target

	def _sync_status_from_stage(self):
		if self.stage == "Won":
			self.status = "Won"
			self.probability_percent = 100
		elif self.stage == "Lost":
			self.status = "Lost"
			self.probability_percent = 0
		elif self.status not in ("Won", "Lost"):
			self.status = "Open"

