# Copyright (c) 2026, Omnexa and contributors
# License: MIT
"""Universal Party API — unified search, dedup detection, master linking.

The ``Party`` doctype is the enterprise envelope for every counterparty:
commercial (Customer/Supplier), workforce (Employee), clinical (Patient),
academic (Student) and legal/partner records link into it without merging
their operational truth.
"""

from __future__ import annotations

import frappe
from frappe import _
from frappe.utils import cint

from omnexa_customer_core.omnexa_customer_core.doctype.party.party import (
	INDUSTRY_PROFILE_DOCTYPES,
	MASTER_LINKS,
)

PARTY_DOCTYPE = "Party"

#: Fields searched across Party + linked operational masters.
_SEARCH_FIELDS = ("party_name_en", "party_name_ar", "display_name", "primary_mobile",
                  "secondary_mobile", "whatsapp", "email", "customer", "supplier",
                  "employee", "healthcare_patient", "education_student", "legal_client")


def _check_read():
	if not frappe.has_permission(PARTY_DOCTYPE, "read"):
		frappe.throw(_("Not permitted"), frappe.PermissionError)


def _check_write():
	if not (frappe.has_permission(PARTY_DOCTYPE, "write") or frappe.has_permission(PARTY_DOCTYPE, "create")):
		frappe.throw(_("Not permitted"), frappe.PermissionError)


def _norm(v) -> str:
	return (v or "").strip().lower()


# ---------------------------------------------------------------------------
# Unified search
# ---------------------------------------------------------------------------

@frappe.whitelist()
def search_parties(query: str | None = None, party_type: str | None = None,
                   classification: str | None = None, limit: int | str = 20) -> list[dict]:
	"""Search the Party registry by name/phone/email/master links.

	``classification`` filters on the Party Classification child table.
	"""
	_check_read()
	limit = cint(limit) or 20
	filters = {}
	if party_type in ("Individual", "Organization"):
		filters["party_type"] = party_type
	or_filters = {}
	q = _norm(query)
	if q:
		like = f"%{q}%"
		for f in ("party_name_en", "party_name_ar", "display_name", "primary_mobile",
				  "secondary_mobile", "whatsapp", "email"):
			or_filters[f] = ["like", like]
		# master links resolve by name match too
		for f in ("customer", "supplier", "employee", "healthcare_patient",
				  "education_student", "legal_client"):
			or_filters[f] = ["like", like]
	rows = frappe.get_all(
		PARTY_DOCTYPE,
		filters=filters,
		or_filters=or_filters or None,
		fields=["name", "party_name_en", "party_name_ar", "display_name", "party_type",
				"status", "primary_mobile", "email", "customer", "supplier",
				"healthcare_patient", "education_student", "company", "branch", "activity"],
		order_by="modified desc",
		limit_page_length=limit,
	)
	if classification:
		rows = [r for r in rows if _party_has_classification(r.name, classification)]
	# decorate with classification labels
	for r in rows:
		r["classifications"] = _party_classifications(r.name)
	return rows


def _party_has_classification(party: str, category: str) -> bool:
	return bool(frappe.db.exists(
		"Party Classification", {"parent": party, "parenttype": PARTY_DOCTYPE, "category": category}))


def _party_classifications(party: str) -> list[str]:
	return frappe.get_all(
		"Party Classification",
		filters={"parent": party, "parenttype": PARTY_DOCTYPE},
		pluck="category",
	)


# ---------------------------------------------------------------------------
# Duplicate detection
# ---------------------------------------------------------------------------

