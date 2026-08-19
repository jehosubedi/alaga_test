import { useFrappeGetCall } from 'frappe-react-sdk'
import { PageHeader, StatCard, StatusBadge, Loader, ErrorState } from '../components/ui'

type DashboardData = {
	counts: Record<string, number>
	non_deployable_count: number
	billable_count: number
	billable_monthly_revenue: number
	revenue_at_risk: number
	pending_review_items: number
	excluded: { guard: string; status: string; reason: string; monthly_rate: number }[]
	alerts: {
		expiring_contracts: { contract: string; guard: string; client: string; end_date: string; renewal_status: string }[]
		pending_discipline: { name: string; guard: string; case_type: string; status: string }[]
	}
}

export default function Dashboard() {
	const { data, error, isLoading } = useFrappeGetCall<DashboardData>(
		'reestly_inns.reestly_inns.billing_service.get_dashboard_data'
	)

	if (isLoading) return <Loader />
	if (error) return <ErrorState error={error} />

	const d = data!
	const deployable = d.counts['Deployable'] || 0

	return (
		<div className="page">
			<PageHeader
				title="Security Billing Dashboard"
				subtitle="Live deployable vs. non-deployable guard counts and billing impact"
			/>

			<div className="stat-grid">
				<StatCard label="Total Guards" value={d.counts.total} />
				<StatCard label="Deployable" value={deployable} tone="ok" />
				<StatCard label="Non-Deployable" value={d.non_deployable_count} tone="bad" />
				<StatCard label="Billable" value={d.billable_count} tone="ok" />
				<StatCard label="Monthly Billable Revenue" value={`$${d.billable_monthly_revenue.toLocaleString()}`} tone="ok" />
				<StatCard label="Revenue at Risk" value={`$${d.revenue_at_risk.toLocaleString()}`} tone="warn" />
				<StatCard label="Pending Review" value={d.pending_review_items} tone="warn" />
			</div>

			<div className="grid-2">
				<section className="card">
					<h2>Excluded from Billing</h2>
					{d.excluded.length === 0 ? (
						<p className="muted">All guards are billable.</p>
					) : (
						<table className="table">
							<thead>
								<tr>
									<th>Guard</th>
									<th>Status</th>
									<th>Reason</th>
									<th>Monthly</th>
								</tr>
							</thead>
							<tbody>
								{d.excluded.map((e, i) => (
									<tr key={i}>
										<td>{e.guard}</td>
										<td>
											<StatusBadge status={e.status} />
										</td>
										<td className="muted">{e.reason}</td>
										<td>${e.monthly_rate.toLocaleString()}</td>
									</tr>
								))}
							</tbody>
						</table>
					)}
				</section>

				<section className="card">
					<h2>Alerts</h2>
					<div className="alert-list">
						<div className="alert-group">
							<h3>Expiring Contracts ({d.alerts.expiring_contracts.length})</h3>
							{d.alerts.expiring_contracts.map((a, i) => (
								<div key={i} className="alert warn">
									<strong>{a.guard}</strong> — {a.renewal_status} · expires {a.end_date}
								</div>
							))}
						</div>
						<div className="alert-group">
							<h3>Disciplinary Review ({d.alerts.pending_discipline.length})</h3>
							{d.alerts.pending_discipline.map((a, i) => (
								<div key={i} className="alert warn">
									<strong>{a.guard}</strong> — {a.case_type} · {a.status}
								</div>
							))}
						</div>
					</div>
				</section>
			</div>
		</div>
	)
}
