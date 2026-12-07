/* global frappe */
frappe.pages["party-dashboard"].on_page_load = function (wrapper) {
	const page = frappe.ui.make_app_page({
		parent: wrapper,
		title: __("Party Dashboard"),
		single_column: true,
	});
	const $body = $(page.body);
	$body.html(`<div class="text-muted p-4">${__("Loading…")}</div>`);

	frappe.call({
		method: "omnexa_customer_core.party_api.get_party_dashboard",
		callback(r) {
			const d = r.message || {};
			const totals = d.totals || {};
			const kpi = (label, value) => `
				<div class="col-md-3 col-sm-6 mb-3">
					<div class="card"><div class="card-body text-center">
						<div class="h3 mb-0">${frappe.utils.escape_html(String(value ?? 0))}</div>
						<div class="text-muted small">${frappe.utils.escape_html(label)}</div>
					</div></div>
				</div>`;

			const barRows = (obj, empty) => {
				const entries = Object.entries(obj || {});
				if (!entries.length) return `<p class="text-muted">${empty}</p>`;
				const max = Math.max(...entries.map((e) => e[1]), 1);
				return entries.map(([k, v]) => `
					<div class="mb-2">
						<div class="d-flex justify-content-between small">
							<span>${frappe.utils.escape_html(k)}</span><b>${v}</b>
						</div>
						<div class="progress" style="height:8px">
							<div class="progress-bar bg-primary" style="width:${(v / max) * 100}%"></div>
						</div>
					</div>`).join("");
			};

			const linked = Object.entries(d.linked_masters || {})
				.map(([dt, c]) => `<tr><td>${frappe.utils.escape_html(dt)}</td><td class="text-right"><b>${c}</b></td></tr>`).join("");
			const profiles = Object.entries(d.industry_profiles || {})
				.filter(([, c]) => c > 0)
				.map(([dt, c]) => `<tr><td>${frappe.utils.escape_html(dt)}</td><td class="text-right"><b>${c}</b></td></tr>`).join("");

			$body.html(`
				<div class="p-4">
					<div class="row">
						${kpi(__("Total Parties"), totals.parties)}
						${kpi(__("Individuals"), (d.by_type || {}).Individual)}
						${kpi(__("Organizations"), (d.by_type || {}).Organization)}
						${kpi(__("Active"), (d.by_status || {}).Active)}
					</div>
					<div class="row">
						<div class="col-md-6">
							<div class="card"><div class="card-header"><b>${__("Parties by Activity")}</b></div>
							<div class="card-body">${barRows(d.by_activity, __("No activity-tagged parties yet"))}</div></div>
						</div>
						<div class="col-md-6">
							<div class="card"><div class="card-header"><b>${__("Linked Operational Masters")}</b></div>
							<div class="card-body"><table class="table table-sm">${linked || `<tr><td class="text-muted">${__("None")}</td></tr>`}</table></div></div>
							<div class="card"><div class="card-header"><b>${__("Industry Profiles")}</b></div>
							<div class="card-body"><table class="table table-sm">${profiles || `<tr><td class="text-muted">${__("None yet")}</td></tr>`}</table></div></div>
						</div>
					</div>
					<div class="mt-2">
						<a class="btn btn-primary btn-sm" href="/app/party-360">${__("Open Party 360")}</a>
						<a class="btn btn-default btn-sm" href="/app/party">${__("Party Registry")}</a>
					</div>
				</div>`);
		},
	});
};
