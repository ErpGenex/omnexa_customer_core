# Copyright (c) 2026, Omnexa and contributors
# License: MIT
"""Seed the extensible Party Category list (spec §3-b)."""

import frappe

CATEGORIES = [
    ("customer", "Customer", "عميل"),
    ("supplier", "Supplier", "مورد"),
    ("lead", "Lead", "عميل محتمل"),
    ("prospect", "Prospect", "مرتقب"),
    ("distributor", "Distributor", "موزع"),
    ("dealer", "Dealer", "وكيل"),
    ("retailer", "Retailer", "تاجر تجزئة"),
    ("wholesaler", "Wholesaler", "تاجر جملة"),
    ("contractor", "Contractor", "مقاول"),
    ("subcontractor", "Subcontractor", "مقاول باطن"),
    ("consultant", "Consultant", "استشاري"),
    ("owner", "Owner", "مالك"),
    ("investor", "Investor", "مستثمر"),
    ("partner", "Partner", "شريك"),
    ("employee", "Employee", "موظف"),
    ("agent", "Agent", "وكيل"),
    ("service_provider", "Service Provider", "مقدم خدمة"),
    ("farmer", "Farmer", "مزارع"),
    ("student", "Student", "طالب"),
    ("patient", "Patient", "مريض"),
    ("guardian", "Guardian", "ولي أمر"),
    ("other", "Other", "أخرى"),
]


def execute():
	for i, (code, en, ar) in enumerate(CATEGORIES):
		if frappe.db.exists("Party Category", code):
			continue
		doc = frappe.get_doc({
			"doctype": "Party Category",
			"category_code": code,
			"category_name_en": en,
			"category_name_ar": ar,
			"is_active": 1,
			"sort_order": i,
		})
		doc.insert(ignore_permissions=True)
