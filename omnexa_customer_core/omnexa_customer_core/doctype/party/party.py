# Copyright (c) 2026, Omnexa and contributors
# License: MIT

import frappe
from frappe.model.document import Document

#: Operational master link field → (DocType, Arabic label for errors)
MASTER_LINKS = {
	"customer": ("Customer", "عميل"),
	"supplier": ("Supplier", "مورد"),
	"employee": ("Employee", "موظف"),
	"healthcare_patient": ("Healthcare Patient", "مريض"),
	"education_student": ("Education Student", "طالب"),
	"nursery_student": ("Nursery Student", "طالب روضة"),
	"company_partner": ("Company Partner", "شريك"),
	"legal_client": ("Legal Client", "عميل قانوني"),
}

INDUSTRY_PROFILE_DOCTYPES = [
	"Contractor Profile",
	"Subcontractor Profile",
	"Consultant Profile",
	"Project Owner Profile",
	"Farmer Profile",
	"Crop Grower Profile",
	"Livestock Owner Profile",
	"Wholesale Customer Profile",
	"Retail Customer Profile",
	"Distributor Profile",
	"Service Customer Profile",
	"Subscription Profile",
]


class Party(Document):
	def validate(self):
		self._validate_healthcare_patient_scope()
		self._validate_links()
		self._validate_classifications()
		self._sync_display_name()
		self._sync_master_party_links()

	def _validate_healthcare_patient_scope(self):
		"""Patient links are Healthcare-only — clear them under any other activity."""
		if not (self.get("healthcare_patient") or "").strip():
			return
		activity = (self.get("activity") or "").strip()
		if not activity:
			try:
				from omnexa_core.omnexa_core.session_context import get_view_context
				activity = (get_view_context().get("selected_activity")
							or get_view_context().get("activity") or "").strip()
			except Exception:
				activity = ""
		if not activity:
			return
		slug = frappe.db.get_value("Activity", activity, "app_slug") or ""
		if slug and slug != "omnexa_healthcare":
			self.healthcare_patient = None

	def _validate_links(self):
		for field, (doctype, label) in MASTER_LINKS.items():
			val = (self.get(field) or "").strip()
			if val and not frappe.db.exists(doctype, val):
				frappe.throw(f"{label} '{val}' غير موجود / not found")

	def _validate_classifications(self):
		seen_primary = False
		for row in self.classifications or []:
			if row.is_primary:
				if seen_primary:
					frappe.throw("Only one primary classification is allowed")
				seen_primary = True
			if row.valid_from and row.valid_to and row.valid_to < row.valid_from:
				frappe.throw(f"Invalid validity range on classification {row.category}")

	def _sync_display_name(self):
		name_ar = (self.party_name_ar or "").strip()
		name_en = (self.party_name_en or "").strip()
		self.display_name = name_ar or name_en or self.name

	def _sync_master_party_links(self):
		"""Keep the reverse ``party`` link on operational masters in sync."""
		for field, (doctype, _label) in MASTER_LINKS.items():
			master_name = (self.get(field) or "").strip()
			if not master_name or not frappe.db.exists(doctype, master_name):
				continue
			meta = frappe.get_meta(doctype)
			if not meta.has_field("party"):
				continue
			current = frappe.db.get_value(doctype, master_name, "party")
			if current != self.name:
				frappe.db.set_value(doctype, master_name, "party", self.name, update_modified=False)
