import { useFrappeGetDocList } from 'frappe-react-sdk'
import { PageHeader, Loader, ErrorState } from '../components/ui'

type Client = {
	name: string
	client_name: string
	billing_address: string
	phone: string
	currency: string
	active: number
}

export default function Clients() {
	const { data, error, isLoading } = useFrappeGetDocList<Client>('Security Client', {
		fields: ['name', 'client_name', 'billing_address', 'phone', 'currency', 'active'],
		order_by: 'client_name asc',
	})

	if (isLoading) return <Loader />
	if (error) return <ErrorState error={error} />

	return (
		<div className="page">
			<PageHeader title="Clients" subtitle="Billing accounts (per-client rate cards apply)" />
			<section className="card">
				<table className="table">
					<thead>
						<tr>
							<th>Client</th>
							<th>Phone</th>
							<th>Currency</th>
							<th>Active</th>
						</tr>
					</thead>
					<tbody>
						{data!.map((c) => (
							<tr key={c.name}>
								<td>{c.client_name}</td>
								<td>{c.phone || '—'}</td>
								<td>{c.currency}</td>
								<td>{c.active ? 'Yes' : 'No'}</td>
							</tr>
						))}
					</tbody>
				</table>
			</section>
		</div>
	)
}
