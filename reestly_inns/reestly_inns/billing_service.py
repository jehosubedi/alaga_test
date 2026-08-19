from datetime import date, timedelta

import frappe
from frappe.utils import today

RENEWAL_STATUSES_OK = {"Active", "Renewal Confirmed"}
NON_DEPLOYABLE_STATUSES = {"Under Notice", "Awaiting Reassignment", "Renewal Packets Required"}
FREQUENCY_HOURS = {"Daily": 8, "Weekly": 40}


def get_settings():
	return frappe.get_cached_doc("Security Billing Settings")


def get_active_contract(guard, client):
	contracts = frappe.get_all(
		"Guard Contract",
		filters={"guard": guard, "client": client, "docstatus": 0},
		fields=["name", "end_date", "renewal_status"],
		order_by="end_date desc",
	)
	return contracts[0] if contracts else None


def is_contract_billable(contract, period_end, renewal_window_days):
	if not contract or not contract.end_date:
		return False, "No active contract"
	period_end = frappe.utils.getdate(period_end)
	end_date = frappe.utils.getdate(contract.end_date)
	if end_date < period_end:
		return False, "Contract expired before period end"
	window_end = date.today() + timedelta(days=renewal_window_days)
	in_window = end_date <= window_end
	if contract.renewal_status == "Renewal Confirmed":
		return True, None
	if contract.renewal_status == "Active" and not in_window:
		return True, None
	return False, "Contract expiring or not confirmed for renewal"


def get_discipline_flag(guard):
	cases = frappe.get_all(
		"Discipline Case",
		filters={"guard": guard, "docstatus": 0},
		fields=["name", "status", "case_type"],
	)
	for case in cases:
		if case.status == "Pending":
			return True, f"Pending disciplinary case: {case.name}"
		if case.status == "Active Restriction":
			return True, f"Active restriction: {case.name}"
	return False, None


def is_guard_billable(guard_doc, contract, period_end, renewal_window_days):
	"""Returns (billable, flag_for_review, reason)."""
	flag_for_review = False
	reason = None

	if not guard_doc.active:
		return False, flag_for_review, "Inactive guard"
	if guard_doc.status in NON_DEPLOYABLE_STATUSES:
		return False, flag_for_review, f"Non-deployable ({guard_doc.status})"

	contract_ok, contract_reason = is_contract_billable(contract, period_end, renewal_window_days)
	if not contract_ok:
		return False, flag_for_review, contract_reason

	disc_flag, disc_reason = get_discipline_flag(guard_doc.name)
	if disc_flag:
		flag_for_review = True
		if disc_reason and disc_reason.startswith("Active restriction"):
			return False, flag_for_review, disc_reason
		return True, flag_for_review, disc_reason

	return True, flag_for_review, reason


def calculate_line(rate_card, guard_shift, overtime_hours=0):
	"""Compute base, shift premium, overtime and total for one guard line."""
	freq = rate_card.billing_frequency
	base = rate_card.get(f"{freq.lower()}_rate") or 0

	premium = 0.0
	if guard_shift in ("Night", "Rotating") and rate_card.shift_differential:
		premium = round(base * (rate_card.shift_differential / 100), 2)

	overtime_amount = 0.0
	if overtime_hours and base:
		settings = get_settings()
		hours_per = FREQUENCY_HOURS.get(freq) or settings.standard_hours_per_month
		hourly = base / hours_per if hours_per else 0
		overtime_amount = round(overtime_hours * hourly * (rate_card.overtime_multiplier or 1), 2)

	total = round(base + premium + overtime_amount, 2)
	return base, premium, overtime_amount, total


