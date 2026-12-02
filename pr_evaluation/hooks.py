app_name = "pr_evaluation"
app_title = "PR Evaluation"
app_publisher = "PR Arabia"
app_description = "Role-based employee performance evaluation for managers"
app_email = "apps@wkksa.com"
app_license = "mit"

# Apps
# ------------------

# required_apps = []

# Each item in the list will be shown as an app in the apps page
# add_to_apps_screen = [
# 	{
# 		"name": "pr_evaluation",
# 		"logo": "/assets/pr_evaluation/logo.png",
# 		"title": "PR Evaluation",
# 		"route": "/pr_evaluation",
# 		"has_permission": "pr_evaluation.api.permission.has_app_permission"
# 	}
# ]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/pr_evaluation/css/pr_evaluation.css"
# app_include_js = "/assets/pr_evaluation/js/pr_evaluation.js"

# include js, css files in header of web template
# web_include_css = "/assets/pr_evaluation/css/pr_evaluation.css"
# web_include_js = "/assets/pr_evaluation/js/pr_evaluation.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "pr_evaluation/public/scss/website"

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
# app_include_icons = "pr_evaluation/public/icons.svg"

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
# 	"methods": "pr_evaluation.utils.jinja_methods",
# 	"filters": "pr_evaluation.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "pr_evaluation.install.before_install"
# after_install = "pr_evaluation.install.after_install"

# Uninstallation
# ------------

# before_uninstall = "pr_evaluation.uninstall.before_uninstall"
# after_uninstall = "pr_evaluation.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "pr_evaluation.utils.before_app_install"
# after_app_install = "pr_evaluation.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "pr_evaluation.utils.before_app_uninstall"
# after_app_uninstall = "pr_evaluation.utils.after_app_uninstall"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "pr_evaluation.notifications.get_notification_config"

# Awesome Bar
# -----------
# Extra search results: list of dicts with label, description, route, index.
# route: ["List", "ToDo"], "/desk/docs/some/page", or "https://example.com"
# awesomebar_search = ["pr_evaluation.search.awesomebar_results"]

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

# DocType Class
# ---------------
# Override standard doctype classes

# override_doctype_class = {
# 	"ToDo": "custom_app.overrides.CustomToDo"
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
# 		"pr_evaluation.tasks.all"
# 	],
# 	"daily": [
# 		"pr_evaluation.tasks.daily"
# 	],
# 	"hourly": [
# 		"pr_evaluation.tasks.hourly"
# 	],
# 	"weekly": [
# 		"pr_evaluation.tasks.weekly"
# 	],
# 	"monthly": [
# 		"pr_evaluation.tasks.monthly"
# 	],
# }

# Testing
# -------

# before_tests = "pr_evaluation.install.before_tests"

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "pr_evaluation.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "pr_evaluation.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["pr_evaluation.utils.before_request"]
# after_request = ["pr_evaluation.utils.after_request"]

# Job Events
# ----------
# before_job = ["pr_evaluation.utils.before_job"]
# after_job = ["pr_evaluation.utils.after_job"]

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
# 	"pr_evaluation.auth.validate"
# ]

# Automatically update python controller files with type annotations for this app.
# export_python_type_annotations = True

# default_log_clearing_doctypes = {
# 	"Logging DocType Name": 30  # days to retain logs
# }

# Translation
# ------------
# List of apps whose translatable strings should be excluded from this app's translations.
# ignore_translatable_strings_from = []


# ---------------------------------------------------------------- PR Evaluation
after_install = "pr_evaluation.setup.install.after_install"
app_include_css = "/assets/pr_evaluation/css/pr_evaluation.css"

permission_query_conditions = {
	"Employee Evaluation": "pr_evaluation.utils.evaluation_query_conditions",
	"Evaluation Cycle": "pr_evaluation.utils.cycle_query_conditions",
}

has_permission = {
	"Employee Evaluation": "pr_evaluation.utils.evaluation_has_permission",
	"Evaluation Cycle": "pr_evaluation.utils.cycle_has_permission",
}

add_to_apps_screen = [
	{
		"name": "pr_evaluation",
		"logo": "/assets/pr_evaluation/images/logo.svg",
		"title": "Evaluations",
		"route": "/evaluation",
	}
]

website_route_rules = [
	{"from_route": "/evaluation/<path:app_path>", "to_route": "evaluation"},
]
