// Copyright (c) 2026, Omnexa and contributors
// License: MIT. See license.txt

frappe.ui.form.on("CRM Opportunity", {
	refresh(frm) {
		if (frm.doc.quotation) return;
		if (frm.doc.status === "Won" || frm.doc.status === "Lost") return;
		if (!frm.is_new()) {
			frm.add_custom_button(__("Create Quotation"), () => {
				frappe.call({
					method: "omnexa_customer_core.crm_workflow.create_quotation_from_opportunity",
					args: { opportunity_name: frm.doc.name },
					freeze: true,
					freeze_message: __("Creating quotation…"),
				}).then((r) => {
					if (!r.message) return;
					const q = r.message.quotation;
					frappe.show_alert({
						message: __("Quotation created") + ": " + q,
						indicator: "green",
					});
					frm.reload_doc();
					frappe.set_route("Form", "Sales Quotation", q);
				});
			}, __("Actions"));
		}
		if (frm.doc.sales_order) return;
		if (!frm.is_new() && frm.doc.quotation) {
			frm.add_custom_button(__("View Quotation"), () => {
				frappe.set_route("Form", "Sales Quotation", frm.doc.quotation);
			}, __("Actions"));
		}
	},
});
