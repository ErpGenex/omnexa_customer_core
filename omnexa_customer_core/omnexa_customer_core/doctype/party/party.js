// Copyright (c) 2026, Omnexa and contributors
// License: MIT
// Activity-scoped Party Category options: "Patient" only inside Healthcare,
// "Student" only inside Education/Nursery — everywhere else Customer applies.
frappe.ui.form.on("Party", {
	refresh(frm) {
		frappe.call({
			method: "omnexa_customer_core.party_api.party_category_scope",
			callback: (r) => {
				const exclude = (r.message && r.message.exclude) || [];
				if (!exclude.length) return;
				frm.set_query("category", "classifications", () => ({
					filters: { name: ["not in", exclude] },
				}));
			},
		});
	},
});
