app_name = "omnexa_customer_core"
app_title = "ErpGenEx — Customer Core"
app_publisher = "ErpGenEx"
app_description = "Shared customer core services"
app_email = "dev@erpgenex.com"
app_license = "mit"

# Apps
# ------------------

required_apps = ["omnexa_core", "omnexa_accounting"]

# Each item in the list will be shown as an app in the apps page
add_to_apps_screen = [
	{
		"name": "omnexa_customer_core",
		"logo": "/assets/omnexa_customer_core/logo.png",
		"title": "CRM",
		"route": "/app/crm"
	}
]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/omnexa_customer_core/css/omnexa_customer_core.css"
app_include_js = [
	"/assets/omnexa_customer_core/js/party_master_links.js?v=20261210e",
]

# include js, css files in header of web template
# web_include_css = "/assets/omnexa_customer_core/css/omnexa_customer_core.css"
# web_include_js = "/assets/omnexa_customer_core/js/omnexa_customer_core.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "omnexa_customer_core/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "omnexa_customer_core/public/icons.svg"

# Home Pages
# ----------

# application home page (will override Website Settings)
# home_page = "login"

# website user home page (by Role)
# role_home_page = {
# 	"Role": "home_page"
# }

# Generators
# ----------

# automatically create page for each record of this doctype
# website_generators = ["Web Page"]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "omnexa_customer_core.utils.jinja_methods",
# 	"filters": "omnexa_customer_core.utils.jinja_filters"
# }

# Installation
# ------------

before_install = "omnexa_customer_core.install.enforce_supported_frappe_version"
before_migrate = "omnexa_customer_core.install.enforce_supported_frappe_version"
after_migrate = ["omnexa_customer_core.crm_automation.ensure_crm_pipeline_views"]

# Uninstallation
# ------------

# before_uninstall = "omnexa_customer_core.uninstall.before_uninstall"
# after_uninstall = "omnexa_customer_core.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "omnexa_customer_core.utils.before_app_install"
# after_app_install = "omnexa_customer_core.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "omnexa_customer_core.utils.before_app_uninstall"
# after_app_uninstall = "omnexa_customer_core.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "omnexa_customer_core.notifications.get_notification_config"

# Permissions
# -----------
# Permissions evaluated in scripted ways

permission_query_conditions = {
	"Customer Profile": "omnexa_customer_core.permissions.customer_profile_query_conditions",
	"CRM Lead": "omnexa_customer_core.permissions.crm_lead_query_conditions",
	"CRM Opportunity": "omnexa_customer_core.permissions.crm_opportunity_query_conditions",
	"CRM Interaction Log": "omnexa_customer_core.permissions.crm_interaction_log_query_conditions",
	"CRM Case Ticket": "omnexa_customer_core.permissions.crm_case_ticket_query_conditions",
	"CRM Campaign": "omnexa_customer_core.permissions.crm_campaign_query_conditions",
	"CRM Sales Team": "omnexa_customer_core.permissions.crm_sales_team_query_conditions",
	"CRM Sales Territory": "omnexa_customer_core.permissions.crm_sales_territory_query_conditions",
	"CRM Sales Target": "omnexa_customer_core.permissions.crm_sales_target_query_conditions",
	"CRM Commission Rule": "omnexa_customer_core.permissions.crm_commission_rule_query_conditions",
	"CRM Pipeline": "omnexa_customer_core.permissions.crm_pipeline_query_conditions",
	"CRM Pipeline Stage": "omnexa_customer_core.permissions.crm_pipeline_stage_query_conditions",
	"CRM Automation Rule": "omnexa_customer_core.permissions.crm_automation_rule_query_conditions",
	"CRM Automation Log": "omnexa_customer_core.permissions.crm_automation_log_query_conditions",
	"CRM Lead Score Rule": "omnexa_customer_core.permissions.crm_lead_score_rule_query_conditions"
	}

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
# }

# Document Events
# ---------------
# Hook on document methods and events

