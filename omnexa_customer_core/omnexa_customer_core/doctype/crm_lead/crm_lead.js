// Copyright (c) 2026, Omnexa and contributors
// License: MIT. See license.txt

frappe.ui.form.on("CRM Lead", {
	refresh(frm) {
		if (frm.doc.lead_status === "Converted") return;
		if (!frm.is_new()) {
			frm.add_custom_button(__("Convert to Customer"), () => {
				const d = new frappe.ui.Dialog({
					title: __("Convert Lead"),
					fields: [
						{
							fieldname: "create_opportunity",
							fieldtype: "Check",
							label: __("Also create an Opportunity"),
							default: 1,
						},
					],
					primary_action_label: __("Convert"),
					primary_action(values) {
						d.hide();
						frappe.call({
							method: "omnexa_customer_core.crm_workflow.convert_lead",
							args: {
								lead_name: frm.doc.name,
								create_opportunity: values.create_opportunity ? 1 : 0,
							},
							freeze: true,
							freeze_message: __("Converting lead…"),
						}).then((r) => {
							if (!r.message) return;
							const m = r.message;
							let msg = __("Converted to Customer Profile") + ": " + m.customer_profile;
							if (m.opportunity) msg += " · " + __("Opportunity") + ": " + m.opportunity;
							frappe.show_alert({ message: msg, indicator: "green" });
							frm.reload_doc();
						});
					},
				});
				d.show();
			}, __("Actions"));
		}
	},
});