@frappe.whitelist()
def generate_invoices(period_start=None, period_end=None, client=None, overtime_hours=None):
	"""Create a Guard Invoice per client for the period. Overtime hours is an
	optional {rate_card: hours} dict. Auto-excludes non-billable guards."""
	period_start = period_start or frappe.utils.getdate(frappe.form_dict.get("period_start"))
	period_end = period_end or frappe.utils.getdate(frappe.form_dict.get("period_end"))
	if not period_start or not period_end:
		frappe.throw("period_start and period_end are required")
	overtime_hours = overtime_hours or {}

	settings = get_settings()
	client_filters = {"active": 1}
	if client:
		client_filters["name"] = client

	invoices = []
	for client_doc in frappe.get_all("Security Client", filters=client_filters, fields=["name", "currency"]):
		rate_cards = frappe.get_all(
			"Guard Rate Card",
			filters={"client": client_doc.name, "active": 1},
			fields=["name", "guard", "billing_frequency", "daily_rate", "weekly_rate", "monthly_rate", "shift_differential", "overtime_multiplier"],
		)
		if not rate_cards:
			continue

		items = []
		flagged = False
		for rc in rate_cards:
			guard_doc = frappe.get_doc("Guard", rc.guard)
			contract = get_active_contract(guard_doc.name, client_doc.name)
			billable, flag, _reason = is_guard_billable(
				guard_doc, contract, period_end, settings.renewal_window_days
			)
			if not billable:
				continue
			base, premium, ot_amount, total = calculate_line(
				rc, guard_doc.shift, overtime_hours.get(rc.name, 0)
			)
			flagged = flagged or flag
			items.append(
				{
					"guard": guard_doc.name,
					"client": client_doc.name,
					"rate_card": rc.name,
					"billing_frequency": rc.billing_frequency,
					"base_amount": base,
					"shift_premium": premium,
					"overtime_hours": overtime_hours.get(rc.name, 0),
					"overtime_amount": ot_amount,
					"flagged_review": flag,
					"total": total,
				}
			)

		if not items:
			continue

		invoice = frappe.get_doc(
			{
				"doctype": "Guard Invoice",
				"client": client_doc.name,
				"currency": client_doc.currency,
				"period_start": period_start,
				"period_end": period_end,
				"status": "Pending Review" if flagged else "Draft",
				"items": items,
			}
		).insert(ignore_permissions=True)
		invoices.append(invoice.name)

	frappe.db.commit()
	return {"invoices": invoices}


@frappe.whitelist()
def get_dashboard_data():
	settings = get_settings()
	guards = frappe.get_all("Guard", filters={"active": 1}, fields=["name", "status", "shift"])
	counts = {"total": len(guards), "Deployable": 0, "Under Notice": 0, "Awaiting Reassignment": 0, "Renewal Packets Required": 0}
	for g in guards:
		counts[g.status] = counts.get(g.status, 0) + 1

	period_end = frappe.utils.getdate(today())
	billable_count = 0
	billable_monthly = 0.0
	excluded = []
	for g in guards:
		rate_cards = frappe.get_all(
			"Guard Rate Card",
			filters={"guard": g.name, "active": 1},
			fields=["name", "monthly_rate", "client"],
		)
		monthly = sum(rc.monthly_rate or 0 for rc in rate_cards)
		if not monthly:
			continue
		contracts = frappe.get_all(
			"Guard Contract",
			filters={"guard": g.name, "docstatus": 0},
			fields=["name", "end_date", "renewal_status", "client"],
		)
		contract = contracts[0] if contracts else None
		guard_doc = frappe.get_doc("Guard", g.name)
		billable, _flag, reason = is_guard_billable(guard_doc, contract, period_end, settings.renewal_window_days)
		if billable:
			billable_count += 1
			billable_monthly += monthly
		else:
			excluded.append({"guard": g.name, "status": g.status, "reason": reason, "monthly_rate": monthly})

	review_items = frappe.get_all(
		"Guard Invoice Item", filters={"flagged_review": 1}, fields=["guard", "parent"]
	)
	alerts = get_alerts(period_end)

	return {
		"counts": counts,
		"non_deployable_count": counts["Under Notice"] + counts["Awaiting Reassignment"] + counts["Renewal Packets Required"],
		"billable_count": billable_count,
		"billable_monthly_revenue": round(billable_monthly, 2),
		"revenue_at_risk": round(sum(e["monthly_rate"] for e in excluded), 2),
		"excluded": excluded,
		"pending_review_items": len(review_items),
		"alerts": alerts,
	}


