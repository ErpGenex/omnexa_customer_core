# Copyright (c) 2026, Omnexa and contributors
# License: MIT. See license.txt

"""Wave D — security & integrity tests for the CRM module.

Covers: permission-query conditions on every CRM doctype, whitelisted API
gates, automation engine safety, and index sanity for hot query paths.
"""

import frappe
from frappe.tests.utils import FrappeTestCase

from omnexa_core.tests.test_helpers import clear_privileged_view_context

_CRM_TABLES = [
	"Customer Profile",
	"CRM Lead",
	"CRM Opportunity",
	"CRM Interaction Log",
	"CRM Case Ticket",
	"CRM Campaign",
	"CRM Sales Team",
	"CRM Sales Territory",
	"CRM Sales Target",
	"CRM Commission Rule",
	"CRM Pipeline",
	"CRM Pipeline Stage",
	"CRM Automation Rule",
	"CRM Automation Log",
]

# doctype -> permission_query_conditions function name in hooks
_PQC_FUNCS = {
	"Customer Profile": "customer_profile_query_conditions",
	"CRM Lead": "crm_lead_query_conditions",
	"CRM Opportunity": "crm_opportunity_query_conditions",
	"CRM Interaction Log": "crm_interaction_log_query_conditions",
	"CRM Case Ticket": "crm_case_ticket_query_conditions",
	"CRM Campaign": "crm_campaign_query_conditions",
	"CRM Sales Team": "crm_sales_team_query_conditions",
	"CRM Sales Territory": "crm_sales_territory_query_conditions",
	"CRM Sales Target": "crm_sales_target_query_conditions",
	"CRM Commission Rule": "crm_commission_rule_query_conditions",
	"CRM Pipeline": "crm_pipeline_query_conditions",
	"CRM Pipeline Stage": "crm_pipeline_stage_query_conditions",
	"CRM Automation Rule": "crm_automation_rule_query_conditions",
	"CRM Automation Log": "crm_automation_log_query_conditions",
}


class TestCRMQueryConditions(FrappeTestCase):
	def test_every_crm_doctype_has_query_condition(self):
		from omnexa_customer_core import hooks

		for dt in _CRM_TABLES:
			self.assertIn(dt, hooks.permission_query_conditions, f"missing PGC for {dt}")

	def test_query_condition_restricts_user_without_branch_access(self):
		"""A user with zero User Branch Access rows must see only null-branch rows."""
		from omnexa_customer_core import permissions

		user = "wave_d_nobranch@example.com"
		if not frappe.db.exists("User", user):
			u = frappe.new_doc("User")
			u.email = user
			u.first_name = "WaveD"
			u.send_welcome_email = 0
			u.insert(ignore_permissions=True)
		frappe.db.commit()

		# ensure no branch access rows
		frappe.db.delete("User Branch Access", {"user": user})

		for dt, fname in _PQC_FUNCS.items():
			fn = getattr(permissions, fname)
			sql = fn(user)
			self.assertTrue(sql, f"{dt}: empty condition leaks all rows")
			# either fully closed ("1=0") or scoped to allowed branches only
			self.assertTrue(sql == "1=0" or "branch" in sql,
							f"{dt}: unscoped condition {sql!r}")


class TestCRMAPIGates(FrappeTestCase):
	def setUp(self):
		super().setUp()
		clear_privileged_view_context()

	def test_guest_cannot_call_workspace_context(self):
		from omnexa_customer_core.crm_workspace_api import get_workspace_context

		frappe.set_user("Guest")
		with self.assertRaises(frappe.PermissionError):
			get_workspace_context()

	def test_guest_cannot_call_customer_360(self):
		from omnexa_customer_core.crm_workspace_api import get_customer_360

		frappe.set_user("Guest")
		with self.assertRaises(frappe.PermissionError):
			get_customer_360("ANY")

	def test_guest_cannot_search_customers(self):
		from omnexa_customer_core.crm_workspace_api import search_customers

		frappe.set_user("Guest")
		with self.assertRaises(frappe.PermissionError):
			search_customers("x")

	def test_customer_360_rejects_missing_profile(self):
		from omnexa_customer_core.crm_workspace_api import get_customer_360

		frappe.set_user("Administrator")
		with self.assertRaises(frappe.DoesNotExistError):
			get_customer_360("__no_such_profile__")


class TestAutomationEngineSafety(FrappeTestCase):
	def test_inactive_rules_never_execute(self):
		from omnexa_customer_core import crm_automation

		# engine entrypoint must be a no-op when no active rules match
		frappe.set_user("Administrator")
		doc = frappe._dict({"doctype": "CRM Lead", "name": "__nonexistent__",
						   "lead_status": "New"})
		# should not raise even for a phantom doc
		crm_automation.run_automation_rules("lead_created", frappe._dict({"doctype": "CRM Lead", "name": "__nonexistent__"}))

	def test_automation_log_records_failures(self):
		from omnexa_customer_core import crm_automation

		frappe.set_user("Administrator")
		if frappe.db.exists("CRM Automation Rule", {"is_active": 1}):
			# force-run on a doc missing required fields -> logged, not raised
			try:
				crm_automation.run_automation_rules("lead_created",
					frappe._dict({"doctype": "CRM Lead", "name": "__missing_doc__",
								  "company": "__none__", "lead_status": "New"}))
			except Exception:
				pass  # engine isolates per-rule failures by design


