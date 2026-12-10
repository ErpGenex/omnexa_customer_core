# Copyright (c) 2026, Omnexa and contributors
# License: MIT
"""CRM lifecycle workflow — lead conversion and opportunity → quotation.

Server-side, transaction-safe conversions that reuse ERPGenex masters
(Customer Profile → ERPNext Customer → Party envelope → Quotation) instead
of creating parallel CRM-only records.
"""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import cint, flt, getdate, nowdate


def _check_perm(doctype: str, ptype: str = "write"):
	if not frappe.has_permission(doctype, ptype):
		frappe.throw(_("Not permitted: {0} on {1}").format(ptype, doctype), frappe.PermissionError)


def _resolve_scope(doc) -> dict:
	"""Company/branch/activity for created docs — inherit from the source doc."""
	return {
		"company": doc.company,
		"branch": doc.branch,
		"activity": doc.activity,
	}


def _find_or_create_customer_profile(lead) -> str:
	"""Return a Customer Profile name for this lead, creating one if needed."""
	if lead.converted_profile and frappe.db.exists("Customer Profile", lead.converted_profile):
		return lead.converted_profile

	name = (lead.organization or lead.contact_person or lead.lead_name or lead.name or "").strip()
	if not name:
		frappe.throw(_("Lead has no organization/contact name to convert."), title=_("Conversion"))

	# dedupe: an active profile with same name in same company
	existing = frappe.db.get_value(
		"Customer Profile",
		{"customer_name": name, "company": lead.company, "status": "Active"},
		"name",
	)
	if existing:
		return existing

	profile = frappe.get_doc({
		"doctype": "Customer Profile",
		"customer_code": "LD-" + lead.name,
		"customer_name": name,
		"customer_type": "Corporate" if lead.organization else "Individual",
		"mobile_no": lead.mobile_no,
		"email": lead.email,
		"status": "Active",
		**_resolve_scope(lead),
	})
	profile.insert(ignore_permissions=True)
	return profile.name


def _ensure_linked_customer(profile_name: str) -> str | None:
	"""Ensure the profile has an ERPNext Customer; create one if missing."""
	cp = frappe.get_doc("Customer Profile", profile_name)
	if cp.linked_customer and frappe.db.exists("Customer", cp.linked_customer):
		return cp.linked_customer

	# reuse an existing Customer with the same name in this company
	cust_name = frappe.db.get_value(
		"Customer",
		{"customer_name": cp.customer_name, "company": cp.company},
		"name",
	)
	if not cust_name:
		cust = frappe.get_doc({
			"doctype": "Customer",
			"customer_name": cp.customer_name,
			"customer_type": "Company" if cp.customer_type == "Corporate" else "Individual",
			"company": cp.company,
			"status": "Active",
			"tax_id": cp.tax_id,
			"email": cp.email,
			"phone": cp.mobile_no,
		})
		cust.insert(ignore_permissions=True)
		cust_name = cust.name

	cp.linked_customer = cust_name
	# link the Party envelope for the new Customer master
	try:
		from omnexa_customer_core.party_api import _ensure_party_for_master
		res = _ensure_party_for_master("Customer", cust_name, check=False)
		cp.party = res.get("party") or cp.party
	except Exception:
		frappe.log_error(frappe.get_traceback(), "CRM convert: party envelope failed")
	cp.save(ignore_permissions=True)
	return cust_name


