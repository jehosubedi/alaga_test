export function Loader({ label = 'Loading…' }: { label?: string }) {
	return <div className="loader">{label}</div>
}

export function ErrorState({ error }: { error?: Error }) {
	return <div className="error-state">{(error as any)?.message || 'Something went wrong'}</div>
}

export function PageHeader({ title, subtitle, actions }: { title: string; subtitle?: string; actions?: React.ReactNode }) {
	return (
		<div className="page-header">
			<div>
				<h1>{title}</h1>
				{subtitle && <p>{subtitle}</p>}
			</div>
			{actions && <div className="page-actions">{actions}</div>}
		</div>
	)
}

export function StatCard({ label, value, tone, hint }: { label: string; value: React.ReactNode; tone?: string; hint?: string }) {
	return (
		<div className={`stat-card ${tone ? 'tone-' + tone : ''}`}>
			<span className="stat-label">{label}</span>
			<span className="stat-value">{value}</span>
			{hint && <span className="stat-hint">{hint}</span>}
		</div>
	)
}

export function statusClass(status: string) {
	const s = status.toLowerCase()
	if (s.includes('deploy') || s.includes('active') || s.includes('valid') || s.includes('confirmed') || s.includes('final')) return 'ok'
	if (s.includes('notice') || s.includes('expir') || s.includes('pending') || s.includes('review') || s.includes('under')) return 'warn'
	if (s.includes('reassign') || s.includes('packet') || s.includes('expired') || s.includes('restriction')) return 'bad'
	return 'neutral'
}

export function StatusBadge({ status }: { status: string }) {
	return <span className={`badge ${statusClass(status)}`}>{status}</span>
}
