import { useFrappeGetDocList } from 'frappe-react-sdk'
import { PageHeader, StatusBadge, Loader, ErrorState } from '../components/ui'

type Case = {
	name: string
	guard: string
	case_type: string
	status: string
	restriction_from: string
	restriction_to: string
	notes: string
}

export default function Discipline() {
	const { data, error, isLoading } = useFrappeGetDocList<Case>('Discipline Case', {
		fields: ['name', 'guard', 'case_type', 'status', 'restriction_from', 'restriction_to', 'notes'],
		order_by: 'modified desc',
	})

	if (isLoading) return <Loader />
	if (error) return <ErrorState error={error} />

	return (
		<div className="page">
			<PageHeader title="Disciplinary Records" subtitle="Pending or active cases flag guards for manual review before invoicing" />
			<section className="card">
				<table className="table">
					<thead>
						<tr>
							<th>Guard</th>
							<th>Case Type</th>
							<th>Status</th>
							<th>Restriction Window</th>
							<th>Notes</th>
						</tr>
					</thead>
					<tbody>
						{data!.map((c) => (
							<tr key={c.name}>
								<td>{c.guard}</td>
								<td>{c.case_type}</td>
								<td>
									<StatusBadge status={c.status} />
								</td>
								<td>
									{c.restriction_from && c.restriction_to
										? `${c.restriction_from} → ${c.restriction_to}`
										: '—'}
								</td>
								<td className="muted">{c.notes || '—'}</td>
							</tr>
						))}
					</tbody>
				</table>
			</section>
		</div>
	)
}