@frappe.whitelist()
def get_alerts(period_end=None):
	settings = get_settings()
	period_end = period_end or frappe.utils.getdate(today())
	window_end = period_end + timedelta(days=settings.renewal_window_days)

	expiring = frappe.get_all(
		"Guard Contract",
		filters={"docstatus": 0, "end_date": ["<=", window_end], "end_date": [">=", period_end]},
		fields=["name", "guard", "client", "end_date", "renewal_status"],
	)
	expiring_alerts = []
	for c in expiring:
		if c.renewal_status not in RENEWAL_STATUSES_OK:
			expiring_alerts.append(
				{"contract": c.name, "guard": c.guard, "client": c.client, "end_date": str(c.end_date), "renewal_status": c.renewal_status}
			)

	pending_cases = frappe.get_all(
		"Discipline Case",
		filters={"docstatus": 0, "status": ["in", ["Pending", "Active Restriction"]]},
		fields=["name", "guard", "case_type", "status"],
	)
	return {
		"expiring_contracts": expiring_alerts,
		"pending_discipline": pending_cases,
	}


@frappe.whitelist()
def run_daily_alerts():
	"""Scheduler entrypoint: raise ToDos for expiring contracts and pending discipline cases."""
	alerts = get_alerts()
	for c in alerts["expiring_contracts"]:
		create_todo(
			"Contract renewal required",
			f"Guard {c['guard']} contract {c['contract']} expires {c['end_date']} ({c['renewal_status']}). Billing paused until renewal is confirmed.",
			"HR",
		)
	for c in alerts["pending_discipline"]:
		create_todo(
			"Disciplinary review required",
			f"Guard {c['guard']} has a {c['status'].lower()} case ({c['name']}). Review before invoicing.",
			"HR",
		)
	return {"todos_created": len(alerts["expiring_contracts"]) + len(alerts["pending_discipline"])}


def create_todo(subject, description, role):
	todo = frappe.get_doc(
		{
			"doctype": "ToDo",
			"status": "Open",
			"subject": subject,
			"description": description,
			"reference_type": "Guard",
			"assigned_by": "Administrator",
			"allocated_to": frappe.get_all("User", filters={"role": role, "enabled": 1}, limit=1, pluck="name") or ["Administrator"],
		}
	)
	todo.insert(ignore_permissions=True)


def refresh_billing_ui(doc=None, method=None):
	frappe.publish_realtime("billing_data_changed")


