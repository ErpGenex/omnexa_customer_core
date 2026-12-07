import frappe

from omnexa_customer_core.party_api import _ensure_party_for_master
from omnexa_customer_core.omnexa_customer_core.doctype.party.party import MASTER_LINKS


def execute():
	"""Create Party envelopes for counterparty masters that predate the registry.

	Idempotent: ``_ensure_party_for_master`` returns the existing Party when
	one is already linked, so re-runs are safe.
	"""
	created = linked = skipped = 0
	for field, (doctype, _label) in MASTER_LINKS.items():
		if not frappe.db.exists("DocType", doctype):
			continue
		meta = frappe.get_meta(doctype)
		if not meta.has_field("party"):
			continue
		names = frappe.get_all(doctype, pluck="name")
		for name in names:
			try:
				res = _ensure_party_for_master(doctype, name, check=False)
				if res.get("created"):
					created += 1
				else:
					linked += 1
			except Exception:
				skipped += 1
				frappe.log_error(frappe.get_traceback(), f"party backfill: {doctype} {name}")
	frappe.db.commit()
	frappe.logger().info(
		f"party backfill: {created} created, {linked} already linked, {skipped} skipped"
	)