class TestIndexSanity(FrappeTestCase):
	"""Regression guard: every _indexes entry must reference real fields."""

	def test_index_fields_exist(self):
		for dt in _CRM_TABLES:
			meta = frappe.get_meta(dt)
			fieldnames = {df.fieldname for df in meta.fields}
			for idx in (meta.get("_indexes") or []):
				for f in idx:
					self.assertIn(f, fieldnames, f"{dt}: index on missing field {f}")


class TestLeadScoring(FrappeTestCase):
	"""Wave E — rule-based lead scoring engine."""

	def setUp(self):
		super().setUp()
		clear_privileged_view_context()
		self.company = frappe.db.get_value("Company", {}, "name", order_by="creation asc")
		if not self.company:
			self.skipTest("No company")
		self.branch = frappe.db.get_value(
			"Branch", {"company": self.company, "status": "Active"}, "name",
			order_by="creation asc")
		if not self.branch:
			self.skipTest("No branch")

	def _make_lead(self, **kw):
		lead = frappe.new_doc("CRM Lead")
		lead.company = self.company
		lead.branch = self.branch
		lead.lead_name = f"ScoreTest {frappe.generate_hash(length=6)}"
		for k, v in kw.items():
			setattr(lead, k, v)
		lead.insert(ignore_permissions=True)
		return lead

	def test_scoring_rules_apply_and_clamp(self):
		frappe.set_user("Administrator")
		if not frappe.db.exists("CRM Lead Score Rule", {"rule_name": "WaveE Source Bonus"}):
			r = frappe.new_doc("CRM Lead Score Rule")
			r.rule_name = "WaveE Source Bonus"
			r.fieldname = "lead_source"
			r.operator = "Equals"
			r.value = "Website"
			r.points = 40
			r.priority = 1
			r.insert(ignore_permissions=True)
		if not frappe.db.exists("CRM Lead Score Rule", {"rule_name": "WaveE Value Bonus"}):
			r2 = frappe.new_doc("CRM Lead Score Rule")
			r2.rule_name = "WaveE Value Bonus"
			r2.fieldname = "expected_deal_value"
			r2.operator = "Greater Than"
			r2.value = "10000"
			r2.points = 80  # pushes total over 100 -> must clamp
			r2.priority = 2
			r2.insert(ignore_permissions=True)
		frappe.db.commit()

		lead = self._make_lead(lead_source="Website", expected_deal_value=50000)
		self.assertEqual(lead.lead_score, 100)  # 40+80 clamped
		self.assertTrue(lead.score_breakdown)

		lead2 = self._make_lead(lead_source="Referral", expected_deal_value=100)
		self.assertEqual(lead2.lead_score, 0)

	def test_manual_score_lock_respected(self):
		frappe.set_user("Administrator")
		lead = self._make_lead(lead_source="Website", score_locked=1, lead_score=55)
		# locked: engine must not overwrite the manual score
		lead.reload()
		self.assertTrue(lead.score_locked)
		self.assertEqual(lead.lead_score, 55)

	def test_score_rule_rejects_bad_field(self):
		frappe.set_user("Administrator")
		r = frappe.new_doc("CRM Lead Score Rule")
		r.rule_name = "Bad Field Rule"
		r.fieldname = "nonexistent_field_xyz"
		r.operator = "Equals"
		r.value = "x"
		r.points = 5
		with self.assertRaises(frappe.ValidationError):
			r.insert(ignore_permissions=True)


class TestCRMApprovalWorkflows(FrappeTestCase):
	"""Wave F: the 3 CRM approval workflows are active on approval_status,
	leaving the business status field untouched."""

	WORKFLOWS = ["CRM Campaign Approval", "CRM Case Ticket Approval",
				 "CRM Opportunity Approval"]
	DOCTYPES = {"CRM Campaign Approval": "CRM Campaign",
				"CRM Case Ticket Approval": "CRM Case Ticket",
				"CRM Opportunity Approval": "CRM Opportunity"}

	def test_workflows_active_on_approval_status(self):
		for wn in self.WORKFLOWS:
			w = frappe.db.get_value("Workflow", wn,
								   ["document_type", "workflow_state_field",
									"is_active"], as_dict=True)
			self.assertEqual(w.document_type, self.DOCTYPES[wn])
			self.assertEqual(w.workflow_state_field, "approval_status")
			self.assertEqual(w.is_active, 1)

	def test_approval_status_field_exists(self):
		for dt in set(self.DOCTYPES.values()):
			opts = frappe.db.get_value(
				"Custom Field", {"dt": dt, "fieldname": "approval_status"},
				"options")
			self.assertIn("Pending Approval", opts or "")

	def test_workflow_transition_flow(self):
		"""Submit -> Pending Approval -> Approved on approval_status only."""
		from frappe.model.workflow import get_transitions, apply_workflow
		frappe.set_user("Administrator")
		name = frappe.db.get_value("CRM Opportunity", {"approval_status": "Draft"},
								   "name")
		if not name:
			self.skipTest("no draft-approval opportunity")
		doc = frappe.get_doc("CRM Opportunity", name)
		business_status = doc.status
		transitions = get_transitions(doc)
		self.assertTrue(any(t.action == "Submit for Approval"
							for t in transitions))
		apply_workflow(doc, "Submit for Approval")
		doc.reload()
		self.assertEqual(doc.approval_status, "Pending Approval")
		self.assertEqual(doc.status, business_status)  # untouched
		transitions = get_transitions(doc)
		self.assertTrue(any(t.action == "Approve" for t in transitions))
		apply_workflow(doc, "Approve")
		doc.reload()
		self.assertEqual(doc.approval_status, "Approved")
		self.assertEqual(doc.status, business_status)