@frappe.whitelist()
def seed_demo_data():
	"""Sample data for demo/testing: 2 clients, 6 guards, contracts, discipline, rate cards."""
	clear_demo_data()

	client_a = frappe.get_doc({"doctype": "Security Client", "client_name": "Acme Mall", "currency": "USD"}).insert(ignore_permissions=True)
	client_b = frappe.get_doc({"doctype": "Security Client", "client_name": "Riverside Hotel", "currency": "USD"}).insert(ignore_permissions=True)

	guard_specs = [
		("G-001", "Juan Dela Cruz", "Deployable", "Night"),
		("G-002", "Maria Santos", "Deployable", "Day"),
		("G-003", "Pedro Reyes", "Under Notice", "Day"),
		("G-004", "Ana Lim", "Awaiting Reassignment", "Rotating"),
		("G-005", "Carlo Bautista", "Deployable", "Night"),
		("G-006", "Liza Ramos", "Renewal Packets Required", "Day"),
	]
	guard_names = {}
	for emp_id, name, status, shift in guard_specs:
		g = frappe.get_doc({"doctype": "Guard", "employee_id": emp_id, "full_name": name, "status": status, "shift": shift}).insert(ignore_permissions=True)
		guard_names[emp_id] = g.name

	start = frappe.utils.getdate("2026-01-01")
	end = frappe.utils.getdate("2026-12-31")
	frappe.get_doc({
		"doctype": "Guard Contract",
		"guard": guard_names["G-001"], "client": client_a.name, "start_date": start, "end_date": end, "renewal_status": "Active",
	}).insert(ignore_permissions=True)
	frappe.get_doc({
		"doctype": "Guard Contract",
		"guard": guard_names["G-002"], "client": client_a.name, "start_date": start, "end_date": end, "renewal_status": "Active",
	}).insert(ignore_permissions=True)
	frappe.get_doc({
		"doctype": "Guard Contract",
		"guard": guard_names["G-003"], "client": client_a.name, "start_date": start, "end_date": end, "renewal_status": "Active",
	}).insert(ignore_permissions=True)
	frappe.get_doc({
		"doctype": "Guard Contract",
		"guard": guard_names["G-004"], "client": client_a.name, "start_date": start, "end_date": end, "renewal_status": "Active",
	}).insert(ignore_permissions=True)
	frappe.get_doc({
		"doctype": "Guard Contract",
		"guard": guard_names["G-005"], "client": client_b.name, "start_date": start, "end_date": frappe.utils.getdate("2026-08-25"), "renewal_status": "Expiring",
	}).insert(ignore_permissions=True)
	frappe.get_doc({
		"doctype": "Guard Contract",
		"guard": guard_names["G-006"], "client": client_b.name, "start_date": start, "end_date": end, "renewal_status": "Renewal Packets Required",
	}).insert(ignore_permissions=True)

	frappe.get_doc({
		"doctype": "Discipline Case",
		"guard": guard_names["G-002"], "case_type": "Notice to Explain", "status": "Pending",
		"notes": "Awaiting explanation for lateness incident.",
	}).insert(ignore_permissions=True)

	frappe.get_doc({
		"doctype": "Guard Rate Card",
		"guard": guard_names["G-001"], "client": client_a.name, "billing_frequency": "Monthly",
		"monthly_rate": 36000, "shift_differential": 15, "overtime_multiplier": 1.5,
	}).insert(ignore_permissions=True)
	frappe.get_doc({
		"doctype": "Guard Rate Card",
		"guard": guard_names["G-002"], "client": client_a.name, "billing_frequency": "Monthly",
		"monthly_rate": 32000, "shift_differential": 0, "overtime_multiplier": 1.5,
	}).insert(ignore_permissions=True)
	frappe.get_doc({
		"doctype": "Guard Rate Card",
		"guard": guard_names["G-003"], "client": client_a.name, "billing_frequency": "Monthly",
		"monthly_rate": 32000, "shift_differential": 0, "overtime_multiplier": 1.5,
	}).insert(ignore_permissions=True)
	frappe.get_doc({
		"doctype": "Guard Rate Card",
		"guard": guard_names["G-004"], "client": client_a.name, "billing_frequency": "Monthly",
		"monthly_rate": 30000, "shift_differential": 10, "overtime_multiplier": 1.5,
	}).insert(ignore_permissions=True)
	frappe.get_doc({
		"doctype": "Guard Rate Card",
		"guard": guard_names["G-005"], "client": client_b.name, "billing_frequency": "Monthly",
		"monthly_rate": 38000, "shift_differential": 15, "overtime_multiplier": 1.5,
	}).insert(ignore_permissions=True)
	frappe.get_doc({
		"doctype": "Guard Rate Card",
		"guard": guard_names["G-006"], "client": client_b.name, "billing_frequency": "Monthly",
		"monthly_rate": 30000, "shift_differential": 0, "overtime_multiplier": 1.5,
	}).insert(ignore_permissions=True)

	frappe.db.commit()
	return {"clients": [client_a.name, client_b.name], "guards": guard_names}


def clear_demo_data():
	for dt in ("Guard Invoice", "Guard Invoice Item", "Guard Rate Card", "Guard Contract", "Discipline Case", "Compliance Document", "Security Client", "Guard"):
		frappe.db.delete(dt)
	frappe.db.commit()