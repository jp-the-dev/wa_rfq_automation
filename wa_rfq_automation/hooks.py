app_name = "wa_rfq_automation"
app_title = "WA RFQ Automation"
app_publisher = "Jaypal"
app_description = "Automated WhatsApp RFQ to ERPNext Draft Quotation"
app_email = "jaypal@example.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "wa_rfq_automation",
# 		"logo": "/assets/wa_rfq_automation/logo.png",
# 		"title": "WA RFQ Automation",
# 		"route": "/wa_rfq_automation",
# 		"has_permission": "wa_rfq_automation.api.permission.has_app_permission",
# 	}
# ]

# The dock, the rail down the left of the desk, is a document rather than a hook. Author it in
# Manage Dock on a developer-mode site and press Export to App, and it is written to
# `wa_rfq_automation/dock/wa_rfq_automation/wa_rfq_automation.json` for git to carry. An app that ships none has no
# rail: its sidebar gets a switcher in the header instead.
#
# A companion app, one that extends a host app rather than standing on its own, says so with
# `mount_on` on that same record, and its entries are appended to the host's rail. Mounting keeps
# the companion off the apps screen, so it takes precedence over any add_to_apps_screen above.

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/wa_rfq_automation/css/wa_rfq_automation.css"
# app_include_js = "/assets/wa_rfq_automation/js/wa_rfq_automation.js"

# include js, css files in header of web template
# web_include_css = "/assets/wa_rfq_automation/css/wa_rfq_automation.css"
# web_include_js = "/assets/wa_rfq_automation/js/wa_rfq_automation.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "wa_rfq_automation/public/scss/website"

# include js, css files in header of web form
# webform_include_js = {"doctype": "public/js/doctype.js"}
# webform_include_css = {"doctype": "public/css/doctype.css"}

# include js in page
# page_js = {"page" : "public/js/file.js"}

# include js in doctype views
# doctype_js = {"doctype" : "public/js/doctype.js"}
# doctype_list_js = {"doctype" : "public/js/doctype_list.js"}
# doctype_kanban_js = {"doctype" : "public/js/doctype_kanban.js"}
# doctype_tree_js = {"doctype" : "public/js/doctype_tree.js"}
# doctype_calendar_js = {"doctype" : "public/js/doctype_calendar.js"}

# Svg Icons
# ------------------
# include app icons in desk
# app_include_icons = "wa_rfq_automation/public/icons.svg"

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

# automatically load and sync documents of this doctype from downstream apps
# importable_doctypes = [doctype_1]

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "wa_rfq_automation.utils.jinja_methods",
# 	"filters": "wa_rfq_automation.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "wa_rfq_automation.install.before_install"
# after_install = "wa_rfq_automation.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "wa_rfq_automation.uninstall.before_uninstall"
# after_uninstall = "wa_rfq_automation.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "wa_rfq_automation.utils.before_app_install"
# after_app_install = "wa_rfq_automation.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "wa_rfq_automation.utils.before_app_uninstall"
# after_app_uninstall = "wa_rfq_automation.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "wa_rfq_automation.build.after_build"

# To hook into the build process of other apps
# The list of apps being built is passed as an argument

# after_app_build = "wa_rfq_automation.build.after_app_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "wa_rfq_automation.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["wa_rfq_automation.search.awesomebar_results"]

# Permissions
# -----------
# Permissions evaluated in scripted ways

# permission_query_conditions = {
# 	"Event": "frappe.desk.doctype.event.event.get_permission_query_conditions",
# }
#
# has_permission = {
# 	"Event": "frappe.desk.doctype.event.event.has_permission",
# }

# Document Events
# ---------------
# Hook on document methods and events

# doc_events = {
# 	"*": {
# 		"on_update": "method",
# 		"on_cancel": "method",
# 		"on_trash": "method"
# 	}
# }

# Scheduled Tasks
# ---------------

# scheduler_events = {
# 	"all": [
# 		"wa_rfq_automation.tasks.all"
# 	],
# 	"daily": [
# 		"wa_rfq_automation.tasks.daily"
# 	],
# 	"hourly": [
# 		"wa_rfq_automation.tasks.hourly"
# 	],
# 	"weekly": [
# 		"wa_rfq_automation.tasks.weekly"
# 	],
# 	"monthly": [
# 		"wa_rfq_automation.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "wa_rfq_automation.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "wa_rfq_automation.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "wa_rfq_automation.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "wa_rfq_automation.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["wa_rfq_automation.utils.before_request"]
# after_request = ["wa_rfq_automation.utils.after_request"]

# Job Events
# ----------
# before_job = ["wa_rfq_automation.utils.before_job"]
# after_job = ["wa_rfq_automation.utils.after_job"]

# User Data Protection
# --------------------

# user_data_fields = [
# 	{
# 		"doctype": "{doctype_1}",
# 		"filter_by": "{filter_by}",
# 		"redact_fields": ["{field_1}", "{field_2}"],
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_2}",
# 		"filter_by": "{filter_by}",
# 		"partial": 1,
# 	},
# 	{
# 		"doctype": "{doctype_3}",
# 		"strict": False,
# 	},
# 	{
# 		"doctype": "{doctype_4}"
# 	}
# ]

# Authentication and authorization
# --------------------------------

# auth_hooks = [
# 	"wa_rfq_automation.auth.validate"
# ]

# on_social_login = "wa_rfq_automation.auth.on_social_login"

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []



# Automated WhatsApp RFQ hooks
# ----------------------------

after_install = "wa_rfq_automation.setup.setup_rfq_automation"
after_migrate = "wa_rfq_automation.setup.setup_rfq_automation"

doc_events = {
	"WhatsApp Message": {
		"after_insert": "wa_rfq_automation.whatsapp.debounce.on_incoming_message",
	}
}

scheduler_events = {
	"cron": {
		"* * * * *": [
			"wa_rfq_automation.whatsapp.debounce.flush_ready_batches",
		]
	}
}

flow_tools = [
	"wa_rfq_automation.flow.tools.match_erpnext_items",
]

fixtures = [
	{
		"dt": "Custom Field",
		"filters": [
			[
				"name",
				"in",
				[
					"WhatsApp Message-custom_rfq_processed",
					"Quotation-custom_whatsapp_number",
					"Quotation-custom_raw_rfq_text",
					"Quotation-custom_whatsapp_sent",
					"Quotation-custom_rfq_batch",
				],
			]
		],
	}
]
