import { useFrappeGetDocList } from 'frappe-react-sdk'
import { PageHeader, StatusBadge, Loader, ErrorState } from '../components/ui'

type Doc = {
	name: string
	guard: string
	doc_type: string
	issue_date: string
	expiry_date: string
	status: string
}

export default function Compliance() {
	const { data, error, isLoading } = useFrappeGetDocList<Doc>('Compliance Document', {
		fields: ['name', 'guard', 'doc_type', 'issue_date', 'expiry_date', 'status'],
		order_by: 'modified desc',
	})

	if (isLoading) return <Loader />
	if (error) return <ErrorState error={error} />

	return (
		<div className="page">
			<PageHeader title="Compliance Documents" subtitle="Cross-referenced with disciplinary history in billing reports" />
			<section className="card">
				<table className="table">
					<thead>
						<tr>
							<th>Guard</th>
							<th>Document</th>
							<th>Issue</th>
							<th>Expiry</th>
							<th>Status</th>
						</tr>
					</thead>
					<tbody>
						{data!.map((d) => (
							<tr key={d.name}>
								<td>{d.guard}</td>
								<td>{d.doc_type}</td>
								<td>{d.issue_date || '—'}</td>
								<td>{d.expiry_date || '—'}</td>
								<td>
									<StatusBadge status={d.status} />
								</td>
							</tr>
						))}
					</tbody>
				</table>
			</section>
		</div>
	)
}
