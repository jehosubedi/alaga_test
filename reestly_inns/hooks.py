app_name = "reestly_inns"
app_title = "Reestly Inns"
app_publisher = "Vaultera Labs Technology Corporation"
app_description = "Reestly Hoteliers and Inns "
app_email = "jbsubedi@vaulteralabs.com"
app_license = "mit"

# Apps
# ------------------

required_apps = []

# Each item in the list will be shown as an app in the apps page
add_to_apps_screen = [
	{
		"name": "reestly_inns",
		"logo": "/assets/reestly_inns/logo.png",
		"title": "Reestly Inns",
		"route": "/reestly_inns",
		# "has_permission": "reestly_inns.api.permission.has_app_permission"
	}
]

# Includes in <head>
# ------------------

# include js, css files in header of desk.html
# app_include_css = "/assets/reestly_inns/css/reestly_inns.css"
# app_include_js = "/assets/reestly_inns/js/reestly_inns.js"

# include js, css files in header of web template
# web_include_css = "/assets/reestly_inns/css/reestly_inns.css"
# web_include_js = "/assets/reestly_inns/js/reestly_inns.js"

# include custom scss in every website theme (without file extension ".scss")
# website_theme_scss = "reestly_inns/public/scss/website"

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
# app_include_icons = "reestly_inns/public/icons.svg"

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
# (doctypes under this app's module are synced via the `after_migrate` hook
#  in reestly_inns/reestly_inns/install.py)

# Jinja
# ----------

# add methods and filters to jinja environment
# jinja = {
# 	"methods": "reestly_inns.utils.jinja_methods",
# 	"filters": "reestly_inns.utils.jinja_filters"
# }

# Installation
# ------------

# before_install = "reestly_inns.install.before_install"
after_install = "reestly_inns.reestly_inns.install.after_install"
after_migrate = "reestly_inns.reestly_inns.install.after_migrate"

# Uninstallation
# ------------

# before_uninstall = "reestly_inns.uninstall.before_uninstall"
# after_uninstall = "reestly_inns.uninstall.after_uninstall"

# Integration Setup
# ------------------
# To set up dependencies/integrations with other apps
# Name of the app being installed is passed as an argument

# before_app_install = "reestly_inns.utils.before_app_install"
# after_app_install = "reestly_inns.utils.after_app_install"

# Integration Cleanup
# -------------------
# To clean up dependencies/integrations with other apps
# Name of the app being uninstalled is passed as an argument

# before_app_uninstall = "reestly_inns.utils.before_app_uninstall"
# after_app_uninstall = "reestly_inns.utils.after_app_uninstall"

# Build
# ------------------
# To hook into the build process

# after_build = "reestly_inns.build.after_build"

# Desk Notifications
# ------------------
# See frappe.core.notifications.get_notification_config

# notification_config = "reestly_inns.notifications.get_notification_config"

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

doc_events = {
	"Guard": {
		"on_update": "reestly_inns.reestly_inns.billing_service.refresh_billing_ui",
	},
	"Guard Contract": {
		"on_update": "reestly_inns.reestly_inns.billing_service.refresh_billing_ui",
	},
	"Discipline Case": {
		"on_update": "reestly_inns.reestly_inns.billing_service.refresh_billing_ui",
	},
	"Compliance Document": {
		"on_update": "reestly_inns.reestly_inns.billing_service.refresh_billing_ui",
	},
	"Guard Rate Card": {
		"on_update": "reestly_inns.reestly_inns.billing_service.refresh_billing_ui",
	},
}

# Scheduled Tasks
# ---------------

scheduler_events = {
	"daily": [
		"reestly_inns.reestly_inns.billing_service.run_daily_alerts"
	],
}

# Testing
# -------

# before_tests = "reestly_inns.install.before_tests"

# Extend DocType Class
# ------------------------------
#
# Specify custom mixins to extend the standard doctype controller.
# extend_doctype_class = {
# 	"Task": "reestly_inns.custom.task.CustomTaskMixin"
# }

# Overriding Methods
# ------------------------------
#
# override_whitelisted_methods = {
# 	"frappe.desk.doctype.event.event.get_events": "reestly_inns.event.get_events"
# }
#
# each overriding function accepts a `data` argument;
# generated from the base implementation of the doctype dashboard,
# along with any modifications made in other Frappe apps
# override_doctype_dashboards = {
# 	"Task": "reestly_inns.task.get_dashboard_data"
# }

# exempt linked doctypes from being automatically cancelled
#
# auto_cancel_exempted_doctypes = ["Auto Repeat"]

# Ignore links to specified DocTypes when deleting documents
# -----------------------------------------------------------

# ignore_links_on_delete = ["Communication", "ToDo"]

# Request Events
# ----------------
# before_request = ["reestly_inns.utils.before_request"]
# after_request = ["reestly_inns.utils.after_request"]

# Job Events
# ----------
# before_job = ["reestly_inns.utils.before_job"]
# after_job = ["reestly_inns.utils.after_job"]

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
# 	"reestly_inns.auth.validate"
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


website_route_rules = [{'from_route': '/reestlyinns/<path:app_path>', 'to_route': 'reestlyinns'},]