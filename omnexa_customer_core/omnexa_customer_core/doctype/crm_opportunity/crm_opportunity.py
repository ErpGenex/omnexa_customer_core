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

	def _stage_meta(self, stage_name):
		"""Return (stage_type, default_probability) for a pipeline stage.

		Falls back to name-based defaults when the stage record is missing
		or fields are unset, keeping legacy behaviour intact.
		"""
		if not stage_name:
			return None, None
		meta = frappe.db.get_value(
			"CRM Pipeline Stage",
			stage_name,
			["stage_type", "default_probability"],
			as_dict=True,
		)
		stage_type = meta.stage_type if meta and meta.stage_type else None
		probability = meta.default_probability if meta else None
		if stage_type is None:
			stage_type = {"Won": "Won", "Lost": "Lost"}.get(stage_name, "Open")
		if probability is None:
			probability = self._STAGE_PROBABILITY.get(stage_name)
		return stage_type, flt(probability) if probability is not None else None

	def _apply_stage_probability(self):
		"""Keep probability aligned with stage defaults.

		Fills empty values and follows stage changes while the probability
		still equals the previous stage's auto-default; a manually entered
		value is never overwritten.
		"""
		before = self.get_doc_before_save()
		_, target = self._stage_meta(self.stage)
		if target is None:
			return
		if self.probability_percent in (None, 0):
			self.probability_percent = target
		elif before:
			_, old_target = self._stage_meta(before.stage)
			if old_target is not None and flt(self.probability_percent) == flt(old_target):
				self.probability_percent = target

	def _sync_status_from_stage(self):
		stage_type, _ = self._stage_meta(self.stage)
		if stage_type == "Won":
			self.status = "Won"
			self.probability_percent = 100
		elif stage_type == "Lost":
			self.status = "Lost"
			self.probability_percent = 0
		elif self.status not in ("Won", "Lost"):
			self.status = "Open"