@frappe.whitelist()
def find_duplicates(name: str | None = None, mobile: str | None = None,
                    email: str | None = None, exclude: str | None = None) -> dict:
	"""Return candidate duplicate parties across the registry + linked masters."""
	_check_read()
	candidates = {}

	def _add(source, row):
		key = f"{source}:{row.get('name')}"
		if key not in candidates:
			candidates[key] = {"source": source, **{k: row.get(k) for k in (
				"name", "party_name_en", "party_name_ar", "display_name",
				"primary_mobile", "email", "customer", "supplier") if k in row or True}}

	if name:
		like = f"%{_norm(name).strip('%')}%"
		# Party name match
		for r in frappe.get_all(PARTY_DOCTYPE,
								or_filters={"party_name_en": ["like", like],
											"party_name_ar": ["like", like],
											"display_name": ["like", like]},
								fields=["name", "party_name_en", "party_name_ar", "display_name",
										"primary_mobile", "email", "customer", "supplier"],
								limit_page_length=10):
			_add("Party", r)
		# operational masters by name
		for dt, label in (("Customer", "Customer"), ("Supplier", "Supplier"),
						  ("Healthcare Patient", "Customer"), ("Education Student", "Student")):
			try:
				meta = frappe.get_meta(dt)
				name_field = "patient_name" if dt == "Healthcare Patient" else \
					"student_name" if dt == "Education Student" else "customer_name" if dt == "Customer" else "supplier_name"
				if not meta.has_field(name_field):
					name_field = "name"
				for r in frappe.get_all(dt, filters={name_field: ["like", like]},
										fields=["name", name_field, "mobile_no", "email_id"],
										limit_page_length=5):
					_add(label, {"name": r.name, "party_name_en": r.get(name_field),
								 "display_name": r.get(name_field),
								 "primary_mobile": r.get("mobile_no"), "email": r.get("email_id")})
			except Exception:
				continue
	if mobile:
		digits = "".join(ch for ch in mobile if ch.isdigit())
		if len(digits) >= 6:
			like = f"%{digits[-9:]}%"
			for r in frappe.get_all(PARTY_DOCTYPE,
									or_filters={"primary_mobile": ["like", like],
												"secondary_mobile": ["like", like],
												"whatsapp": ["like", like]},
									fields=["name", "party_name_en", "party_name_ar", "display_name",
											"primary_mobile", "email"],
									limit_page_length=10):
				_add("Party", r)
	if email and "@" in email:
		for r in frappe.get_all(PARTY_DOCTYPE, filters={"email": email.strip().lower()},
								fields=["name", "party_name_en", "party_name_ar", "display_name",
										"primary_mobile", "email"], limit_page_length=10):
			_add("Party", r)
	if exclude:
		candidates = {k: v for k, v in candidates.items() if v.get("name") != exclude}
	return {"count": len(candidates), "candidates": list(candidates.values())}


# ---------------------------------------------------------------------------
# Master linking
# ---------------------------------------------------------------------------

@frappe.whitelist(methods=["POST"])
def link_master(party: str, master_doctype: str, master_name: str) -> dict:
	"""Attach an operational master (Customer/Supplier/Patient/…) to a Party.

	Validates the master exists, sets the Party link field, and writes the
	reverse ``party`` field on the master when it has one.
	"""
	_check_write()
	if not frappe.db.exists(PARTY_DOCTYPE, party):
		frappe.throw(_("Party {0} not found.").format(party))
	field = None
	for f, (dt, _label) in MASTER_LINKS.items():
		if dt == master_doctype:
			field = f
			break
	if not field:
		frappe.throw(_("Unsupported master DocType {0}.").format(master_doctype))
	if not frappe.db.exists(master_doctype, master_name):
		frappe.throw(_("{0} {1} not found.").format(master_doctype, master_name))

	doc = frappe.get_doc(PARTY_DOCTYPE, party)
	setattr(doc, field, master_name)
	doc.save(ignore_permissions=True)

	meta = frappe.get_meta(master_doctype)
	if meta.has_field("party"):
		frappe.db.set_value(master_doctype, master_name, "party", party, update_modified=False)
	return {"party": party, "linked": {field: master_name}}


@frappe.whitelist(methods=["POST"])
def unlink_master(party: str, master_doctype: str) -> dict:
	"""Detach an operational master from a Party (keeps the master itself)."""
	_check_write()
	field = next((f for f, (dt, _l) in MASTER_LINKS.items() if dt == master_doctype), None)
	if not field:
		frappe.throw(_("Unsupported master DocType {0}.").format(master_doctype))
	doc = frappe.get_doc(PARTY_DOCTYPE, party)
	master_name = doc.get(field)
	if master_name:
		meta = frappe.get_meta(master_doctype)
		if meta.has_field("party") and frappe.db.get_value(master_doctype, master_name, "party") == party:
			frappe.db.set_value(master_doctype, master_name, "party", None, update_modified=False)
	setattr(doc, field, None)
	doc.save(ignore_permissions=True)
	return {"party": party, "unlinked": master_doctype}


