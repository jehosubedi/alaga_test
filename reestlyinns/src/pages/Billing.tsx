import { useState } from 'react'
import { useFrappePostCall, useFrappeGetDocList } from 'frappe-react-sdk'
import { PageHeader, StatusBadge, Loader, ErrorState } from '../components/ui'

type Invoice = {
	name: string
	client: string
	currency: string
	period_start: string
	period_end: string
	status: string
	total: number
}

export default function Billing() {
	const [periodStart, setPeriodStart] = useState('2026-08-01')
	const [periodEnd, setPeriodEnd] = useState('2026-08-31')
	const { call, loading, result, error } = useFrappePostCall(
		'reestly_inns.reestly_inns.billing_service.generate_invoices'
	)
	const invoices = useFrappeGetDocList<Invoice>('Guard Invoice', {
		fields: ['name', 'client', 'currency', 'period_start', 'period_end', 'status', 'total'],
		order_by: 'creation desc',
		limit_page_length: 50,
	})

	const run = () => {
		call({ period_start: periodStart, period_end: periodEnd })
	}

	return (
		<div className="page">
			<PageHeader title="Billing" subtitle="Generate invoices for deployed guards (auto-excludes non-billable)" />

			<section className="card form-row">
				<label>
					Period Start
					<input type="date" value={periodStart} onChange={(e) => setPeriodStart(e.target.value)} />
				</label>
				<label>
					Period End
					<input type="date" value={periodEnd} onChange={(e) => setPeriodEnd(e.target.value)} />
				</label>
				<button className="btn" onClick={run} disabled={loading}>
					{loading ? 'Generating…' : 'Generate Invoices'}
				</button>
				{error && <div className="error-state">{error.message}</div>}
				{result && <div className="success-state">Invoices created: {(result as any).invoices?.length}</div>}
			</section>

			<section className="card">
				<h2>Invoices</h2>
				{invoices.isLoading ? (
					<Loader />
				) : invoices.error ? (
					<ErrorState error={invoices.error} />
				) : (
					<table className="table">
						<thead>
							<tr>
								<th>Client</th>
								<th>Period</th>
								<th>Status</th>
								<th>Total</th>
							</tr>
						</thead>
						<tbody>
							{invoices.data!.map((inv) => (
								<tr key={inv.name}>
									<td>{inv.client}</td>
									<td>
										{inv.period_start} → {inv.period_end}
									</td>
									<td>
										<StatusBadge status={inv.status} />
									</td>
									<td>
										{inv.currency} {inv.total.toLocaleString()}
									</td>
								</tr>
							))}
						</tbody>
					</table>
				)}
			</section>
		</div>
	)
}
