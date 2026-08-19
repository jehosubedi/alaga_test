import frappe
from frappe.tests import IntegrationTestCase
from reestly_inns.reestly_inns.billing_service import (
	calculate_line,
	is_guard_billable,
	get_active_contract,
)


class TestBilling(IntegrationTestCase):
	@classmethod
	def setUpClass(cls):
		super().setUpClass()
		cls.settings = frappe.get_doc("Security Billing Settings")
		cls.client = frappe.get_doc(
			{"doctype": "Security Client", "client_name": "Test Client", "currency": "USD"}
		).insert(ignore_permissions=True)

	def _make_guard(self, status, shift="Day", emp_id=None):
		import uuid

		return frappe.get_doc(
			{
				"doctype": "Guard",
				"employee_id": emp_id or uuid.uuid4().hex[:12],
				"full_name": f"Guard {status}",
				"status": status,
				"shift": shift,
			}
		).insert(ignore_permissions=True)

	def _make_contract(self, guard, end_date, renewal_status="Active", client=None):
		return frappe.get_doc(
			{
				"doctype": "Guard Contract",
				"guard": guard,
				"client": client or self.client.name,
				"start_date": "2026-01-01",
				"end_date": end_date,
				"renewal_status": renewal_status,
			}
		).insert(ignore_permissions=True)

	def test_deployable_active_billable(self):
		g = self._make_guard("Deployable")
		c = self._make_contract(g.name, "2026-12-31")
		ok, flag, reason = is_guard_billable(g, c, "2026-08-31", 30)
		self.assertTrue(ok)
		self.assertFalse(flag)

	def test_non_deployable_excluded(self):
		for status in ("Under Notice", "Awaiting Reassignment", "Renewal Packets Required"):
			g = self._make_guard(status)
			c = self._make_contract(g.name, "2026-12-31")
			ok, _, _ = is_guard_billable(g, c, "2026-08-31", 30)
			self.assertFalse(ok, f"{status} should not be billable")

	def test_expired_contract_excluded(self):
		g = self._make_guard("Deployable")
		c = self._make_contract(g.name, "2026-07-01")
		ok, _, _ = is_guard_billable(g, c, "2026-08-31", 30)
		self.assertFalse(ok)

	def test_expiring_within_window_paused(self):
		g = self._make_guard("Deployable")
		c = self._make_contract(g.name, "2026-09-10")  # within 30 days of today
		ok, _, reason = is_guard_billable(g, c, "2026-08-31", 30)
		self.assertFalse(ok)

	def test_renewal_confirmed_billable(self):
		g = self._make_guard("Deployable")
		c = self._make_contract(g.name, "2026-09-10", renewal_status="Renewal Confirmed")
		ok, _, _ = is_guard_billable(g, c, "2026-08-31", 30)
		self.assertTrue(ok)

	def test_pending_discipline_flags_review(self):
		g = self._make_guard("Deployable")
		c = self._make_contract(g.name, "2026-12-31")
		frappe.get_doc(
			{
				"doctype": "Discipline Case",
				"guard": g.name,
				"case_type": "Notice to Explain",
				"status": "Pending",
			}
		).insert(ignore_permissions=True)
		ok, flag, _ = is_guard_billable(g, c, "2026-08-31", 30)
		self.assertTrue(ok)
		self.assertTrue(flag)

	def test_active_restriction_excluded(self):
		g = self._make_guard("Deployable")
		c = self._make_contract(g.name, "2026-12-31")
		frappe.get_doc(
			{
				"doctype": "Discipline Case",
				"guard": g.name,
				"case_type": "Restriction",
				"status": "Active Restriction",
			}
		).insert(ignore_permissions=True)
		ok, _, _ = is_guard_billable(g, c, "2026-08-31", 30)
		self.assertFalse(ok)

	def test_rate_math_with_shift_and_overtime(self):
		rc = frappe.get_doc(
			{
				"doctype": "Guard Rate Card",
				"guard": self._make_guard("Deployable", "Night").name,
				"client": self.client.name,
				"billing_frequency": "Monthly",
				"monthly_rate": 36000,
				"shift_differential": 15,
				"overtime_multiplier": 1.5,
			}
		).insert(ignore_permissions=True)
		base, premium, ot, total = calculate_line(rc, "Night", overtime_hours=12)
		# 36000 + 5400 + (12 * 225 * 1.5 = 4050) = 45450
		self.assertEqual(base, 36000)
		self.assertEqual(premium, 5400)
		self.assertEqual(ot, 4050)
		self.assertEqual(total, 45450)