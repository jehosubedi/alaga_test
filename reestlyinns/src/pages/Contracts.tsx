import { useFrappeGetDocList } from 'frappe-react-sdk'
import { PageHeader, StatusBadge, Loader, ErrorState } from '../components/ui'

type Contract = {
	name: string
	guard: string
	client: string
	start_date: string
	end_date: string
	renewal_status: string
}

export default function Contracts() {
	const { data, error, isLoading } = useFrappeGetDocList<Contract>('Guard Contract', {
		fields: ['name', 'guard', 'client', 'start_date', 'end_date', 'renewal_status'],
		order_by: 'end_date asc',
	})

	if (isLoading) return <Loader />
	if (error) return <ErrorState error={error} />

	return (
		<div className="page">
			<PageHeader title="Contracts" subtitle="Contract validity drives billing eligibility and renewal alerts" />
			<section className="card">
				<table className="table">
					<thead>
						<tr>
							<th>Guard</th>
							<th>Client</th>
							<th>Start</th>
							<th>End</th>
							<th>Renewal Status</th>
						</tr>
					</thead>
					<tbody>
						{data!.map((c) => (
							<tr key={c.name}>
								<td>{c.guard}</td>
								<td>{c.client}</td>
								<td>{c.start_date}</td>
								<td>{c.end_date}</td>
								<td>
									<StatusBadge status={c.renewal_status} />
								</td>
							</tr>
						))}
					</tbody>
				</table>
			</section>
		</div>
	)
}