# ---------------------------------------------------------------------------
# Party 360
# ---------------------------------------------------------------------------

@frappe.whitelist()
def get_party_360(party: str) -> dict:
	"""Full party view: registry data + linked masters + relationship map."""
	_check_read()
	if not frappe.db.exists(PARTY_DOCTYPE, party):
		frappe.throw(_("Party {0} not found.").format(party))
	doc = frappe.get_doc(PARTY_DOCTYPE, party)
	linked = {}
	for field, (dt, label) in MASTER_LINKS.items():
		val = doc.get(field)
		if val:
			linked[field] = {"doctype": dt, "name": val, "label": label}
	# inbound links: masters pointing at this party
	inbound = {}
	for dt in set(dt for dt, _ in MASTER_LINKS.values()):
		try:
			if frappe.get_meta(dt).has_field("party"):
				rows = frappe.get_all(dt, filters={"party": party}, fields=["name"], limit_page_length=20)
				if rows:
					inbound[dt] = [r.name for r in rows]
		except Exception:
			continue
	# industry profiles attached to this party
	profiles = []
	for dt in INDUSTRY_PROFILE_DOCTYPES:
		try:
			if frappe.db.exists("DocType", dt):
				for r in frappe.get_all(dt, filters={"party": party},
										 fields=["name"], limit_page_length=10):
					profiles.append({"doctype": dt, "name": r.name})
		except Exception:
			continue
	return {
		"party": doc.as_dict(),
		"linked_masters": linked,
		"inbound_links": inbound,
		"inbound_profiles": profiles,
		"classifications": _party_classifications(party),
	}


# ---------------------------------------------------------------------------
# Backfill helper — create/link Party envelopes for existing masters
# ---------------------------------------------------------------------------

def auto_party_envelope(doc, method=None) -> None:
	"""doc_events ``after_insert`` hook — give every new counterparty a Party ID.

	Silent on failure: the operational document must never be blocked by
	registry bookkeeping.
	"""
	try:
		_ensure_party_for_master(doc.doctype, doc.name, check=False)
	except Exception:
		frappe.log_error(frappe.get_traceback(), "party envelope auto-create failed")


def _ensure_party_for_master(master_doctype: str, master_name: str, check: bool = True) -> dict:
	if check:
		_check_write()
	field = next((f for f, (dt, _l) in MASTER_LINKS.items() if dt == master_doctype), None)
	if not field:
		frappe.throw(_("Unsupported master DocType {0}.").format(master_doctype))
	if not frappe.db.exists(master_doctype, master_name):
		frappe.throw(_("{0} {1} not found.").format(master_doctype, master_name))

	meta = frappe.get_meta(master_doctype)
	existing_party = frappe.db.get_value(master_doctype, master_name, "party") \
		if meta.has_field("party") else None
	if existing_party and frappe.db.exists(PARTY_DOCTYPE, existing_party):
		return {"party": existing_party, "created": False}

	# Try to find a Party already linked via the forward link field.
	cand = frappe.db.get_value(PARTY_DOCTYPE, {field: master_name}, "name")
	if cand:
		if meta.has_field("party"):
			frappe.db.set_value(master_doctype, master_name, "party", cand, update_modified=False)
		return {"party": cand, "created": False}

	# Build a stub Party from the master's own identity fields.
	wanted = ("customer_name", "supplier_name", "employee_name", "patient_name",
			  "student_name", "name", "email_id", "mobile_no", "company", "branch", "activity")
	avail = [f for f in wanted if meta.has_field(f)]
	master = frappe.db.get_value(master_doctype, master_name, avail, as_dict=True) or {}
	name_fields = [f for f in avail if f != "name" and not f.endswith(("_id", "_no"))
				   and f not in ("company", "branch", "activity")] or ["name"]
	display = next((master.get(f) for f in name_fields if master.get(f)), master_name)
	party = frappe.get_doc({
		"doctype": PARTY_DOCTYPE,
		"party_name_en": display if master_doctype != "Supplier" else (master.get("supplier_name") or display),
		"party_type": "Individual" if master_doctype in ("Employee", "Healthcare Patient", "Education Student", "Nursery Student") else "Organization",
		"status": "Active",
		"email": master.get("email_id") or "",
		"primary_mobile": master.get("mobile_no") or "",
		"company": master.get("company"),
		"branch": master.get("branch"),
		"activity": master.get("activity"),
	})
	setattr(party, field, master_name)
	party.insert(ignore_permissions=True)
	if meta.has_field("party"):
		frappe.db.set_value(master_doctype, master_name, "party", party.name, update_modified=False)
	return {"party": party.name, "created": True}


