frappe.pages["crm-workspace"].on_page_load = function (wrapper) {
	var LANG = (frappe.boot && frappe.boot.lang) === "en" ? "en" : "ar";
	function L(ar, en) { return LANG === "en" ? en : ar; }

	var page = frappe.ui.make_app_page({
		parent: wrapper,
		title: LANG === "en" ? "CRM Workspace" : "مساحة عمل إدارة العملاء",
		single_column: true,
	});

	var state = { section: "dashboard", period: "month", opsFilter: "", cc: null };

	var EN = {
		"مساحة عمل إدارة العملاء": "CRM Workspace",
		"الرئيسية": "Home",
		"مركز قيادة المبيعات": "Sales Command Center",
		"العملاء المحتملون": "Leads", "الفرص البيعية": "Opportunities",
		"تذاكرCases": "Cases", "تذاكر الحالات": "Case Tickets",
		"الحملات التسويقية": "Campaigns", "سجل التفاعلات": "Interaction Log",
		"متابعات العملاء": "Follow-ups", "تقييمات العملاء": "Feedback",
		"ملفات العملاء": "Customer Profiles", "الأطراف": "Parties",
		"التقارير": "Reports", "الإعداد": "Setup",
		"لوحة التحكم": "Dashboard",
		"هذا الشهر": "This Month", "هذا الربع": "This Quarter", "هذه السنة": "This Year",
		"كل الفترات": "All Periods", "الفترة": "Period",
		"التنبيهات والإجراءات المطلوبة": "Alerts & Required Actions",
		"قمع العملاء المحتملين": "Lead Funnel", "تحليل قاعدة العملاء": "Customer Base",
		"الفرص حسب المرحلة": "Pipeline by Stage", "أحدث الأنشطة": "Recent Activity",
		"الحالات المفتوحة": "Open Cases", "الحملات": "Campaigns",
		"أعلى العملاء إيراداً": "Top Customers by Revenue",
		"الإجراءات السريعة": "Quick Actions",
		"التقارير والتحليلات": "Reports & Analytics",
		"مصادر العملاء المحتملين": "Lead Sources",
		"صفقات مفتوحة": "Open Deals", "قيمة مرجحة": "Weighted Value",
		"نسبة الفوز": "Win Rate", "حالات مفتوحة": "Open Cases",
		"تجاوزات اتفاقية الخدمة": "SLA Breaches", "متابعات متأخرة": "Overdue Follow-ups",
		"حملات نشطة": "Active Campaigns", "إيرادات الفترة": "Period Revenue",
		"عملاء جدد": "New Leads", "عملاء نشطون": "Open Leads",
		"لا توجد بيانات": "No data", "لا توجد سجلات": "No records",
		"جارٍ التحميل…": "Loading…", "جارٍ تحميل مركز القيادة…": "Loading the command center…",
		"تعذر تحميل السجلات: ": "Could not load records: ",
		"خطأ في تعريف النوع: ": "DocType definition error: ", "خطأ: ": "Error: ",
		"+ جديد": "+ New", "عرض الكل": "View All", "الاسم": "Name", "آخر تعديل": "Last Modified",
		"التاريخ": "Date", "النوع": "Type", "المرجع": "Reference", "الحالة": "Status",
		"المستخدم": "User", "المبلغ": "Amount", "المرحلة": "Stage", "الأولوية": "Priority",
		"العميل": "Customer", "المصدر": "Source", "الحملة": "Campaign",
		"إيرادات": "Revenue", "تكلفة": "Cost", "الجمهور المستهدف": "Audience",
		"تاريخ البداية": "Start", "تاريخ النهاية": "End", "المالك": "Owner",
		"فتح التقرير": "Open Report", "فتح": "Open", "رجوع": "Back",
		"السابق: ": "Prev: ", "حالي": "Current",
		"عدد": "Count", "القيمة": "Value", "مرجحة": "Weighted",
		"إجمالي": "Total", "محوّل": "Converted", "نسبة التحويل": "Conversion Rate",
		"بحث في الأنشطة (رقم، عميل، مستخدم)…": "Search activity (number, customer, user)…",
		"لا توجد عمليات مطابقة": "No matching activity",
		"انتهت مهلة الطلب: ": "Request timed out: ", "فشل الطلب: ": "Request failed: ",
		"تعذر الحذف": "Delete failed",
		"يفتح التقرير الكامل في وحدة التقارير.": "Opens the full report in the reporting module.",
		"يفتح في صفحة مستقلة داخل النظام.": "Opens in a standalone page inside the system.",
		// quick actions
		"العملاء المحتملون": "Leads", "فرصة جديدة": "New Opportunity",
		"تذكرة جديدة": "New Case", "حملة جديدة": "New Campaign",
		"تسجيل تفاعل": "Log Interaction", "متابعة جديدة": "New Follow-up",
		"ملف عميل جديد": "New Customer Profile", "الأطراف": "Parties",
		"الفرص": "Opportunities", "التذاكر": "Cases", "الحملات": "Campaigns",
		"التفاعلات": "Interactions", "المتابعات": "Follow-ups", "التقييمات": "Feedback",
		"ملفات العملاء": "Profiles",
		// customer 360
		"ملف العميل 360": "Customer 360",
		"البحث في ملفات العملاء المعروضة لك حسب صلاحياتك": "Search customer profiles visible to you",
		"اسم العميل، الكود، أو العميل المرتبط…": "Customer name, code, or linked customer…",
		"جارٍ تحميل ملف العميل…": "Loading customer file…",
		"لا توجد بيانات نشاط مسجلة لهذا العميل بعد.": "No activity recorded for this customer yet.",
		"إجمالي المفوتر": "Total Invoiced", "المستحق": "Outstanding", "قيمة الطلبات": "Orders Value",
		"قيمة الفرص المفتوحة": "Open Opportunities Value", "رضا العميل": "Satisfaction",
		"متابعات / حالات مفتوحة": "Follow-ups / Open Cases",
		"المستندات التجارية": "Commercial Documents", "فواتير المبيعات": "Sales Invoices",
		"أوامر البيع": "Sales Orders", "عروض الأسعار": "Quotations",
		"الفرص": "Opportunities", "الفرص البيعية": "Opportunities",
		"العملاء المحتملون": "Leads", "سجل النشاط والمتابعات": "Activity & Follow-ups",
		"حالات الخدمة": "Service Cases", "تقييمات العميل": "Customer Feedback",
		"المرفقات": "Attachments", "فتح العميل": "Open Customer", "فتح الطرف": "Open Party",
		"هاتف": "Phone", "بريد": "Email", "حد الائتمان": "Credit Limit",
		"الرصيد المستحق": "Outstanding Balance", "اللغة": "Language", "مخاطر": "Risk",
		"الفاتورة": "Invoice", "الأمر": "Order", "العرض": "Quotation",
		"الفرصة": "Opportunity", "العميل المحتمل": "Lead", "القيمة المتوقعة": "Expected Value",
		"الإجمالي": "Total", "التاريخ": "Date", "الحالة": "Status", "المرحلة": "Stage",
		"القيمة": "Value", "الإغلاق المتوقع": "Expected Close", "المصدر": "Source",
		"العنوان": "Title", "الأولوية": "Priority", "التقييم": "Rating",
		"القناة": "Channel", "بحث": "Search",
		"إدارة دورة المبيعات": "Sales Cycle", "خدمة العملاء": "Customer Service",
		"التسويق": "Marketing", "تحليل العملاء": "Customer Analytics",
		// statuses
		"جديد": "New", "تم التواصل": "Contacted", "مؤهل": "Qualified",
		"رعاية": "Nurturing", "محوّل": "Converted", "مستبعد": "Disqualified",
		"خسارة": "Lost", "مرشح": "Prospect", "عرض سعر": "Proposal",
		"تفاوض": "Negotiation", "فوز": "Won",
		"مفتوح": "Open", "مُسند": "Assigned", "قيد التحقيق": "Investigating",
		"تم الحل": "Resolved", "مغلق": "Closed", "مُصعّد": "Escalated",
		"مسودة": "Draft", "نشطة": "Active", "مكتملة": "Completed", "ملغاة": "Cancelled",
		"قيد التنفيذ": "In Progress", "منخفض": "Low", "متوسط": "Medium",
		"عالي": "High", "حرج": "Critical", "استفسار": "Inquiry", "شكوى": "Complaint",
		"فني": "Technical", "فوترة": "Billing", "طلب خدمة": "Service Request",
		"بريد إلكتروني": "Email", "رسالة نصية": "SMS", "واتساب": "WhatsApp",
		"مكالمة": "Call", "دردشة ويب": "Web Chat", "يدوي": "Manual",
		"وارد": "Inbound", "صادر": "Outbound", "زيارة": "Visit", "اجتماع": "Meeting",
		"مهمة": "Task", "أخرى": "Other", "هاتف": "Phone", "شخصياً": "In Person",
		"بوابة": "Portal", "تواصل اجتماعي": "Social",
		"غير محدد": "Unspecified", "فرد": "Individual", "منظمة": "Organization",
		"شركات": "Corporate", "حكومي": "Government", "شريك / مورد": "Partner / Vendor",
		"حملة بريدية": "Email Campaign", "حملة رسائل": "SMS Campaign", "ترويج": "Promotion",
		"عميل": "Customer", "موظف": "Employee", "طالب": "Student",
	};
	function tx(s) { return LANG === "en" ? (EN[s] || s) : s; }

	var PERIOD_TXT = {
		month: { ar: "هذا الشهر", en: "This Month" },
		quarter: { ar: "هذا الربع", en: "This Quarter" },
		year: { ar: "هذه السنة", en: "This Year" },
		all: { ar: "كل الفترات", en: "All Periods" },
	};
	var MONTHS = {
		ar: ["ينا", "فبر", "مار", "أبر", "ماي", "يون", "يول", "أغس", "سبت", "أكت", "نوف", "ديس"],
		en: ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
	};

	var KPI_META = {
		new_leads: { ar: { label: "عملاء محتملون جدد", icon: "user-plus", tone: "ok", tooltip: "عملاء محتملون أُنشئوا خلال الفترة المحددة" }, en: { label: "New Leads", icon: "user-plus", tone: "ok", tooltip: "Leads created within the selected period" } },
		open_leads: { ar: { label: "عملاء محتملون نشطون", icon: "users", tone: "info", tooltip: "عملاء بحالة جديد/تم التواصل/مؤهل/رعاية" }, en: { label: "Open Leads", icon: "users", tone: "info", tooltip: "Leads in New/Contacted/Qualified/Nurturing" } },
		pipeline: { ar: { label: "قيمة الصفقات المفتوحة", icon: "line-chart", tone: "info", tooltip: "مجموع قيمة الصفقات لفرص مفتوحة (Prospect→Negotiation)" }, en: { label: "Open Pipeline", icon: "line-chart", tone: "info", tooltip: "Total deal value of open opportunities" } },
		weighted: { ar: { label: "القيمة المرجحة", icon: "balance-scale", tone: "info", tooltip: "مجموع القيمة المرجحة للفرص المفتوحة" }, en: { label: "Weighted Pipeline", icon: "balance-scale", tone: "info", tooltip: "Sum of weighted value on open opportunities" } },
		win_rate: { ar: { label: "نسبة الفوز", icon: "trophy", tone: "ok", tooltip: "فرص محققة ÷ (محققة + مفقودة) — كل الفترات" }, en: { label: "Win Rate", icon: "trophy", tone: "ok", tooltip: "Won ÷ (Won + Lost) opportunities — all time" } },
		open_cases: { ar: { label: "حالات مفتوحة", icon: "ticket", tone: "warn", tooltip: "تذاكر لم تُغلق بعد (مفتوح/مُسند/تحقيق/مُصعّد)" }, en: { label: "Open Cases", icon: "ticket", tone: "warn", tooltip: "Unclosed tickets (Open/Assigned/Investigating/Escalated)" } },
		sla_breaches: { ar: { label: "تجاوزات اتفاقية الخدمة", icon: "exclamation-triangle", tone: "bad", tooltip: "تذاكر تجاوزت موعد SLA ولم تُغلق" }, en: { label: "SLA Breaches", icon: "exclamation-triangle", tone: "bad", tooltip: "Tickets past their SLA due date and not closed" } },
		overdue_fu: { ar: { label: "متابعات متأخرة", icon: "calendar-times-o", tone: "bad", tooltip: "متابعات مفتوحة تجاوز تاريخ استحقاقها", invert: true }, en: { label: "Overdue Follow-ups", icon: "calendar-times-o", tone: "bad", tooltip: "Open follow-ups past their due date", invert: true } },
		campaigns: { ar: { label: "حملات نشطة", icon: "bullhorn", tone: "info", tooltip: "حملات تسويقية بحالة نشطة" }, en: { label: "Active Campaigns", icon: "bullhorn", tone: "info", tooltip: "Marketing campaigns currently active" } },
		revenue: { ar: { label: "إيرادات المبيعات", icon: "money", tone: "ok", tooltip: "إجمالي فواتير المبيعات المعتمدة خلال الفترة" }, en: { label: "Sales Revenue", icon: "money", tone: "ok", tooltip: "Total submitted sales invoices for the period" } },
	};

	var ALERT_TEXT = {
		overdue_followups: { ar: ["متابعات متأخرة", "متابعة عملاء تجاوزت تاريخ الاستحقاق — بادر بالاتصال"], en: ["Overdue follow-ups", "Customer follow-ups past due date — reach out now"] },
		stale_leads: { ar: ["عملاء محتملون بلا تواصل", "عملاء جدد/تم التواصل دون نشاط لأكثر من 30 يوماً"], en: ["Stale leads", "New/contacted leads with no activity for 30+ days"] },
		overdue_opportunities: { ar: ["فرص تجاوزت موعد الإغلاق المتوقع", "صفقات مفتوحة بعد تاريخ الإغلاق المتوقع — راجع أو حدّث"], en: ["Opportunities past expected close", "Open deals beyond expected closing date — review or update"] },
		sla_breaches: { ar: ["تجاوزات اتفاقية الخدمة", "تذاكر تجاوزت SLA — تتطلب تصعيداً فورياً"], en: ["SLA breaches", "Tickets past SLA — require immediate escalation"] },
		unassigned: { ar: ["عناصر غير مسندة لموظف", "عملاء محتملون/فرص/تذاكر مفتوحة بدون مسؤول"], en: ["Unassigned items", "Open leads/opportunities/cases with no owner"] },
		campaigns_ending: { ar: ["حملات تنتهي قريباً", "حملات نشطة تنتهي خلال 14 يوماً — خطط للخطوة التالية"], en: ["Campaigns ending soon", "Active campaigns ending within 14 days — plan the next step"] },
		new_feedback: { ar: ["تقييمات جديدة بانتظار المراجعة", "ملاحظات عملاء لم تُراجع بعد"], en: ["New feedback awaiting review", "Customer feedback not yet reviewed"] },
	};

	var ACT_LABELS = {
		open_followups: { ar: "فتح المتابعات", en: "Open Follow-ups" },
		open_leads: { ar: "فتح العملاء المحتملين", en: "Open Leads" },
		open_opportunities: { ar: "فتح الفرص", en: "Open Opportunities" },
		sla_report: { ar: "تقرير التزام SLA", en: "SLA Compliance Report" },
		open_campaigns: { ar: "فتح الحملات", en: "Open Campaigns" },
		open_feedback: { ar: "فتح التقييمات", en: "Open Feedback" },
	};

	function alertText(a) {
		var p = a.params || {};
		var base = ALERT_TEXT[a.key];
		if (!base) return { title: a.title || "", detail: a.detail || "" };
		var t = base[LANG] || base.ar;
		return { title: t[0], detail: p.count ? p.count + " — " + t[1] : t[1] };
	}

	var STATUS_TX = {
		// leads
		"New": "جديد", "Contacted": "تم التواصل", "Qualified": "مؤهل",
		"Nurturing": "رعاية", "Converted": "محوّل", "Disqualified": "مستبعد", "Lost": "خسارة",
		// opportunity stages
		"Prospect": "مرشح", "Proposal": "عرض سعر", "Negotiation": "تفاوض", "Won": "فوز",
		// case
		"Open": "مفتوح", "Assigned": "مُسند", "Investigating": "قيد التحقيق",
		"Resolved": "تم الحل", "Closed": "مغلق", "Escalated": "مُصعّد",
		"Low": "منخفض", "Medium": "متوسط", "High": "عالي", "Critical": "حرج",
		"Inquiry": "استفسار", "Complaint": "شكوى", "Technical": "فني",
		"Billing": "فوترة", "Service Request": "طلب خدمة",
		// campaign
		"Draft": "مسودة", "Active": "نشطة", "Completed": "مكتملة", "Cancelled": "ملغاة",
		// follow up
		"In Progress": "قيد التنفيذ",
		// feedback
		"Reviewed": "تمت المراجعة",
		// customer types
		"Individual": "فردي", "Corporate": "شركات", "Government": "حكومي",
		"Partner / Vendor": "شريك / مورد",
	};
	function statusText(s) {
		if (!s) return "—";
		if (LANG === "en") return s;
		return STATUS_TX[s] || s;
	}
	function statusTone(s) {
		var bad = ["Lost", "Disqualified", "Escalated", "Critical", "Cancelled", "Closed"];
		var warn = ["Open", "Assigned", "Investigating", "Resolved", "High", "Complaint", "In Progress"];
		var ok = ["Converted", "Won", "Resolved", "Completed", "Active", "Reviewed"];
		if (bad.indexOf(s) !== -1) return "bad";
		if (warn.indexOf(s) !== -1) return "warn";
		if (ok.indexOf(s) !== -1) return "ok";
		return "info";
	}
	var CHANNEL_TX = {
		"Email": "بريد إلكتروني", "SMS": "رسالة نصية", "WhatsApp": "واتساب",
		"Call": "مكالمة", "Web Chat": "دردشة ويب", "Manual": "يدوي",
		"Phone": "هاتف", "In Person": "شخصياً", "Portal": "بوابة",
		"Social": "تواصل اجتماعي", "Visit": "زيارة", "Meeting": "اجتماع",
		"Task": "مهمة", "Other": "أخرى", "Lead": "عميل محتمل",
		"Inquiry": "استفسار", "Complaint": "شكوى", "Technical": "فني", "Billing": "فوترة",
		"Service Request": "طلب خدمة",
	};
	function channelText(s) {
		if (!s) return "—";
		return LANG === "en" ? s : (CHANNEL_TX[s] || STATUS_TX[s] || s);
	}
	var KIND_TX = {
		interaction: { ar: "تفاعل", en: "Interaction", icon: "comments-o" },
		followup: { ar: "متابعة", en: "Follow-up", icon: "phone" },
		case: { ar: "حالة", en: "Case", icon: "ticket" },
		lead: { ar: "عميل محتمل", en: "Lead", icon: "user-plus" },
		opportunity: { ar: "فرصة", en: "Opportunity", icon: "handshake-o" },
	};

	var FIELD_LABEL_TX = {
		"Lead Name": "اسم العميل المحتمل", "Lead Source": "مصدر العميل", "Lead Status": "حالة العميل",
		"Assigned To": "المُسند", "Last Contact Date": "آخر تواصل", "Opportunity Title": "عنوان الفرصة",
		"Deal Value": "قيمة الصفقة", "Expected Closing Date": "الإغلاق المتوقع", "Opportunity Owner": "مالك الفرصة",
		"Title": "العنوان", "Priority": "الأولوية", "Case Category": "تصنيف الحالة", "SLA Due Date": "موعد SLA",
		"Campaign Name": "اسم الحملة", "Campaign Type": "نوع الحملة", "Start Date": "تاريخ البداية",
		"End Date": "تاريخ النهاية", "Target Audience Size": "الجمهور المستهدف",
		"Campaign Cost": "تكلفة الحملة", "Generated Revenue": "الإيرادات المحققة",
		"Interaction Date": "تاريخ التفاعل", "Channel": "القناة", "Subject": "الموضوع",
		"Direction": "الاتجاه", "Follow Up Type": "نوع المتابعة", "Due Date": "تاريخ الاستحقاق",
		"Rating": "التقييم", "Feedback Date": "تاريخ التقييم", "Customer Name": "اسم العميل",
		"Customer Type": "نوع العميل", "Outstanding Balance": "الرصيد المستحق", "Display Name": "الاسم",
		"Party Type": "نوع الطرف", "Customer Since": "عميل منذ",
	};

	// ---------- helpers ----------
	function callAPI(method, args) {
		return new Promise(function (resolve, reject) {
			var settled = false;
			var timer = setTimeout(function () {
				if (!settled) { settled = true; reject(new Error(tx("انتهت مهلة الطلب: ") + method)); }
			}, 25000);
			frappe.call({
				method: method, args: args || {},
				callback: function (r) {
					if (settled) return; settled = true; clearTimeout(timer);
					resolve(r.message);
				},
				error: function () {
					if (settled) return; settled = true; clearTimeout(timer);
					reject(new Error(tx("فشل الطلب: ") + method));
				},
			});
		});
	}
	function esc(s) {
		return String(s == null ? "" : s)
			.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;")
			.replace(/"/g, "&quot;");
	}
	function fmt(v) {
		if (v === null || v === undefined || v === "") return "—";
		var n = parseFloat(v);
		if (!isNaN(n) && String(v).match(/^-?\d+(\.\d+)?$/)) {
			return n.toLocaleString("en-US", { maximumFractionDigits: 2 });
		}
		return esc(v);
	}
	function fmtDate(v) {
		if (!v) return "—";
		var s = String(v);
		return s.length > 10 ? s.slice(0, 16).replace("T", " ") : s.slice(0, 10);
	}
	function canCreate(doctype) {
		try { return frappe.perm.has_perm(doctype, "create"); } catch (e) { return false; }
	}
	function openDoc(doctype, name) { frappe.set_route("Form", doctype, name); }
	function newDoc(doctype) { frappe.new_doc(doctype); }
	function listAll(doctype) { frappe.set_route("List", doctype, "List"); }

	page.main.css({ display: "flex", height: "calc(100vh - 90px)", overflow: "hidden" });

	var sidebar = $('<div class="aws-sidebar"></div>').css({
		width: "230px", "min-width": "230px", "background-color": "#fff",
		border: "1px solid #e2e8f0", "border-radius": "10px", padding: "10px 8px",
		overflow: "auto", "margin-inline-end": "14px",
	});
	var content = $('<div class="aws-content"></div>').css({ flex: "1", overflow: "auto", "min-width": "0" });
	page.body.append($("<div></div>").css({ display: "flex", height: "100%", padding: "14px" }).append(sidebar, content));

	var NAV = [
		{ header: "الرئيسية" },
		{ key: "dashboard", label: "لوحة التحكم", icon: "tachometer" },
		{ header: "دورة المبيعات" },
		{ key: "leads", label: "العملاء المحتملون", icon: "user-plus" },
		{ key: "opportunities", label: "الفرص البيعية", icon: "handshake-o" },
		{ key: "campaigns", label: "الحملات التسويقية", icon: "bullhorn" },
		{ header: "خدمة العملاء" },
		{ key: "cases", label: "تذاكر الحالات", icon: "ticket" },
		{ key: "interactions", label: "سجل التفاعلات", icon: "comments-o" },
		{ key: "followups", label: "متابعات العملاء", icon: "phone" },
		{ key: "feedback", label: "تقييمات العملاء", icon: "star-half-o" },
		{ header: "العملاء والتحليلات" },
		{ key: "customer360", label: "ملف العميل 360", icon: "address-card-o" },
		{ key: "profiles", label: "ملفات العملاء", icon: "id-card-o" },
		{ key: "parties", label: "الأطراف", icon: "address-book" },
		{ key: "reports", label: "التقارير", icon: "bar-chart" },
	];

	NAV.forEach(function (item) {
		if (item.header) {
			sidebar.append($('<div></div>').text(tx(item.header)).css({
				"font-size": "10px", "font-weight": "700", color: "#94a3b8",
				"letter-spacing": "0.05em", padding: "10px 10px 4px", "text-transform": "uppercase",
			}));
			return;
		}
		var el = $('<div class="aws-nav-item"></div>').text(tx(item.label)).css({
			padding: "8px 12px", "border-radius": "7px", cursor: "pointer",
			"font-size": "13px", color: "#334155", "margin-bottom": "2px",
			display: "flex", "align-items": "center", gap: "8px",
		});
		el.attr("data-key", item.key);
		el.prepend('<i class="fa fa-' + item.icon + '" style="width:16px;color:#64748b"></i>');
		el.on("click", function () { showSection(item.key); });
		el.on("mouseenter", function () { if (state.section !== item.key) el.css("background-color", "#f1f5f9"); });
		el.on("mouseleave", function () { if (state.section !== item.key) el.css("background-color", "transparent"); });
		sidebar.append(el);
	});

	function showSection(key) {
		state.section = key;
		sidebar.find(".aws-nav-item").each(function () {
			var k = $(this).attr("data-key");
			if (k === key) {
				$(this).css({ "background-color": "#eff6ff", color: "#1d4ed8", "font-weight": 600 });
				$(this).find(".fa").css("color", "#2563eb");
			} else {
				$(this).css({ "background-color": "transparent", color: "#334155", "font-weight": 400 });
				$(this).find(".fa").css("color", "#64748b");
			}
		});
		var DOCTYPES = {
			leads: { doctype: "CRM Lead", fields: ["lead_name", "lead_source", "lead_status", "assigned_to", "last_contact_date"] },
			opportunities: { doctype: "CRM Opportunity", fields: ["opportunity_title", "stage", "deal_value", "status", "expected_closing_date"] },
			cases: { doctype: "CRM Case Ticket", fields: ["title", "priority", "status", "assigned_to", "sla_due_date"] },
			campaigns: { doctype: "CRM Campaign", fields: ["campaign_name", "campaign_type", "status", "start_date", "end_date"] },
			interactions: { doctype: "CRM Interaction Log", fields: ["interaction_date", "channel", "subject", "direction"] },
			followups: { doctype: "Customer Follow Up", fields: ["subject", "follow_up_type", "due_date", "status"] },
			feedback: { doctype: "Customer Feedback", fields: ["rating", "channel", "feedback_date", "status"] },
			profiles: { doctype: "Customer Profile", fields: ["customer_name", "customer_type", "status", "outstanding_balance"] },
			parties: { doctype: "Party", fields: ["display_name", "party_type", "status", "customer_since"] },
		};
		if (key === "dashboard") { renderDashboard(); return; }
		if (key === "reports") { renderReportsPage(); return; }
		if (key === "customer360") { renderCustomer360(); return; }
		var cfg = DOCTYPES[key];
		if (cfg) renderDoctype(cfg, tx(NAV.filter(function (n) { return n.key === key; })[0].label));
	}

	function showError(e) {
		content.html('<div class="aws-cc"><div class="aws-cc-card" style="color:#991b1b">' +
			esc(tx("خطأ: ") + (e && e.message ? e.message : e)) + "</div></div>");
	}

	// ---------- design system ----------
	var CC_CSS = `
	.aws-cc{font-family:inherit;color:#1e293b}
	.aws-cc *{box-sizing:border-box}
	.aws-cc-head{display:flex;justify-content:space-between;align-items:flex-start;flex-wrap:wrap;gap:14px;margin-bottom:16px}
	.aws-cc-title{font-size:20px;font-weight:800;color:#0f172a;margin:0}
	.aws-cc-sub{font-size:12px;color:#64748b;margin-top:4px}
	.aws-cc-filters{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
	.aws-cc-card{background:#fff;border:1px solid #e6eaf0;border-radius:12px;box-shadow:0 1px 3px rgba(15,23,42,.05);padding:16px}
	.aws-cc-label{font-size:11px;font-weight:700;color:#64748b;letter-spacing:.02em;display:flex;align-items:center;gap:5px}
	.aws-cc-label .fa-info-circle{color:#94a3b8;cursor:help;font-size:11px}
	.aws-cc-kpis{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:12px;margin-bottom:16px}
	.aws-kpi{display:flex;gap:12px;align-items:flex-start;cursor:pointer;transition:transform .12s,box-shadow .12s}
	.aws-kpi:hover{transform:translateY(-2px);box-shadow:0 6px 16px rgba(15,23,42,.08)}
	.aws-kpi-ic{width:44px;height:44px;min-width:44px;border-radius:11px;display:flex;align-items:center;justify-content:center;font-size:17px;color:#fff;background:var(--kc,#1d4ed8)}
	.aws-kpi-val{font-size:19px;font-weight:800;color:#0f172a;line-height:1.25;font-variant-numeric:tabular-nums}
	.aws-kpi-val small{font-size:11px;font-weight:600;color:#94a3b8;margin-inline-start:4px}
	.aws-kpi-delta{display:inline-block;font-size:11px;font-weight:700;padding:1px 7px;border-radius:20px;margin-inline-start:6px;vertical-align:middle}
	.aws-kpi-delta.up{background:#ecfdf5;color:#047857}
	.aws-kpi-delta.down{background:#fef2f2;color:#b91c1c}
	.aws-kpi-delta.flat{background:#f1f5f9;color:#64748b}
	.aws-kpi-sub{font-size:11px;color:#94a3b8;margin-top:3px}
	.aws-cc-section{margin-top:20px}
	.aws-cc-secttl{display:flex;align-items:center;gap:8px;font-size:14px;font-weight:800;color:#0f172a;margin:0 0 12px}
	.aws-cc-secttl .fa{color:#2563eb}
	.aws-cc-grid2{display:grid;grid-template-columns:1fr 1fr;gap:14px}
	.aws-cc-grid3{display:grid;grid-template-columns:1.2fr 1fr 1fr;gap:14px}
	@media(max-width:1100px){.aws-cc-grid2,.aws-cc-grid3{grid-template-columns:1fr}}
	.aws-alerts{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px}
	.aws-alert{display:flex;gap:10px;align-items:flex-start;border-radius:10px;padding:12px;border:1px solid #e6eaf0;background:#fff}
	.aws-alert .fa{font-size:16px;margin-top:2px}
	.aws-alert.danger{border-color:#fecaca}.aws-alert.danger .fa{color:#dc2626}
	.aws-alert.warn{border-color:#fde68a}.aws-alert.warn .fa{color:#d97706}
	.aws-alert.info{border-color:#bfdbfe}.aws-alert.info .fa{color:#2563eb}
	.aws-alert b{font-size:12.5px;display:block;color:#0f172a}
	.aws-alert span{font-size:11px;color:#64748b;display:block;margin-top:2px;line-height:1.5}
	.aws-alert button{margin-top:8px}
	.aws-tbl{width:100%;border-collapse:collapse;font-size:12.5px}
	.aws-tbl th{background:#f8fafc;color:#475569;font-size:11px;font-weight:700;padding:9px 10px;border-bottom:1px solid #e6eaf0;text-align:start;white-space:nowrap}
	.aws-tbl td{padding:8px 10px;border-bottom:1px solid #f1f5f9;color:#334155;vertical-align:middle}
	.aws-tbl tbody tr{cursor:pointer;transition:background .1s}
	.aws-tbl tbody tr:hover{background:#f8fafc}
	.aws-tbl-wrap{overflow-x:auto}
	.aws-chip{display:inline-block;padding:3px 10px;border-radius:20px;font-size:11px;font-weight:700;white-space:nowrap}
	.aws-chip.ok{background:#ecfdf5;color:#047857}.aws-chip.warn{background:#fffbeb;color:#b45309}
	.aws-chip.bad{background:#fef2f2;color:#b91c1c}.aws-chip.info{background:#eff6ff;color:#1d4ed8}.aws-chip.muted{background:#f1f5f9;color:#64748b}
	.aws-stat{display:flex;flex-direction:column;gap:2px;background:#f8fafc;border:1px solid #eef1f5;border-radius:10px;padding:10px 14px;min-width:110px}
	.aws-stat b{font-size:17px;color:#0f172a;font-variant-numeric:tabular-nums}
	.aws-stat span{font-size:11px;color:#64748b}
	.aws-qa-group{margin-bottom:14px}
	.aws-qa-group h5{font-size:12px;color:#64748b;font-weight:700;margin:0 0 8px;display:flex;align-items:center;gap:6px}
	.aws-qa-group h5 .fa{color:#2563eb}
	.aws-qa-row{display:flex;gap:8px;flex-wrap:wrap}
	.aws-rep-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:8px}
	.aws-rep{display:flex;align-items:center;gap:8px;padding:9px 12px;background:#fff;border:1px solid #e6eaf0;border-radius:9px;cursor:pointer;font-size:12px;color:#334155;transition:all .12s}
	.aws-rep:hover{border-color:#93c5fd;background:#eff6ff;color:#1d4ed8}
	.aws-rep .fa{color:#2563eb;font-size:13px}
	.aws-cat{font-size:11px;font-weight:800;color:#94a3b8;letter-spacing:.04em;margin:14px 0 8px}
	.aws-cat:first-child{margin-top:0}
	.aws-empty{padding:26px;text-align:center;color:#94a3b8;font-size:12.5px;background:#fff;border:1px dashed #e2e8f0;border-radius:10px}
	.aws-ops-search{margin-bottom:10px;max-width:340px}
	.aws-funnel-row{display:flex;align-items:center;gap:10px;margin-bottom:8px;font-size:12px}
	.aws-funnel-row .fl{width:90px;color:#475569;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
	.aws-funnel-bar{flex:1;height:22px;background:#eef1f5;border-radius:6px;overflow:hidden;position:relative}
	.aws-funnel-bar i{display:block;height:100%;background:linear-gradient(90deg,#2563eb,#3b82f6);border-radius:6px;min-width:2px}
	.aws-funnel-n{width:44px;text-align:end;font-weight:800;color:#0f172a;font-variant-numeric:tabular-nums}
	.aws-timeline{position:relative;padding-inline-start:22px}
	.aws-timeline:before{content:"";position:absolute;inset-inline-start:7px;top:6px;bottom:6px;width:2px;background:#e2e8f0}
	.aws-tl-item{position:relative;padding:8px 0 8px 4px;border-bottom:1px solid #f1f5f9;cursor:pointer}
	.aws-tl-item:last-child{border-bottom:none}
	.aws-tl-item:before{content:"";position:absolute;inset-inline-start:-19px;top:14px;width:10px;height:10px;border-radius:50%;background:#fff;border:3px solid #2563eb}
	.aws-tl-item .tl-kind{display:inline-block;font-size:10px;font-weight:700;padding:1px 7px;border-radius:10px;background:#eff6ff;color:#1d4ed8;margin-inline-end:6px}
	.aws-tl-item b{font-size:12.5px;color:#0f172a}
	.aws-tl-item .tl-meta{font-size:11px;color:#94a3b8}
	`;

	function injectCCStyles() {
		if (!$("#crm-cc-css").length) {
			page.main.append("<style id='crm-cc-css'>" + CC_CSS + "</style>");
		}
	}

	function fmtMoney(v) {
		if (v === null || v === undefined || v === "" || isNaN(v)) return "—";
		return Number(v).toLocaleString("en-US", { maximumFractionDigits: 2 });
	}
	function fmtPct(v) {
		if (v === null || v === undefined) return "—";
		return v + "%";
	}
	function periodLabel(win) {
		var p = PERIOD_TXT[(win && win.key) || "month"] || PERIOD_TXT.month;
		var base = L(p.ar, p.en);
		if (!win || !win.from_date) return base;
		var f = String(win.from_date).slice(0, 10), t = String(win.to_date).slice(0, 10);
		return base + " (" + f + " " + (LANG === "ar" ? "←" : "→") + " " + t + ")";
	}
	function monthLabel(ym) {
		var p = ym.split("-");
		return MONTHS[LANG][parseInt(p[1], 10) - 1] + " " + p[0].slice(2);
	}
	function kpiToneColor(tone) {
		return { ok: "#059669", warn: "#d97706", bad: "#dc2626", info: "#2563eb" }[tone] || "#2563eb";
	}
	function kpiValue(k) {
		if (k.key === "win_rate") return fmtPct(k.value);
		if (["pipeline", "weighted", "revenue"].indexOf(k.key) !== -1) return fmtMoney(k.value);
		return String(k.value === null || k.value === undefined ? "—" : k.value);
	}
	function kpiTarget(t) {
		var map = {
			leads: function () { showSection("leads"); },
			opportunities: function () { showSection("opportunities"); },
			cases: function () { showSection("cases"); },
			followups: function () { showSection("followups"); },
			campaigns: function () { showSection("campaigns"); },
			revenue: function () { frappe.set_route("query-report", "CRM Customer Revenue"); },
		};
		return map[t] || function () {};
	}
	function renderKpiCard(k) {
		var meta = KPI_META[k.key] || {};
		var m = meta[LANG] || meta.ar || { label: k.key, icon: "money", tone: "info", tooltip: "" };
		var delta = "";
		if (k.delta !== null && k.delta !== undefined) {
			var up = k.delta > 0, flat = k.delta === 0;
			var good = k.invert ? !up : up;
			var cls = flat ? "flat" : (good ? "up" : "down");
			var arrow = flat ? "" : (up ? "▲ " : "▼ ");
			delta = '<span class="aws-kpi-delta ' + cls + '">' + arrow + Math.abs(k.delta).toFixed(1) + "%</span>";
		}
		return (
			'<div class="aws-cc-card aws-kpi" data-target="' + esc(k.target || "") + '" title="' + esc(m.tooltip || "") + '" tabindex="0" role="button" aria-label="' + esc(m.label) + '">' +
			'<div class="aws-kpi-ic" style="--kc:' + kpiToneColor(m.tone) + '"><i class="fa fa-' + m.icon + '"></i></div>' +
			'<div style="min-width:0">' +
			'<div class="aws-cc-label">' + esc(m.label) + ' <i class="fa fa-info-circle"></i></div>' +
			'<div class="aws-kpi-val">' + esc(kpiValue(k)) + (state.cc && state.cc.meta.currency && ["pipeline","weighted","revenue"].indexOf(k.key)!==-1 ? "<small>" + esc(state.cc.meta.currency) + "</small>" : "") + delta + "</div>" +
			'<div class="aws-kpi-sub">' + (k.prev !== null && k.prev !== undefined ? tx("السابق: ") + esc(kpiValue({key:k.key,value:k.prev})) : tx("حالي")) + "</div>" +
			"</div></div>"
		);
	}
	function renderAlert(a) {
		var act = a.action || {};
		var al = act.label_key ? ACT_LABELS[act.label_key] : null;
		var actLabel = al ? L(al.ar, al.en) : (act.label || "");
		var txt = alertText(a);
		var btnType = act.type === "report" ? "report" : act.type === "list" ? "list" : "route";
		return (
			'<div class="aws-alert ' + esc(a.severity || "info") + '">' +
			'<i class="fa fa-' + esc(a.icon || "info-circle") + '"></i>' +
			'<div style="flex:1;min-width:0"><b>' + esc(txt.title) + "</b><span>" + esc(txt.detail || "") + "</span>" +
			(actLabel ? '<button class="btn btn-xs btn-default aws-alert-act" data-type="' + btnType + '" data-target="' + esc(act.target || "") + '">' + esc(actLabel) + "</button>" : "") +
			"</div></div>"
		);
	}

	function renderFunnel(funnel, meta) {
		if (!funnel || !funnel.length) return '<div class="aws-empty">' + esc(tx("لا توجد بيانات")) + "</div>";
		var max = Math.max.apply(null, funnel.map(function (f) { return f.count; }).concat([1]));
		var order = { "New": 0, "Contacted": 1, "Qualified": 2, "Nurturing": 3, "Converted": 4, "Disqualified": 5, "Lost": 6 };
		var rows = funnel.slice().sort(function (a, b) { return (order[a.status] || 9) - (order[b.status] || 9); });
		var html = "";
		rows.forEach(function (f) {
			html += '<div class="aws-funnel-row"><div class="fl">' + esc(statusText(f.status)) + '</div>' +
				'<div class="aws-funnel-bar"><i style="width:' + (f.count / max * 100).toFixed(1) + '%"></i></div>' +
				'<div class="aws-funnel-n">' + f.count + "</div></div>";
		});
		if (meta && meta.conversion_rate !== null && meta.conversion_rate !== undefined) {
			html += '<div style="margin-top:10px;padding-top:10px;border-top:1px solid #f1f5f9;font-size:12px;color:#475569">' +
				'<b>' + esc(tx("نسبة التحويل")) + ':</b> ' + esc(fmtPct(meta.conversion_rate)) +
				' <span style="color:#94a3b8">(' + esc(tx("محوّل")) + " " + (meta.converted || 0) + " / " + (meta.total || 0) + ")</span></div>";
		}
		return html;
	}

	function renderSources(sources) {
		if (!sources || !sources.length) return '<div class="aws-empty">' + esc(tx("لا توجد بيانات")) + "</div>";
		var max = Math.max.apply(null, sources.map(function (s) { return s.count; }).concat([1]));
		var html = "";
		sources.forEach(function (s) {
			html += '<div class="aws-funnel-row"><div class="fl">' + esc(channelText(s.source)) + '</div>' +
				'<div class="aws-funnel-bar"><i style="width:' + (s.count / max * 100).toFixed(1) + '%;background:linear-gradient(90deg,#059669,#10b981)"></i></div>' +
				'<div class="aws-funnel-n">' + s.count + "</div></div>";
		});
		return html;
	}

	function renderStages(stages) {
		if (!stages || !stages.length) return '<div class="aws-empty">' + esc(tx("لا توجد بيانات")) + "</div>";
		var max = Math.max.apply(null, stages.map(function (s) { return s.value || s.weighted || 0; }).concat([1]));
		var html = '<div class="aws-tbl-wrap"><table class="aws-tbl"><thead><tr><th>' + esc(tx("المرحلة")) + "</th><th>" + esc(tx("عدد")) + "</th><th>" + esc(tx("القيمة")) + "</th><th>" + esc(tx("مرجحة")) + "</th></tr></thead><tbody>";
		stages.forEach(function (s) {
			var pct = Math.min(100, (s.value || 0) / max * 100);
			html += "<tr><td><b>" + esc(statusText(s.stage)) + '</b><div style="height:4px;background:#eef1f5;border-radius:3px;margin-top:4px;max-width:120px"><div style="height:100%;width:' + pct.toFixed(0) + '%;background:#2563eb;border-radius:3px"></div></div></td>' +
				"<td>" + s.count + "</td><td>" + fmtMoney(s.value) + "</td><td>" + fmtMoney(s.weighted) + "</td></tr>";
		});
		return html + "</tbody></table></div>";
	}

	function renderTouches(touches) {
		if (!touches || !touches.length) return '<div class="aws-empty">' + esc(tx("لا توجد بيانات")) + "</div>";
		var html = '<div class="aws-timeline">';
		touches.forEach(function (t) {
			var k = KIND_TX[t.kind] || { ar: t.kind, en: t.kind, icon: "circle" };
			var dt = KIND_TX[t.kind];
			var label = L(k.ar, k.en);
			var sub = [channelText(t.channel), statusText(t.status), t.owner].filter(Boolean).join(" · ");
			var dtName = { interaction: "CRM Interaction Log", followup: "Customer Follow Up", case: "CRM Case Ticket", lead: "CRM Lead", opportunity: "CRM Opportunity" }[t.kind];
			html += '<div class="aws-tl-item" data-dt="' + esc(dtName || "") + '" data-name="' + esc(t.name) + '">' +
				'<span class="tl-kind"><i class="fa fa-' + k.icon + '"></i> ' + esc(label) + "</span>" +
				"<b>" + esc(t.subject || t.name) + "</b>" +
				'<div class="tl-meta">' + esc(fmtDate(t.date)) + (t.ref ? " · " + esc(t.ref) : "") + (sub ? " · " + esc(sub) : "") + "</div></div>";
		});
		return html + "</div>";
	}

	function renderOpenCases(rows) {
		if (!rows || !rows.length) return '<div class="aws-empty">' + esc(tx("لا توجد بيانات")) + "</div>";
		var html = '<div class="aws-tbl-wrap"><table class="aws-tbl"><thead><tr><th>' + esc(tx("الحالة")) + "</th><th>" + esc(tx("الأولوية")) + "</th><th>" + esc(tx("التصنيف")) + "</th><th>" + esc(tx("المُسند")) + "</th><th>SLA</th><th>" + esc(tx("الحالة")) + "</th></tr></thead><tbody>";
		rows.forEach(function (r) {
			var sla = r.is_sla_breached ? '<span class="aws-chip bad">' + esc(L("متجاوز", "Breached")) + "</span>"
				: (r.sla_due_date ? '<span style="font-size:11px;color:#64748b">' + esc(fmtDate(r.sla_due_date)) + "</span>" : "—");
			html += '<tr class="aws-case-row" data-name="' + esc(r.name) + '">' +
				"<td><b>" + esc(r.title || r.name) + "</b></td>" +
				'<td><span class="aws-chip ' + statusTone(r.priority) + '">' + esc(statusText(r.priority)) + "</span></td>" +
				"<td>" + esc(channelText(r.case_category)) + "</td>" +
				"<td>" + esc(r.assigned_to || "—") + "</td><td>" + sla + "</td>" +
				'<td><span class="aws-chip ' + statusTone(r.status) + '">' + esc(statusText(r.status)) + "</span></td></tr>";
		});
		return html + "</tbody></table></div>";
	}

	function renderCampaigns(rows) {
		if (!rows || !rows.length) return '<div class="aws-empty">' + esc(tx("لا توجد بيانات")) + "</div>";
		var html = '<div class="aws-tbl-wrap"><table class="aws-tbl"><thead><tr><th>' + esc(tx("الحملة")) + "</th><th>" + esc(tx("النوع")) + "</th><th>" + esc(tx("الحالة")) + "</th><th>" + esc(tx("الفترة")) + "</th><th>" + esc(tx("الجمهور المستهدف")) + "</th><th>" + esc(tx("تكلفة")) + "</th><th>" + esc(tx("إيرادات")) + "</th></tr></thead><tbody>";
		rows.forEach(function (r) {
			var roi = r.campaign_cost > 0 ? Math.round((r.generated_revenue / r.campaign_cost - 1) * 100) : null;
			html += '<tr class="aws-camp-row" data-name="' + esc(r.name) + '">' +
				"<td><b>" + esc(r.campaign_name || r.name) + "</b></td>" +
				"<td>" + esc(channelText(r.campaign_type)) + "</td>" +
				'<td><span class="aws-chip ' + statusTone(r.status) + '">' + esc(statusText(r.status)) + "</span></td>" +
				"<td style='font-size:11px;color:#64748b'>" + esc(fmtDate(r.start_date)) + " ← " + esc(fmtDate(r.end_date)) + "</td>" +
				"<td>" + (r.target_audience_size || "—") + "</td>" +
				"<td>" + fmtMoney(r.campaign_cost) + "</td>" +
				"<td>" + fmtMoney(r.generated_revenue) + (roi !== null ? ' <span style="font-size:10px;color:#047857">(' + (roi >= 0 ? "+" : "") + roi + "%)</span>" : "") + "</td></tr>";
		});
		return html + "</tbody></table></div>";
	}

	function renderOpportunities(rows) {
		if (!rows || !rows.length) return '<div class="aws-empty">' + esc(tx("لا توجد بيانات")) + "</div>";
		var html = '<div class="aws-tbl-wrap"><table class="aws-tbl"><thead><tr><th>' + esc(tx("الفرصة")) + "</th><th>" + esc(tx("المرحلة")) + "</th><th>" + esc(tx("القيمة")) + "</th><th>" + esc(tx("الإغلاق المتوقع")) + "</th><th>" + esc(tx("الربح المتوقع")) + "</th><th>" + esc(tx("المالك")) + "</th></tr></thead><tbody>";
		rows.forEach(function (r) {
			var overdue = r.expected_closing_date && String(r.expected_closing_date).slice(0, 10) < new Date().toISOString().slice(0, 10);
			html += '<tr class="aws-opp-row" data-name="' + esc(r.name) + '">' +
				"<td><b>" + esc(r.opportunity_title || r.name) + "</b></td>" +
				'<td><span class="aws-chip ' + statusTone(r.stage) + '">' + esc(statusText(r.stage)) + "</span></td>" +
				"<td><b>" + fmtMoney(r.deal_value) + "</b></td>" +
				'<td style="font-size:11px;' + (overdue ? "color:#b91c1c;font-weight:700" : "color:#64748b") + '">' + esc(fmtDate(r.expected_closing_date)) + "</td>" +
				"<td>" + fmtMoney(r.expected_profit) + "</td>" +
				"<td style='font-size:11px;color:#94a3b8'>" + esc(r.opportunity_owner || "—") + "</td></tr>";
		});
		return html + "</tbody></table></div>";
	}

	function renderTopCustomers(rows) {
		if (!rows || !rows.length) return '<div class="aws-empty">' + esc(tx("لا توجد بيانات")) + "</div>";
		var max = Math.max.apply(null, rows.map(function (r) { return r.revenue; }).concat([1]));
		var html = "";
		rows.forEach(function (r) {
			html += '<div class="aws-funnel-row" style="cursor:pointer" data-customer="' + esc(r.name) + '"><div class="fl" style="width:130px">' + esc(r.name) + "</div>" +
				'<div class="aws-funnel-bar"><i style="width:' + (r.revenue / max * 100).toFixed(1) + '%;background:linear-gradient(90deg,#7c3aed,#a78bfa)"></i></div>' +
				'<div class="aws-funnel-n" style="width:110px">' + fmtMoney(r.revenue) + '</div></div>';
		});
		return '<div style="font-size:11px;color:#94a3b8;margin-bottom:8px">' + esc(tx("عدد")) + " / " + esc(tx("إيرادات")) + "</div>" + html;
	}

	var QUICK_GROUPS = [
		{ title: "دورة المبيعات", icon: "line-chart", items: [
			["fa-user-plus", "عملاء محتملون", "CRM Lead", "new"],
			["fa-handshake-o", "فرصة جديدة", "CRM Opportunity", "new"],
			["fa-bullhorn", "حملة جديدة", "CRM Campaign", "new"],
			["fa-comments-o", "تسجيل تفاعل", "CRM Interaction Log", "new"],
			["fa-phone", "متابعة جديدة", "Customer Follow Up", "new"],
		] },
		{ title: "خدمة العملاء", icon: "headphones", items: [
			["fa-ticket", "تذكرة جديدة", "CRM Case Ticket", "new"],
			["fa-star-half-o", "تقييم عميل", "Customer Feedback", "new"],
			["fa-id-card-o", "ملف عميل جديد", "Customer Profile", "new"],
			["fa-address-book", "الأطراف", "Party", "list"],
		] },
	];

	var REPORT_GROUPS = [
		{ cat: "العملاء المحتملون والفرص", items: [
			["CRM Lead Register", "سجل العملاء المحتملين"], ["CRM Opportunity Register", "سجل الفرص"],
			["CRM Pipeline Value", "قيمة خط المبيعات"],
		] },
		{ cat: "خدمة العملاء", items: [
			["CRM Case Ticket Register", "سجل التذاكر"], ["CRM Case SLA Compliance", "التزام اتفاقية الخدمة"],
		] },
		{ cat: "التسويق والتفاعل", items: [
			["CRM Campaign Register", "سجل الحملات"], ["CRM Interaction Log Register", "سجل التفاعلات"],
		] },
		{ cat: "تحليلات العملاء", items: [
			["Customer Profile Register", "سجل ملفات العملاء"], ["CRM Customer Revenue", "إيرادات العملاء"],
			["Omnexa Customer Core Document Summary", "ملخص المستندات"],
		] },
	];

	function renderQuickActions() {
		var perms = (state.cc && state.cc.permissions) || {};
		var html = "";
		QUICK_GROUPS.forEach(function (g) {
			html += '<div class="aws-qa-group"><h5><i class="fa fa-' + g.icon + '"></i> ' + esc(tx(g.title)) + "</h5><div class=\"aws-qa-row\">";
			g.items.forEach(function (it) {
				var target = it[2], mode = it[3];
				var allowed = mode === "new" ? (perms[target] ? !!perms[target].create : canCreate(target)) : true;
				if (!allowed) return;
				html += '<button class="btn btn-default btn-sm aws-qa" data-t="' + esc(target) + '" data-m="' + mode + '">' +
					'<i class="fa ' + it[0] + '"></i> ' + esc(tx(it[1])) + "</button>";
			});
			html += "</div></div>";
		});
		return html;
	}
	function renderReports() {
		var html = "";
		REPORT_GROUPS.forEach(function (g) {
			html += '<div class="aws-cat">' + esc(tx(g.cat)) + '</div><div class="aws-rep-grid">';
			g.items.forEach(function (it) {
				html += '<div class="aws-rep" data-report="' + esc(it[0]) + '"><i class="fa fa-file-text-o"></i> ' + esc(LANG === "en" ? it[0] : it[1]) + "</div>";
			});
			html += "</div>";
		});
		return html;
	}

	function renderCC(data) {
		state.cc = data;
		injectCCStyles();
		var meta = data.meta || {};
		var win = meta.period || {};

		var scopeLabel = ccScopeLabel(meta, data) || meta.company || "—";
		var html = '<div class="aws-cc">';
		html += '<div class="aws-cc-head"><div>' +
			'<h3 class="aws-cc-title"><i class="fa fa-users" style="color:#2563eb;margin-inline-end:8px"></i>' + esc(tx("مركز قيادة المبيعات")) + '</h3>' +
			'<div class="aws-cc-sub"><i class="fa fa-sitemap" style="color:#94a3b8"></i> ' + esc(scopeLabel) +
			" · " + esc(periodLabel(win)) +
			(meta.currency ? " · " + esc(meta.currency) : "") + "</div></div>" +
			'<div class="aws-cc-filters">' +
			filterSelect("crm-f-period", tx("الفترة"), [
				{ value: "month", label: tx("هذا الشهر") }, { value: "quarter", label: tx("هذا الربع") },
				{ value: "year", label: tx("هذه السنة") }, { value: "all", label: tx("كل الفترات") },
			], state.period, function (v) { state.period = v; renderDashboard(); }) +
			"</div></div>";

		if (data.restricted) {
			html += '<div class="aws-cc-card" style="color:#64748b">' + esc(L("لا تملك صلاحية المبيعات لعرض بيانات مركز القيادة. تواصل مع مدير المبيعات.", "You do not have sales permission to view the command center. Contact the sales manager.")) + '</div></div>';
			content.html(html);
			return;
		}

		html += '<div class="aws-cc-kpis">';
		(data.kpis || []).forEach(function (k) { html += renderKpiCard(k); });
		html += "</div>";

		if (data.alerts && data.alerts.length) {
			html += '<div class="aws-cc-section"><h4 class="aws-cc-secttl"><i class="fa fa-bell"></i> ' + esc(tx("التنبيهات والإجراءات المطلوبة")) + '</h4><div class="aws-alerts">';
			data.alerts.forEach(function (a) { html += renderAlert(a); });
			html += "</div></div>";
		}

		html += '<div class="aws-cc-section"><div class="aws-cc-grid3">' +
			'<div class="aws-cc-card"><h5 style="margin:0 0 10px;font-size:13px;color:#0f172a"><i class="fa fa-filter" style="color:#2563eb"></i> ' + esc(tx("قمع العملاء المحتملين")) + "</h5>" + renderFunnel(data.funnel, data.funnel_meta) + "</div>" +
			'<div class="aws-cc-card"><h5 style="margin:0 0 10px;font-size:13px;color:#0f172a"><i class="fa fa-pie-chart" style="color:#2563eb"></i> ' + esc(tx("مصادر العملاء المحتملين")) + "</h5>" + renderSources(data.lead_sources) + "</div>" +
			'<div class="aws-cc-card"><h5 style="margin:0 0 10px;font-size:13px;color:#0f172a"><i class="fa fa-line-chart" style="color:#2563eb"></i> ' + esc(tx("الفرص حسب المرحلة")) + "</h5>" + renderStages(data.pipeline_stages) + "</div>" +
			"</div></div>";

		html += '<div class="aws-cc-section"><h4 class="aws-cc-secttl"><i class="fa fa-clock-o"></i> ' + esc(tx("أحدث الأنشطة")) + '</h4><div class="aws-cc-card">' + renderTouches(data.recent_touches) + "</div></div>";

		html += '<div class="aws-cc-section"><div class="aws-cc-grid2">' +
			'<div class="aws-cc-card"><h5 style="margin:0 0 10px;font-size:13px;color:#0f172a"><i class="fa fa-ticket" style="color:#dc2626"></i> ' + esc(tx("الحالات المفتوحة")) + "</h5>" + renderOpenCases(data.open_cases_rows) + "</div>" +
			'<div class="aws-cc-card"><h5 style="margin:0 0 10px;font-size:13px;color:#0f172a"><i class="fa fa-handshake-o" style="color:#2563eb"></i> ' + esc(tx("صفقات مفتوحة")) + "</h5>" + renderOpportunities(data.opportunities) + "</div>" +
			"</div></div>";

		html += '<div class="aws-cc-section"><div class="aws-cc-grid2">' +
			'<div class="aws-cc-card"><h5 style="margin:0 0 10px;font-size:13px;color:#0f172a"><i class="fa fa-bullhorn" style="color:#7c3aed"></i> ' + esc(tx("الحملات")) + "</h5>" + renderCampaigns(data.campaigns) + "</div>" +
			'<div class="aws-cc-card"><h5 style="margin:0 0 10px;font-size:13px;color:#0f172a"><i class="fa fa-trophy" style="color:#d97706"></i> ' + esc(tx("أعلى العملاء إيراداً")) + "</h5>" + renderTopCustomers(data.top_customers) + "</div>" +
			"</div></div>";

		html += '<div class="aws-cc-section"><h4 class="aws-cc-secttl"><i class="fa fa-bolt"></i> ' + esc(tx("الإجراءات السريعة")) + '</h4><div class="aws-cc-card">' + renderQuickActions() + "</div></div>";

		html += '<div class="aws-cc-section"><h4 class="aws-cc-secttl"><i class="fa fa-file-text-o"></i> ' + esc(tx("التقارير والتحليلات")) + '</h4><div class="aws-cc-card">' + renderReports() + "</div></div>";

		html += "</div>";
		content.html(html);
		bindCC(data);
	}

	function ccScopeLabel(meta, data) {
		var sc = (meta && meta.scope) || {};
		var parts = [];
		if (sc.company) parts.push(sc.company);
		if (sc.branch) parts.push(sc.branch_label || sc.branch);
		else if (sc.all_branches) parts.push(tx("كل الفروع"));
		if (sc.activity) {
			var al = null;
			((data && data.activities) || []).forEach(function (a) {
				if (a.value === sc.activity) al = a;
			});
			parts.push(al ? (LANG === "en" ? (al.label_en || al.label) : (al.label_ar || al.label)) : sc.activity);
		}
		return parts.join(" · ");
	}

	function filterSelect(id, label, options, current, onChange) {
		var opts = options.map(function (o) {
			return '<option value="' + esc(o.value) + '"' + (String(o.value) === String(current || "") ? " selected" : "") + ">" + esc(o.label) + "</option>";
		}).join("");
		return '<select id="' + id + '" class="form-control input-sm" title="' + esc(label) + '" aria-label="' + esc(label) + '">' + opts + "</select>";
	}

	function bindCC(data) {
		content.find("#crm-f-period").on("change", function () { state.period = $(this).val(); renderDashboard(); });

		content.find(".aws-kpi").on("click", function () {
			var target = $(this).attr("data-target");
			if (target) kpiTarget(target)();
		});
		// Keyboard access (WCAG 2.1.1): Enter/Space activates clickable cards & rows
		var clickable = ".aws-kpi,.aws-tl-item,.aws-case-row,.aws-camp-row,.aws-opp-row,.aws-rep,.aws-qa";
		content.find(clickable).attr("tabindex", "0");
		content.on("keydown.crm_a11y", clickable, function (e) {
			if (e.key === "Enter" || e.key === " ") {
				e.preventDefault();
				$(this).trigger("click");
			}
		});

		content.find(".aws-alert-act").on("click", function () {
			var t = $(this).attr("data-type"), target = $(this).attr("data-target");
			if (t === "report") frappe.set_route("query-report", target);
			else if (t === "list") frappe.set_route("List", target, "List");
			else if (t === "route") frappe.set_route(target);
		});

		content.find(".aws-tl-item").on("click", function () {
			var dt = $(this).attr("data-dt");
			if (dt) openDoc(dt, $(this).attr("data-name"));
		});
		content.find(".aws-case-row").on("click", function () { openDoc("CRM Case Ticket", $(this).attr("data-name")); });
		content.find(".aws-camp-row").on("click", function () { openDoc("CRM Campaign", $(this).attr("data-name")); });
		content.find(".aws-opp-row").on("click", function () { openDoc("CRM Opportunity", $(this).attr("data-name")); });

		content.find(".aws-qa").on("click", function () {
			var t = $(this).attr("data-t"), m = $(this).attr("data-m");
			if (t.indexOf("page:") === 0) { frappe.set_route(t.slice(5)); return; }
			if (t.indexOf("report:") === 0) { frappe.set_route("query-report", t.slice(7)); return; }
			if (m === "new") newDoc(t); else listAll(t);
		});

		content.find(".aws-rep").on("click", function () {
			frappe.set_route("query-report", $(this).attr("data-report"));
		});
	}

	function renderReportsPage() {
		injectCCStyles();
		content.html('<div class="aws-cc"><h3 class="aws-cc-title" style="margin-bottom:14px"><i class="fa fa-file-text-o" style="color:#2563eb"></i> ' + esc(tx("التقارير والتحليلات")) + "</h3><div class=\"aws-cc-card\">" + renderReports() + "</div></div>");
		bindCC(state.cc || {});
	}

	function renderDashboard() {
		injectCCStyles();
		content.html('<div class="aws-cc"><div class="aws-cc-card" style="color:#64748b">' + esc(tx("جارٍ تحميل مركز القيادة…")) + "</div></div>");
		callAPI("omnexa_customer_core.crm_workspace_api.get_command_center", {
			period: state.period || "month",
		}).then(function (data) {
			renderCC(data || {});
		}).catch(function (e) { showError(e); });
	}

	function renderDoctype(cfg, title) {
		content.html('<div style="padding:20px;color:#64748b">' + esc(tx("جارٍ التحميل…")) + "</div>");
		frappe.model.with_doctype(cfg.doctype).then(function () {
			var canNew = canCreate(cfg.doctype);
			var header =
				'<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:14px">' +
				'<h4 style="margin:0">' + esc(title) + "</h4>" +
				'<div>' +
				(canNew ? '<button class="btn btn-primary btn-sm aws-new" style="margin-left:8px">' + esc(tx("+ جديد")) + "</button>" : "") +
				'<button class="btn btn-default btn-sm aws-all">' + esc(tx("عرض الكل")) + "</button>" +
				"</div></div>";
			content.html(header + '<div class="aws-tbl-wrap"><div style="padding:20px;color:#64748b">' + esc(tx("جارٍ التحميل…")) + "</div></div>");
			content.find(".aws-new").on("click", function () { newDoc(cfg.doctype); });
			content.find(".aws-all").on("click", function () { listAll(cfg.doctype); });

			var meta = frappe.get_meta(cfg.doctype) || {};
			var fmap = {};
			(meta.fields || []).forEach(function (d) { fmap[d.fieldname] = d; });
			var cols = cfg.fields.filter(function (f) { return fmap[f]; });
			var fields = ["name", "modified"].concat(cols);
			callAPI("frappe.client.get_list", {
				doctype: cfg.doctype,
				fields: JSON.stringify(fields),
				order_by: "modified desc",
				limit_page_length: 15,
			}).then(function (rows) {
				var wrap = content.find(".aws-tbl-wrap");
				if (!rows || !rows.length) {
					wrap.html('<div class="aws-empty">' + esc(tx("لا توجد سجلات")) + "</div>");
					return;
				}
				var html = '<div class="aws-cc-card"><div class="aws-tbl-wrap"><table class="aws-tbl"><thead><tr><th>' + esc(tx("الاسم")) + "</th>";
				cols.forEach(function (f) {
					var label = fmap[f] && fmap[f].label ? fmap[f].label : f;
					if (LANG !== "en" && FIELD_LABEL_TX[label]) label = FIELD_LABEL_TX[label];
					html += "<th>" + esc(label) + "</th>";
				});
				html += "<th>" + esc(tx("آخر تعديل")) + "</th></tr></thead><tbody>";
				rows.forEach(function (r) {
					html += '<tr class="aws-row" data-name="' + esc(r.name) + '"><td><b>' + esc(r.name) + "</b></td>";
					cols.forEach(function (f) {
						var v = r[f];
						if (fmap[f] && fmap[f].fieldtype === "Select" && v) v = statusText(v);
						html += "<td>" + fmt(v) + "</td>";
					});
					html += "<td style='color:#94a3b8;font-size:12px'>" + esc((r.modified || "").slice(0, 10)) + "</td></tr>";
				});
				wrap.html(html + "</tbody></table></div></div>");
				wrap.find(".aws-row").on("click", function () {
					openDoc(cfg.doctype, $(this).attr("data-name"));
				});
			}).catch(function (e) {
				content.find(".aws-tbl-wrap").html('<div class="aws-empty" style="color:#991b1b">' + esc(tx("تعذر تحميل السجلات: ") + (e.message || e)) + "</div>");
			});
		}).catch(function (e) {
			content.html('<div class="aws-cc"><div class="aws-cc-card" style="color:#991b1b">' + esc(tx("خطأ في تعريف النوع: ") + (e.message || e)) + "</div></div>");
		});
	}

	// ================= Customer 360 =================
	function c360Table(title, icon, tone, rows, cols, doctype) {
		if (!rows || !rows.length) return "";
		var html = '<div class="aws-cc-card"><h5 style="margin:0 0 10px;font-size:13px;color:#0f172a"><i class="fa fa-' + icon + '" style="color:' + tone + '"></i> ' + esc(title) + " (" + rows.length + ")</h5>" +
			'<div class="aws-tbl-wrap"><table class="aws-tbl"><thead><tr>';
		cols.forEach(function (c) { html += "<th>" + esc(c.label) + "</th>"; });
		html += "</tr></thead><tbody>";
		rows.forEach(function (r) {
			html += '<tr class="aws-c360-row" data-dt="' + esc(doctype || "") + '" data-name="' + esc(r.name || "") + '">';
			cols.forEach(function (c) {
				var v = c.raw ? c.raw(r) : r[c.key];
				html += "<td>" + (c.html ? v : fmt(v)) + "</td>";
			});
			html += "</tr>";
		});
		return html + "</tbody></table></div></div>";
	}

	function c360Chip(s) {
		return '<span class="aws-chip ' + statusTone(s) + '">' + esc(statusText(s)) + "</span>";
	}

	function c360Money(v) { return v === null || v === undefined ? "—" : fmtMoney(v); }

	function renderCustomer360() {
		injectCCStyles();
		var html = '<div class="aws-cc">' +
			'<div class="aws-cc-head"><div><h3 class="aws-cc-title"><i class="fa fa-address-card-o" style="color:#2563eb"></i> ' + esc(L("ملف العميل 360", "Customer 360")) + '</h3>' +
			'<div class="aws-cc-sub">' + esc(L("البحث في ملفات العملاء المعروضة لك حسب صلاحياتك", "Search customer profiles visible to you")) + "</div></div></div>" +
			'<div class="aws-cc-card" style="margin-bottom:14px"><div style="display:flex;gap:10px;align-items:center">' +
			'<i class="fa fa-search" style="color:#94a3b8"></i>' +
			'<input id="c360-q" type="search" class="form-control" style="max-width:420px" placeholder="' + esc(L("اسم العميل، الكود، أو العميل المرتبط…", "Customer name, code, or linked customer…")) + '" aria-label="' + esc(L("بحث في ملفات العملاء", "Search customer profiles")) + '"/>' +
			'<button id="c360-go" class="btn btn-primary btn-sm">' + esc(tx("بحث")) + "</button></div>" +
			'<div id="c360-results" aria-live="polite" style="margin-top:10px"></div></div>' +
			'<div id="c360-body" aria-live="polite"></div></div>';
		content.html(html);

		var timer = null;
		function search() {
			var q = $("#c360-q").val();
			callAPI("omnexa_customer_core.crm_workspace_api.search_customers", { q: q, limit: 12 })
				.then(function (rows) {
					var box = $("#c360-results");
					if (!rows || !rows.length) { box.html('<div class="aws-empty" style="padding:10px">' + esc(tx("لا توجد بيانات")) + "</div>"); return; }
					var h = '<div class="aws-tbl-wrap"><table class="aws-tbl"><tbody>';
					rows.forEach(function (r) {
						h += '<tr class="aws-c360-pick" data-name="' + esc(r.name) + '" tabindex="0" role="link" aria-label="' + esc(r.customer_name || r.name) + '" style="cursor:pointer">' +
							"<td><b>" + esc(r.customer_name || r.name) + "</b></td>" +
							"<td>" + esc(r.customer_code || "") + "</td>" +
							"<td>" + esc(r.linked_customer || "") + "</td>" +
							"<td>" + c360Chip(r.status) + "</td></tr>";
					});
					box.html(h + "</tbody></table></div>");
					box.find(".aws-c360-pick").on("click", function () {
						load360($(this).attr("data-name"));
					});
					box.find(".aws-c360-pick").on("keydown", function (e) {
						if (e.key === "Enter") { e.preventDefault(); load360($(this).attr("data-name")); }
					});
				}).catch(function (e) { $("#c360-results").html('<div class="aws-empty" style="color:#991b1b">' + esc(e.message || e) + "</div>"); });
		}
		$("#c360-q").on("input", function () {
			clearTimeout(timer);
			timer = setTimeout(search, 350);
		});
		$("#c360-q").on("keydown", function (e) { if (e.key === "Enter") { clearTimeout(timer); search(); } });
		$("#c360-go").on("click", search);
		search();
	}

	function load360(profile) {
		var body = $("#c360-body");
		body.html('<div class="aws-cc-card" style="color:#64748b">' + esc(tx("جارٍ تحميل ملف العميل…")) + "</div>");
		callAPI("omnexa_customer_core.crm_workspace_api.get_customer_360", { customer_profile: profile })
			.then(function (d) { render360(d); })
			.catch(function (e) { body.html('<div class="aws-cc-card" style="color:#991b1b">' + esc(e.message || e) + "</div>"); });
	}

	function render360(d) {
		var p = d.profile || {};
		var t = d.totals || {};
		var cur = (state.cc && state.cc.meta && state.cc.meta.currency) || "";
		var html = "";

		// header card
		html += '<div class="aws-cc-card" style="margin-bottom:14px"><div style="display:flex;justify-content:space-between;flex-wrap:wrap;gap:14px">' +
			'<div><div style="font-size:18px;font-weight:800;color:#0f172a">' + esc(p.customer_name || p.name) +
			' <span style="font-size:12px;color:#94a3b8;font-weight:600">' + esc(p.customer_code || "") + "</span></div>" +
			'<div style="font-size:12px;color:#64748b;margin-top:4px">' +
			[esc(statusText(p.customer_type)), esc(p.mobile_no || ""), esc(p.email || ""),
			 p.customer_since ? esc(tx("عميل منذ") + " " + fmtDate(p.customer_since)) : ""].filter(Boolean).join(" · ") +
			"</div></div>" +
			'<div style="display:flex;gap:8px;align-items:flex-start;flex-wrap:wrap">' +
			c360Chip(p.status) +
			(p.risk_score !== null && p.risk_score !== undefined && p.risk_score !== "" ? '<span class="aws-chip ' + (flt0(p.risk_score) >= 70 ? "bad" : flt0(p.risk_score) >= 40 ? "warn" : "ok") + '">' + esc(L("مخاطر", "Risk")) + " " + esc(p.risk_score) + "</span>" : "") +
			(p.linked_customer ? '<button class="btn btn-xs btn-default aws-c360-cust" data-name="' + esc(p.linked_customer) + '">' + esc(tx("فتح العميل")) + "</button>" : "") +
			(p.party ? '<button class="btn btn-xs btn-default aws-c360-party" data-name="' + esc(p.party) + '">' + esc(tx("فتح الطرف")) + "</button>" : "") +
			"</div></div>" +
			'<div style="display:flex;gap:18px;flex-wrap:wrap;margin-top:12px;font-size:12px;color:#475569">' +
			"<span><b>" + esc(tx("هاتف")) + ":</b> " + esc(p.mobile_no || "—") + "</span>" +
			"<span><b>" + esc(tx("بريد")) + ":</b> " + esc(p.email || "—") + "</span>" +
			"<span><b>" + esc(tx("حد الائتمان")) + ":</b> " + c360Money(p.credit_limit) + (cur ? " " + esc(cur) : "") + "</span>" +
			"<span><b>" + esc(tx("الرصيد المستحق")) + ":</b> " + c360Money(p.outstanding_balance) + (cur ? " " + esc(cur) : "") + "</span>" +
			(p.preferred_language ? "<span><b>" + esc(tx("اللغة")) + ":</b> " + esc(p.preferred_language) + "</span>" : "") +
			"</div></div>";

		function flt0(v) { var n = parseFloat(v); return isNaN(n) ? 0 : n; }

		// KPI strip
		var kpis = [
			["إجمالي المفوتر", t.invoiced], ["المستحق", t.outstanding],
			["قيمة الطلبات", t.orders], ["قيمة الفرص المفتوحة", t.open_opps_value],
		];
		html += '<div class="aws-cc-kpis" style="grid-template-columns:repeat(auto-fill,minmax(170px,1fr))">';
		kpis.forEach(function (k) {
			html += '<div class="aws-cc-card" style="padding:12px"><div class="aws-cc-label">' + esc(tx(k[0])) + '</div>' +
				'<div style="font-size:17px;font-weight:800;color:#0f172a;margin-top:4px">' + c360Money(k[1]) + (cur ? '<small style="font-size:10px;color:#94a3b8"> ' + esc(cur) + "</small>" : "") + "</div></div>";
		});
		html += '<div class="aws-cc-card" style="padding:12px"><div class="aws-cc-label">' + esc(tx("رضا العميل")) + '</div>' +
			'<div style="font-size:17px;font-weight:800;color:#d97706;margin-top:4px">' +
			(d.satisfaction ? "★ " + esc(d.satisfaction) + " / 5" : "—") + "</div></div>" +
			'<div class="aws-cc-card" style="padding:12px"><div class="aws-cc-label">' + esc(tx("متابعات / حالات مفتوحة")) + '</div>' +
			'<div style="font-size:17px;font-weight:800;color:#0f172a;margin-top:4px">' +
			esc(t.open_followups) + " / " + esc(t.open_cases) + "</div></div>" +
			"</div>";

		// documents
		var docs = d.documents || {};
		var docTables = "";
		docTables += c360Table(tx("فواتير المبيعات"), "file-text-o", "#2563eb", docs.invoices, [
			{ key: "name", label: tx("الفاتورة"), html: true, raw: function (r) { return '<b>' + esc(r.name) + "</b>"; } },
			{ key: "posting_date", label: tx("التاريخ") },
			{ key: "grand_total", label: tx("الإجمالي"), raw: function (r) { return c360Money(r.grand_total); } },
			{ key: "outstanding_amount", label: tx("المستحق"), raw: function (r) { return c360Money(r.outstanding_amount); } },
			{ key: "status", label: tx("الحالة"), raw: function (r) { return c360Chip(r.status); } },
		], "Sales Invoice");
		docTables += c360Table(tx("أوامر البيع"), "shopping-cart", "#059669", docs.sales_orders, [
			{ key: "name", label: tx("الأمر") },
			{ key: "transaction_date", label: tx("التاريخ") },
			{ key: "grand_total", label: tx("الإجمالي"), raw: function (r) { return c360Money(r.grand_total); } },
			{ key: "status", label: tx("الحالة"), raw: function (r) { return c360Chip(r.status); } },
		], "Sales Order");
		docTables += c360Table(tx("عروض الأسعار"), "file-o", "#7c3aed", docs.quotations, [
			{ key: "name", label: tx("العرض") },
			{ key: "transaction_date", label: tx("التاريخ") },
			{ key: "grand_total", label: tx("الإجمالي"), raw: function (r) { return c360Money(r.grand_total); } },
			{ key: "status", label: tx("الحالة"), raw: function (r) { return c360Chip(r.status); } },
		], "Quotation");
		if (docTables) html += '<div class="aws-cc-section"><h4 class="aws-cc-secttl"><i class="fa fa-money"></i> ' + esc(tx("المستندات التجارية")) + '</h4><div class="aws-cc-grid2">' + docTables + "</div></div>";

		// opportunities
		html += '<div class="aws-cc-section"><h4 class="aws-cc-secttl"><i class="fa fa-handshake-o"></i> ' + esc(tx("الفرص")) + "</h4>" +
			'<div class="aws-cc-grid2">' +
			c360Table(tx("الفرص البيعية"), "handshake-o", "#2563eb", d.opportunities, [
				{ key: "name", label: tx("الفرصة") },
				{ key: "stage", label: tx("المرحلة"), raw: function (r) { return c360Chip(r.stage); } },
				{ key: "deal_value", label: tx("القيمة"), raw: function (r) { return c360Money(r.deal_value); } },
				{ key: "expected_closing_date", label: tx("الإغلاق المتوقع") },
			], "CRM Opportunity") +
			c360Table(tx("العملاء المحتملون"), "user-plus", "#d97706", d.leads, [
				{ key: "name", label: tx("العميل المحتمل") },
				{ key: "lead_status", label: tx("الحالة"), raw: function (r) { return c360Chip(r.lead_status); } },
				{ key: "lead_source", label: tx("المصدر") },
				{ key: "expected_deal_value", label: tx("القيمة المتوقعة"), raw: function (r) { return c360Money(r.expected_deal_value); } },
			], "CRM Lead") +
			"</div></div>";

		// activity: interactions + follow ups + cases + feedback
		var acts = (d.interactions || []).map(function (r) { return { kind: "interaction", r: r, dt: r.interaction_date }; })
			.concat((d.follow_ups || []).map(function (r) { return { kind: "followup", r: r, dt: r.due_date }; }));
		acts.sort(function (a, b) { return String(b.dt || "").localeCompare(String(a.dt || "")); });
		var actHtml = '<div class="aws-cc-card"><div class="aws-timeline">';
		if (!acts.length) actHtml += '<div class="aws-empty" style="border:none">' + esc(tx("لا توجد بيانات")) + "</div>";
		acts.slice(0, 20).forEach(function (a) {
			var k = KIND_TX[a.kind] || KIND_TX.interaction;
			var r = a.r;
			var title = a.kind === "interaction" ? (r.subject || r.channel) : (r.subject || r.follow_up_type);
			var sub = a.kind === "interaction"
				? [channelText(r.channel), r.direction ? statusText(r.direction) : "", fmtDate(a.dt)].filter(Boolean).join(" · ")
				: [channelText(r.follow_up_type), statusText(r.status), fmtDate(a.dt)].filter(Boolean).join(" · ");
			actHtml += '<div class="aws-tl-item" data-kind="' + a.kind + '" data-name="' + esc(r.name) + '" data-dt="' + esc(a.kind === "interaction" ? "CRM Interaction Log" : "Customer Follow Up") + '">' +
				'<span class="tl-kind">' + esc(L(k.ar, k.en)) + "</span><b>" + esc(title || "—") + "</b><div class=\"tl-meta\">" + esc(sub) + "</div></div>";
		});
		actHtml += "</div></div>";

		var casesFb = '<div class="aws-cc-grid2">' +
			c360Table(tx("حالات الخدمة"), "ticket", "#dc2626", d.cases, [
				{ key: "name", label: tx("الحالة") },
				{ key: "title", label: tx("العنوان") },
				{ key: "priority", label: tx("الأولوية"), raw: function (r) { return c360Chip(r.priority); } },
				{ key: "status", label: tx("الحالة"), raw: function (r) { return c360Chip(r.status); } },
			], "CRM Case Ticket") +
			c360Table(tx("تقييمات العميل"), "star-half-o", "#d97706", d.feedback, [
				{ key: "name", label: "#" },
				{ key: "rating", label: tx("التقييم"), raw: function (r) { return "★ " + esc(r.rating || "—"); } },
				{ key: "channel", label: tx("القناة") },
				{ key: "feedback_date", label: tx("التاريخ") },
				{ key: "status", label: tx("الحالة"), raw: function (r) { return c360Chip(r.status); } },
			], "Customer Feedback") +
			"</div>";

		html += '<div class="aws-cc-section"><h4 class="aws-cc-secttl"><i class="fa fa-clock-o"></i> ' + esc(tx("سجل النشاط والمتابعات")) + '</h4><div class="aws-cc-grid2">' + actHtml + casesFb + "</div></div>";

		if (d.files && d.files.length) {
			var fh = '<div class="aws-cc-section"><h4 class="aws-cc-secttl"><i class="fa fa-paperclip"></i> ' + esc(tx("المرفقات")) + '</h4><div class="aws-cc-card" style="display:flex;gap:8px;flex-wrap:wrap">';
			d.files.forEach(function (f) {
				fh += '<a class="btn btn-xs btn-default" target="_blank" href="' + esc(f.file_url) + '"><i class="fa fa-file"></i> ' + esc(f.file_name || f.name) + "</a>";
			});
			html += fh + "</div></div>";
		}
		if (!(d.opportunities || []).length && !(d.interactions || []).length && !(docs.invoices || []).length) {
			html += '<div class="aws-cc-card aws-empty">' + esc(L("لا توجد بيانات نشاط مسجلة لهذا العميل بعد.", "No activity recorded for this customer yet.")) + "</div>";
		}
		html += "</div>";
		$("#c360-body").html(html);

		$("#c360-body").find(".aws-c360-row").on("click", function () {
			var dt = $(this).attr("data-dt"), nm = $(this).attr("data-name");
			if (dt && nm) openDoc(dt, nm);
		});
		$("#c360-body").find(".aws-tl-item").on("click", function () {
			var dt = $(this).attr("data-dt"), nm = $(this).attr("data-name");
			if (dt && nm) openDoc(dt, nm);
		});
		$("#c360-body").find(".aws-c360-cust").on("click", function (e) {
			e.stopPropagation();
			var cust = $(this).attr("data-name");
			callAPI("frappe.client.get", { doctype: "Customer", name: cust })
				.then(function () { frappe.set_route("Form", "Customer", cust); });
		});
		$("#c360-body").find(".aws-c360-party").on("click", function (e) {
			e.stopPropagation();
			frappe.set_route("Form", "Party", $(this).attr("data-name"));
		});
	}

	showSection("dashboard");
};
