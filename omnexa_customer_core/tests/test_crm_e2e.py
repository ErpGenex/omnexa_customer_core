# Copyright (c) 2026, Omnexa and contributors
# License: MIT. See license.txt

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import random_string

from omnexa_core.tests.test_helpers import clear_privileged_view_context


class TestCRME2E(FrappeTestCase):
	def setUp(self):
		super().setUp()
		clear_privileged_view_context()
		self.company = frappe.db.get_value("Company", {}, "name", order_by="creation asc")
		if not self.company:
			self.skipTest("No company")
		self.branch = frappe.db.get_value(
			"Branch", {"company": self.company, "status": "Active"
	}, "name", order_by="creation asc"
		)
		if not self.branch:
			self.skipTest("No branch")

	def test_crm_lead_create_and_validate_score(self):
		lead = frappe.new_doc("CRM Lead")
		lead.company = self.company
		lead.branch = self.branch
		lead.lead_name = f"Lead {random_string(5)}"
		lead.lead_score = 75
		lead.insert(ignore_permissions=True)
		self.assertTrue(frappe.db.exists("CRM Lead", lead.name))

	def test_crm_lead_rejects_invalid_score(self):
		lead = frappe.new_doc("CRM Lead")
		lead.company = self.company
		lead.branch = self.branch
		lead.lead_name = f"Bad {random_string(4)}"
		lead.lead_score = 150
		with self.assertRaises(frappe.ValidationError):
			lead.insert(ignore_permissions=True)

	def test_crm_pipeline_report_runs(self):
		from omnexa_customer_core.omnexa_customer_core.report.crm_pipeline_value.crm_pipeline_value import (
			execute,
		)

		out = execute({"company": self.company
	})
		cols, data = out[0], out[1]
		self.assertTrue(cols)
		self.assertIsInstance(data, list)

	def test_preview_sector_kpi_api(self):
		from omnexa_customer_core.api import preview_sector_kpi

		frappe.set_user("Administrator")
		out = preview_sector_kpi()
		self.assertIsInstance(out, dict)

	def test_convert_lead_creates_profile_customer_and_is_idempotent(self):
		from omnexa_customer_core.crm_workflow import convert_lead

		lead = frappe.new_doc("CRM Lead")
		lead.company = self.company
		lead.branch = self.branch
		lead.lead_name = f"Conv {random_string(5)}"
		lead.organization = f"Org {random_string(6)}"
		lead.email = f"{random_string(6)}@example.com"
		lead.expected_deal_value = 5000
		lead.insert(ignore_permissions=True)

		frappe.set_user("Administrator")
		res = convert_lead(lead.name)
		self.assertFalse(res["already_converted"])
		self.assertTrue(frappe.db.exists("Customer Profile", res["customer_profile"]))
		self.assertTrue(res.get("customer"))

		lead.reload()
		self.assertEqual(lead.lead_status, "Converted")
		self.assertEqual(lead.converted_profile, res["customer_profile"])

		# second call must not duplicate anything
		res2 = convert_lead(lead.name)
		self.assertTrue(res2["already_converted"])
		self.assertEqual(res2["customer_profile"], res["customer_profile"])

	def test_convert_lead_with_opportunity(self):
		from omnexa_customer_core.crm_workflow import convert_lead

		lead = frappe.new_doc("CRM Lead")
		lead.company = self.company
		lead.branch = self.branch
		lead.lead_name = f"ConvOpp {random_string(4)}"
		lead.organization = f"Org {random_string(6)}"
		lead.insert(ignore_permissions=True)

		frappe.set_user("Administrator")
		res = convert_lead(lead.name, create_opportunity=1)
		self.assertTrue(res.get("opportunity"))
		opp = frappe.get_doc("CRM Opportunity", res["opportunity"])
		self.assertEqual(opp.customer_profile, res["customer_profile"])
		self.assertEqual(opp.company, self.company)

	def test_quotation_from_opportunity(self):
		from omnexa_customer_core.crm_workflow import (
			convert_lead,
			create_quotation_from_opportunity,
		)

		lead = frappe.new_doc("CRM Lead")
		lead.company = self.company
		lead.branch = self.branch
		lead.lead_name = f"ConvQ {random_string(4)}"
		lead.organization = f"Org {random_string(6)}"
		lead.insert(ignore_permissions=True)

		frappe.set_user("Administrator")
		res = convert_lead(lead.name, create_opportunity=1)
		q = create_quotation_from_opportunity(res["opportunity"])
		self.assertTrue(q.get("quotation"))
		self.assertTrue(frappe.db.exists("Sales Quotation", q["quotation"]))

		# idempotent
		q2 = create_quotation_from_opportunity(res["opportunity"])
		self.assertTrue(q2["already_exists"])
		self.assertEqual(q2["quotation"], q["quotation"])

		opp = frappe.get_doc("CRM Opportunity", res["opportunity"])
		self.assertEqual(opp.quotation, q["quotation"])