@frappe.whitelist(methods=["POST"])
def sync_master_to_party(master_doctype: str, master_name: str) -> dict:
	"""Ensure a Party envelope exists for an operational master and is linked."""
	return _ensure_party_for_master(master_doctype, master_name, check=True)


def sync_party_link(doc, method=None) -> None:
	"""doc_events ``validate`` — fill ``party`` on customer-facing doctypes.

	Resolution order: the doc's own ``party`` → ``customer_profile.party`` →
	``customer_profile.linked_customer`` → Customer.party → ``linked_customer``.
	"""
	if doc.get("party"):
		return
	party = None
	profile = doc.get("customer_profile")
	if profile and frappe.db.exists("Customer Profile", profile):
		party = frappe.db.get_value("Customer Profile", profile, "party")
		if not party:
			cust = frappe.db.get_value("Customer Profile", profile, "linked_customer")
			if cust:
				party = frappe.db.get_value("Customer", cust, "party")
	if not party:
		cust = doc.get("linked_customer")
		if cust:
			party = frappe.db.get_value("Customer", cust, "party")
	if party:
		doc.party = party


# ---------------------------------------------------------------------------
# Party dashboard aggregates
# ---------------------------------------------------------------------------

@frappe.whitelist()
def get_party_dashboard() -> dict:
	"""Aggregate KPIs for the unified Party registry dashboard."""
	_check_read()
	out = {"totals": {}, "by_type": {}, "by_status": {}, "by_activity": {},
		   "linked_masters": {}, "industry_profiles": {}}
	out["totals"]["parties"] = frappe.db.count(PARTY_DOCTYPE)
	for row in frappe.get_all(PARTY_DOCTYPE, fields=["party_type", "count(*) as c"],
							  group_by="party_type"):
		out["by_type"][row.party_type or "—"] = row.c
	for row in frappe.get_all(PARTY_DOCTYPE, fields=["status", "count(*) as c"],
							  group_by="status"):
		out["by_status"][row.status or "—"] = row.c
	try:
		for row in frappe.get_all(PARTY_DOCTYPE, fields=["activity", "count(*) as c"],
								  filters={"activity": ["is", "set"]},
								  group_by="activity", order_by="c desc",
								  limit_page_length=10):
			out["by_activity"][row.activity] = row.c
	except Exception:
		pass
	for field, (dt, _label) in MASTER_LINKS.items():
		try:
			out["linked_masters"][dt] = frappe.db.sql(
				f"SELECT COUNT(*) FROM `tabParty` WHERE `{field}` IS NOT NULL AND `{field}` != ''")[0][0]
		except Exception:
			out["linked_masters"][dt] = 0
	for dt in INDUSTRY_PROFILE_DOCTYPES:
		try:
			if frappe.db.exists("DocType", dt):
				out["industry_profiles"][dt] = frappe.db.count(dt)
		except Exception:
			continue
	return out


# Party Category codes that are activity-scoped: "patient" belongs to
# Healthcare only, "student" to Education/Nursery. Everywhere else the
# generic counterparty is a Customer.
_SCOPED_CATEGORY_EXCLUDE: dict[str, tuple[str, ...]] = {
	"Healthcare Patient": ("student",),
	"Education Student": ("patient",),
	"Nursery Student": ("patient",),
}
_DEFAULT_EXCLUDE = ("patient", "student")


@frappe.whitelist()
def party_category_scope() -> dict:
	"""Party Category codes to hide for the current org context.

	Non-healthcare screens must not offer "Patient" (Customer covers it);
	education screens offer "Student" instead.
	"""
	try:
		from omnexa_core.omnexa_core.party_scope import party_doctype_for_user
		doctype = party_doctype_for_user()
		exclude = list(_SCOPED_CATEGORY_EXCLUDE.get(doctype, _DEFAULT_EXCLUDE))
	except Exception:
		exclude = list(_DEFAULT_EXCLUDE)
	return {"exclude": exclude}
