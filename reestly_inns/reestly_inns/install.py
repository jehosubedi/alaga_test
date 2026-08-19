import frappe


def after_install():
	create_roles()
	create_settings()


def after_migrate():
	from frappe.modules.import_file import import_file_by_path

	import glob
	import os

	base = os.path.dirname(frappe.get_module("reestly_inns.reestly_inns").__file__)
	for f in sorted(glob.glob(f"{base}/doctype/*/*.json")):
		import_file_by_path(f, ignore_version=True)
	create_roles()
	create_settings()


def create_roles():
	for role in ("HR", "Finance", "Operations"):
		if not frappe.db.exists("Role", role):
			frappe.get_doc({"doctype": "Role", "role_name": role, "desk_access": 1}).insert(ignore_permissions=True)


def create_settings():
	if not frappe.db.exists("Security Billing Settings"):
		frappe.get_doc({"doctype": "Security Billing Settings"}).insert(ignore_permissions=True)