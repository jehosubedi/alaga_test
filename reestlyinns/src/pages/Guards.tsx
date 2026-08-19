import { useFrappeGetDocList } from 'frappe-react-sdk'
import { PageHeader, StatusBadge, Loader, ErrorState } from '../components/ui'

type Guard = {
	name: string
	full_name: string
	employee_id: string
	status: string
	shift: string
	active: number
}

export default function Guards() {
	const { data, error, isLoading } = useFrappeGetDocList<Guard>('Guard', {
		fields: ['name', 'full_name', 'employee_id', 'status', 'shift', 'active'],
		order_by: 'employee_id asc',
	})

	if (isLoading) return <Loader />
	if (error) return <ErrorState error={error} />

	return (
		<div className="page">
			<PageHeader title="Guards" subtitle="Personnel roster from the HR master file (single source of truth)" />
			<section className="card">
				<table className="table">
					<thead>
						<tr>
							<th>Employee ID</th>
							<th>Full Name</th>
							<th>Status</th>
							<th>Shift</th>
							<th>Active</th>
						</tr>
					</thead>
					<tbody>
						{data!.map((g) => (
							<tr key={g.name}>
								<td>{g.employee_id}</td>
								<td>{g.full_name}</td>
								<td>
									<StatusBadge status={g.status} />
								</td>
								<td>{g.shift}</td>
								<td>{g.active ? 'Yes' : 'No'}</td>
							</tr>
						))}
					</tbody>
				</table>
			</section>
		</div>
	)
}
