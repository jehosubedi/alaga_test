import { useFrappeGetDoc } from 'frappe-react-sdk'
import { PageHeader, Loader, ErrorState } from '../components/ui'

type Settings = {
	renewal_window_days: number
	standard_hours_per_month: number
}

export default function SettingsPage() {
	const { data, error, isLoading } = useFrappeGetDoc<Settings>('Security Billing Settings')

	if (isLoading) return <Loader />
	if (error) return <ErrorState error={error} />

	return (
		<div className="page">
			<PageHeader title="Billing Settings" subtitle="Global billing configuration" />
			<section className="card settings-grid">
				<div className="setting">
					<label>Renewal Window (days)</label>
					<span>{data!.renewal_window_days}</span>
					<p className="muted">Contracts expiring within this window are paused from billing unless renewal is confirmed.</p>
				</div>
				<div className="setting">
					<label>Standard Hours per Month</label>
					<span>{data!.standard_hours_per_month}</span>
					<p className="muted">Used to derive the hourly rate for overtime from a monthly rate.</p>
				</div>
			</section>
		</div>
	)
}
