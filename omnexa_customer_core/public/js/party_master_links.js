// Party form: show only the operational-master links that match the
// party's activity area. Vertical masters (Patient / Student / Nursery
// Student) are hidden when the party activity belongs to another app.
(function () {
	"use strict";

	// master link field -> required Activity.app_slug
	const VERTICAL_LINKS = {
		healthcare_patient: "omnexa_healthcare",
		education_student: "omnexa_education",
		nursery_student: "omnexa_nursery",
	};

	const slugCache = {};

	function scopeActivity() {
		try {
			return (frappe.omnexa_core && frappe.omnexa_core.view_scope &&
				frappe.omnexa_core.view_scope.get &&
				frappe.omnexa_core.view_scope.get().activity) || "";
		} catch (e) {
			return "";
		}
	}

	function activitySlug(activity) {
		if (!activity) return Promise.resolve("");
		if (slugCache[activity] !== undefined) return Promise.resolve(slugCache[activity]);
		return frappe.db.get_value("Activity", activity, "app_slug").then((r) => {
			slugCache[activity] = (r && r.app_slug) || "";
			return slugCache[activity];
		}).catch(() => "");
	}

	function setLinkVisibility(frm, fieldname, visible) {
		try {
			frm.set_df_property(fieldname, "hidden", visible ? 0 : 1);
			const ctrl = frm.fields_dict && frm.fields_dict[fieldname];
			if (ctrl && ctrl.layout) {
				// re-render so hidden flags take effect immediately
				frm.refresh_field(fieldname);
			}
		} catch (e) { /* ignore */ }
	}

	window.erpPartyApplyMasterVisibility = function (frm) {
		if (!frm || frm.doctype !== "Party") return;
		const activity = (frm.doc.activity || "").trim() || scopeActivity();
		if (!activity) {
			// No activity scope — vertical masters (Patient / Student / Nursery
			// Student) must never leak onto generic parties used in sales.
			Object.keys(VERTICAL_LINKS).forEach((fn) => setLinkVisibility(frm, fn, false));
			return;
		}
		activitySlug(activity).then((slug) => {
			Object.keys(VERTICAL_LINKS).forEach((fn) => {
				setLinkVisibility(frm, fn, slug === VERTICAL_LINKS[fn]);
			});
		});
	};

	frappe.ui.form.on("Party", {
		refresh(frm) { window.erpPartyApplyMasterVisibility(frm); },
		activity(frm) { window.erpPartyApplyMasterVisibility(frm); },
	});
})();
