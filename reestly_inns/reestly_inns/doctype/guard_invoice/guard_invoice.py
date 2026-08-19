import frappe
from frappe.model.document import Document


class GuardInvoice(Document):
	def validate(self):
		self.total = sum(item.total or 0 for item in self.items)

	def on_submit(self):
		self.set_status("Finalized")

	def on_cancel(self):
		self.set_status("Draft")

	def set_status(self, status):
		self.db_set("status", status)