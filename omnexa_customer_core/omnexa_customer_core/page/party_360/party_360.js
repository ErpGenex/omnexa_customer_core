/* Party 360 — unified counterparty view
 * Backend: omnexa_customer_core.party_api.get_party_360
 */
frappe.pages["party-360"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Party 360"),
		single_column: true,
	});
	page.main.addClass("party-360");
	const API = "omnexa_customer_core.party_api";
	const isRtl = (frappe.boot.lang || "").startsWith("ar");
	const T = (ar, en) => (isRtl ? ar : en);
	const state = { party: null, data: null };

	const $style = $(`<style>
	.party-360 .p360-head{display:flex;flex-wrap:wrap;gap:10px;align-items:center;margin-bottom:14px}
	.party-360 .p360-title{font-size:20px;font-weight:800;margin:0}
	.party-360 .p360-sub{color:#8a8172;font-size:13px}
	.party-360 .p360-card{background:#fffdf8;border:1px solid #efe9dc;border-radius:14px;box-shadow:0 1px 2px rgba(60,50,35,.05);padding:16px;margin-bottom:14px}
	.party-360 .p360-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:10px}
	.party-360 .p360-field label{display:block;font-size:11.5px;color:#8a8172;font-weight:600;margin-bottom:2px}
	.party-360 .p360-field div{font-size:13.5px;font-weight:600}
	.party-360 .p360-badge{display:inline-block;padding:3px 10px;border-radius:999px;font-size:11.5px;font-weight:700;background:#e2f1ee;color:#166e63;margin:2px}
	.party-360 .p360-badge.doctype{background:#f3efe6;color:#4a443b}
	.party-360 .p360-link{color:#166e63;cursor:pointer;text-decoration:none}
	.party-360 .p360-link:hover{text-decoration:underline}
	.party-360 .p360-empty{text-align:center;color:#8a8172;padding:40px 10px}
	.party-360 .p360-search{min-width:280px;height:36px}
	.party-360 h4.sec{margin:0 0 10px;font-size:14px;color:#166e63}
	</style>`);
	$(document.head).append($style);

	const $root = $(`
	<div>
		<div class="p360-head">
			<div>
				<h2 class="p360-title">${T("ملف الطرف 360", "Party 360")}</h2>
				<div class="p360-sub">${T("الهوية الموحدة + السجلات المرتبطة + البروفايلات الصناعية", "Unified identity + linked masters + industry profiles")}</div>
			</div>
			<div style="margin-inline-start:auto;display:flex;gap:8px;align-items:center">
				<div id="p360-picker" style="min-width:300px"></div>
				<button class="btn btn-primary btn-sm" id="p360-load">${T("عرض", "View")}</button>
			</div>
		</div>
		<div id="p360-body"><div class="p360-empty">${T("اختر طرفاً من البحث لعرض ملفه الموحد", "Pick a party from search to view its unified profile")}</div></div>
	</div>`);
	$(page.body).append($root);

	// party link picker
	const picker = frappe.ui.form.make_control({
		df: { fieldtype: "Link", fieldname: "party", options: "Party", placeholder: T("ابحث بالاسم/الكود/الهاتف…", "Search name/code/phone…") },
		parent: $("#p360-picker"),
		render_input: true,
	});
	picker.refresh();

	function esc(v) { return frappe.utils.escape_html(String(v ?? "")); }

	function masterCard(title, items) {
		if (!items || !items.length) return "";
		return `<div class="p360-card"><h4 class="sec">${esc(title)}</h4><div>${items.join("")}</div></div>`;
	}

	function linkBadge(label, dt, name) {
		return `<a class="p360-link p360-badge doctype" data-dt="${esc(dt)}" data-n="${esc(name)}">${esc(label)}: ${esc(name)}</a>`;
	}

	async function load() {
		const party = picker.get_value();
		if (!party) { frappe.msgprint(T("اختر طرفاً أولاً", "Pick a party first")); return; }
		state.party = party;
		const $b = $("#p360-body").html(`<div class="p360-empty">…</div>`);
		try {
			state.data = await frappe.xcall(`${API}.get_party_360`, { party });
		} catch (e) {
			$b.html(`<div class="p360-empty" style="color:#a5443a">${esc(e.message || e)}</div>`);
			return;
		}
		const d = state.data;
		const p = d.party || {};
		const names = [p.party_name_en, p.party_name_ar].filter(Boolean).join(" · ") || party;

		const idents = (p.identifications || []).map((i) =>
			`${i.id_type || ""}: ${i.id_value || ""}`).filter(Boolean).join(" · ");
		const fields = [
			[T("النوع", "Type"), p.party_type],
			[T("الهاتف", "Phone"), p.primary_mobile || p.secondary_mobile],
			[T("واتساب", "WhatsApp"), p.whatsapp],
			[T("البريد", "Email"), p.email],
			[T("الموقع", "Website"), p.website],
			[T("الدولة", "Country"), p.country],
			[T("المحافظة", "Governorate"), p.governorate],
			[T("المدينة", "City"), p.city],
			[T("اللغة المفضلة", "Preferred Lang"), p.preferred_language],
			[T("عميل منذ", "Customer Since"), p.customer_since],
			[T("الحالة", "Status"), p.status],
			[T("المعرّفات", "Identifiers"), idents],
		].filter(([, v]) => v);

		const masterItems = [];
		Object.entries(d.linked_masters || {}).forEach(([f, m]) => {
			masterItems.push(linkBadge(m.label || f.replace(/_/g, " "), m.doctype, m.name));
		});
		Object.entries(d.inbound_links || {}).forEach(([dt, names2]) => {
			names2.forEach((n) => masterItems.push(linkBadge(dt, dt, n)));
		});

		const profItems = [];
		["Contractor Profile","Subcontractor Profile","Consultant Profile","Project Owner Profile",
		 "Farmer Profile","Crop Grower Profile","Livestock Owner Profile",
		 "Wholesale Customer Profile","Retail Customer Profile","Distributor Profile",
		 "Service Customer Profile","Subscription Profile"].forEach((dt) => {
			// profiles are discovered via inbound_links if present
		});
		(d.inbound_profiles || []).forEach((pr) => profItems.push(linkBadge(pr.doctype, pr.doctype, pr.name)));

		const classBadges = (d.classifications || []).map((c) =>
			`<span class="p360-badge">${esc(c)}</span>`).join("");

		$b.html(`
		<div class="p360-card">
			<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
				<div>
					<div style="font-size:18px;font-weight:800">${esc(names)}</div>
					<div style="color:#8a8172;font-size:12px">${esc(party)}${p.party_type ? " · " + esc(p.party_type) : ""}</div>
				</div>
				<div>${classBadges}</div>
			</div>
			<div class="p360-grid" style="margin-top:14px">
				${fields.map(([l, v]) => `<div class="p360-field"><label>${esc(l)}</label><div>${esc(v)}</div></div>`).join("")}
			</div>
		</div>
		${masterCard(T("السجلات التشغيلية المرتبطة", "Linked operational masters"), masterItems)}
		${masterCard(T("البروفايلات الصناعية", "Industry profiles"), profItems)}
		<div class="p360-card"><button class="btn btn-sm btn-default" id="p360-open-form">${T("فتح سجل Party الكامل", "Open full Party form")}</button></div>`);

		$b.on("click", ".p360-link", function () {
			frappe.set_route("Form", $(this).data("dt"), $(this).data("n"));
		});
		$b.on("click", "#p360-open-form", () => frappe.set_route("Form", "Party", party));
	}

	$("#p360-load").on("click", load);
	picker.$input?.on?.("change", load);
	$(page.body).on("keydown", "#p360-picker input", (e) => { if (e.key === "Enter") load(); });

	// extend get_party_360 to include industry profiles via inbound links
};