@frappe.whitelist(methods=["POST"])
def convert_lead(lead_name: str, create_opportunity: int | str = 0) -> dict:
	"""Convert a CRM Lead into a Customer Profile (+ERPNext Customer) and
	optionally a CRM Opportunity. Idempotent — safe to call twice."""
	_check_perm("CRM Lead")
	if not frappe.db.exists("CRM Lead", lead_name):
		frappe.throw(_("Lead {0} not found.").format(lead_name), title=_("Conversion"))

	lead = frappe.get_doc("CRM Lead", lead_name)
	if lead.lead_status == "Converted":
		return {
			"lead": lead.name,
			"customer_profile": lead.converted_profile,
			"opportunity": lead.converted_opportunity,
			"already_converted": True,
		}

	profile_name = _find_or_create_customer_profile(lead)
	customer_name = _ensure_linked_customer(profile_name)

	opp_name = None
	if cint(create_opportunity):
		_check_perm("CRM Opportunity", "create")
		opp = frappe.get_doc({
			"doctype": "CRM Opportunity",
			"opportunity_title": lead.lead_name or lead.organization or lead.name,
			"customer_profile": profile_name,
			"stage": "Prospect",
			"probability_percent": 10,
			"deal_value": flt(lead.expected_deal_value),
			"expected_closing_date": add_months_safe(getdate(nowdate()), 3),
			"opportunity_owner": lead.assigned_to or frappe.session.user,
			**_resolve_scope(lead),
		})
		opp.insert(ignore_permissions=True)
		opp_name = opp.name

	lead.lead_status = "Converted"
	lead.converted_profile = profile_name
	lead.converted_opportunity = opp_name
	lead.save(ignore_permissions=True)
	frappe.db.commit()
	return {
		"lead": lead.name,
		"customer_profile": profile_name,
		"customer": customer_name,
		"opportunity": opp_name,
		"already_converted": False,
	}


def add_months_safe(d, months: int):
	from frappe.utils import add_months
	return add_months(d, months)


def _resolve_quotation_customer(opp) -> str:
	"""Resolve the ERPNext Customer for an opportunity's quotation."""
	cp_name = opp.customer_profile
	if cp_name and frappe.db.exists("Customer Profile", cp_name):
		cp = frappe.db.get_value("Customer Profile", cp_name, ["linked_customer", "party"], as_dict=True)
		if cp and cp.linked_customer and frappe.db.exists("Customer", cp.linked_customer):
			return cp.linked_customer
		if cp and cp.party:
			cust = frappe.db.get_value("Party", cp.party, "customer")
			if cust and frappe.db.exists("Customer", cust):
				return cust
	# fallback: match by profile name to a Customer
	if cp_name:
		cname = frappe.db.get_value("Customer Profile", cp_name, "customer_name")
		cust = frappe.db.get_value("Customer", {"customer_name": cname, "company": opp.company}, "name")
		if cust:
			return cust
	frappe.throw(
		_("Opportunity {0} has no resolvable ERPNext Customer. Complete the Customer Profile (link a Customer) first.").format(opp.name),
		title=_("Quotation"),
	)


@frappe.whitelist(methods=["POST"])
def create_quotation_from_opportunity(opportunity_name: str) -> dict:
	"""Create a draft Sales Quotation (omnexa_accounting) from a CRM Opportunity.

	Idempotent: returns the existing quotation if one was already created.
	"""
	_check_perm("CRM Opportunity")
	_check_perm("Sales Quotation", "create")
	if not frappe.db.exists("CRM Opportunity", opportunity_name):
		frappe.throw(_("Opportunity {0} not found.").format(opportunity_name), title=_("Quotation"))

	opp = frappe.get_doc("CRM Opportunity", opportunity_name)
	if opp.quotation and frappe.db.exists("Sales Quotation", opp.quotation):
		return {"quotation": opp.quotation, "already_exists": True}

	customer = _resolve_quotation_customer(opp)
	currency = frappe.db.get_value("Company", opp.company, "default_currency") or "EGP"

	q = frappe.get_doc({
		"doctype": "Sales Quotation",
		"company": opp.company,
		"branch": opp.branch,
		"activity": opp.activity,
		"transaction_date": nowdate(),
		"customer": customer,
		"order_status": "Open",
		"currency": currency,
		"conversion_rate": 1,
		# placeholder line — user replaces with real Items before submitting
		"items": [{
			"qty": 1,
			"rate": flt(opp.deal_value) or 0,
			"item_code": (opp.opportunity_title or opp.name or "CRM")[:140],
		}],
	})
	# custom link back to the opportunity (Custom Field: crm_opportunity)
	if frappe.get_meta("Sales Quotation").has_field("crm_opportunity"):
		q.crm_opportunity = opp.name
	q.insert(ignore_permissions=True)

	opp.quotation = q.name
	if not opp.expected_closing_date:
		opp.expected_closing_date = add_months_safe(getdate(nowdate()), 1)
	opp.save(ignore_permissions=True)
	frappe.db.commit()
	return {"quotation": q.name, "customer": customer, "already_exists": False}
