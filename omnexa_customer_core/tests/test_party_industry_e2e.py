# Copyright (c) 2026, Omnexa and contributors
# License: MIT. See license.txt

"""E2E: industry profile scenarios over the Party registry (Phase 13)."""

import frappe
from frappe.tests.utils import FrappeTestCase
from frappe.utils import random_string

from omnexa_core.tests.test_helpers import clear_privileged_view_context
from omnexa_customer_core.party_api import get_party_360


class TestPartyIndustryE2E(FrappeTestCase):
	def setUp(self):
		super().setUp()
		clear_privileged_view_context()
		frappe.set_user("Administrator")
		self.company = frappe.db.get_value("Company", {}, "name", order_by="creation asc")
		self.suffix = random_string(6)
		self._cleanup = []

	def tearDown(self):
		for dt, name in reversed(self._cleanup):
			try:
				if frappe.db.exists(dt, name):
					frappe.delete_doc(dt, name, force=True, ignore_permissions=True)
			except Exception:
				pass
		frappe.db.commit()
		super().tearDown()

	def _make_customer(self, tag, activity=None):
		cust = frappe.new_doc("Customer")
		cust.customer_name = f"E2E {tag} {self.suffix}"
		cust.customer_group = frappe.db.get_value("Customer Group", {}, "name")
		cust.territory = frappe.db.get_value("Territory", {}, "name")
		if self.company:
			cust.company = self.company
		if activity:
			cust.activity = activity
		cust.insert(ignore_permissions=True)
		self._cleanup.append(("Customer", cust.name))
		return cust

	def test_customer_gets_party_envelope(self):
		cust = self._make_customer("cust")
		party = frappe.db.get_value("Customer", cust.name, "party")
		self.assertTrue(party, "Customer should auto-get a Party envelope")
		self.assertTrue(frappe.db.exists("Party", party))

	def test_contractor_profile_links_party(self):
		cust = self._make_customer("ctr")
		party = frappe.db.get_value("Customer", cust.name, "party")
		prof = frappe.new_doc("Contractor Profile")
		prof.party = party
		prof.linked_customer = cust.name
		prof.contractor_grade = "Grade 3"
		prof.cr_number = f"CR-{self.suffix}"
		prof.insert(ignore_permissions=True)
		self._cleanup.append(("Contractor Profile", prof.name))
		self.assertEqual(prof.party, party)
		# party 360 sees the profile
		data = get_party_360(party)
		names = [p["name"] for p in data.get("inbound_profiles", [])]
		self.assertIn(prof.name, names)

	def test_farmer_profile_and_activity_scope(self):
		cust = self._make_customer("farm")
		party = frappe.db.get_value("Customer", cust.name, "party")
		prof = frappe.new_doc("Farmer Profile")
		prof.party = party
		prof.farm_size = 12.5
		prof.irrigation_type = "Drip"
		prof.insert(ignore_permissions=True)
		self._cleanup.append(("Farmer Profile", prof.name))
		data = get_party_360(party)
		dts = [p["doctype"] for p in data.get("inbound_profiles", [])]
		self.assertIn("Farmer Profile", dts)

	def test_profile_requires_party(self):
		prof = frappe.new_doc("Service Customer Profile")
		prof.service_tier = "Gold"
		self.assertRaises(frappe.ValidationError, prof.insert, ignore_permissions=True)