doc_events = {
	"Party": {
		"before_validate": "omnexa_core.omnexa_core.user_context.apply_client_org_defaults",
	},
	"Customer Profile": {
		"before_validate": "omnexa_customer_core.permissions.populate_company_branch_from_user_context",
		"validate": [
			"omnexa_customer_core.permissions.enforce_branch_access_for_doc",
			"omnexa_customer_core.party_api.sync_party_link"]
	},
	"Customer Follow Up": {
		"before_validate": "omnexa_customer_core.permissions.populate_company_branch_from_user_context",
		"validate": [
			"omnexa_customer_core.permissions.enforce_branch_access_for_doc",
			"omnexa_customer_core.party_api.sync_party_link"]
	},
	"Customer Feedback": {
		"before_validate": "omnexa_customer_core.permissions.populate_company_branch_from_user_context",
		"validate": [
			"omnexa_customer_core.permissions.enforce_branch_access_for_doc",
			"omnexa_customer_core.party_api.sync_party_link"],
		"after_insert": "omnexa_customer_core.crm_automation.on_feedback_created"},
	"CRM Lead": {
		"before_validate": "omnexa_customer_core.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_customer_core.permissions.enforce_branch_access_for_doc",
		"after_insert": "omnexa_customer_core.crm_automation.on_lead_created",
	},
	"CRM Opportunity": {
		"before_validate": "omnexa_customer_core.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_customer_core.permissions.enforce_branch_access_for_doc",
		"after_insert": "omnexa_customer_core.crm_automation.on_opportunity_created",
		"on_update": "omnexa_customer_core.crm_automation.on_opportunity_update",
	},
	"CRM Interaction Log": {
		"before_validate": "omnexa_customer_core.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_customer_core.permissions.enforce_branch_access_for_doc"
	},
	"CRM Case Ticket": {
		"before_validate": "omnexa_customer_core.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_customer_core.permissions.enforce_branch_access_for_doc",
		"after_insert": "omnexa_customer_core.crm_automation.on_case_created"},
	"CRM Campaign": {
		"before_validate": "omnexa_customer_core.permissions.populate_company_branch_from_user_context",
		"validate": "omnexa_customer_core.permissions.enforce_branch_access_for_doc"},
	# Universal Party registry — every new counterparty gets a Party envelope.
	"Customer": {"after_insert": "omnexa_customer_core.party_api.auto_party_envelope"},
	"Supplier": {"after_insert": "omnexa_customer_core.party_api.auto_party_envelope"},
	"Employee": {"after_insert": "omnexa_customer_core.party_api.auto_party_envelope"},
	"Healthcare Patient": {"after_insert": "omnexa_customer_core.party_api.auto_party_envelope"},
	"Education Student": {"after_insert": "omnexa_customer_core.party_api.auto_party_envelope"},
	"Nursery Student": {"after_insert": "omnexa_customer_core.party_api.auto_party_envelope"},
	"Company Partner": {"after_insert": "omnexa_customer_core.party_api.auto_party_envelope"},
	"Legal Client": {"after_insert": "omnexa_customer_core.party_api.auto_party_envelope"}
	}

# Scheduled Tasks
# ---------------

scheduler_events = {
	"daily": [
		"omnexa_customer_core.crm_automation.daily_followup_alerts",
	],
}

# Testing
# -------

# before_tests = "omnexa_customer_core.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "omnexa_customer_core.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "omnexa_customer_core.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
before_request = ["omnexa_customer_core.license_gate.before_request"]
# after_request = ["omnexa_customer_core.utils.after_request"]

# Job Events
# ----------
# before_job = ["omnexa_customer_core.utils.before_job"]
# after_job = ["omnexa_customer_core.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{}",
# 		"filter_by": "{}",
# 		"redact_fields": ["{}", "{}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{}",
# 		"filter_by": "{}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"omnexa_customer_core.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Fixtures
# ------------
fixtures = [
	{
		"dt": "Custom Field",
		"filters": [
			["name", "in", [
				"Sales Quotation-crm_opportunity",
				"Sales Order-crm_opportunity",
			]],
		],
	},
]

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []

