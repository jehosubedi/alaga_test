import { NavLink, Outlet, useNavigate } from 'react-router-dom'
import { useFrappeAuth } from 'frappe-react-sdk'
import { ShieldCheck, LayoutDashboard, Users, Building2, FileText, Gavel, BadgeCheck, ReceiptText, Settings } from 'lucide-react'

const nav = [
	{ to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
	{ to: '/guards', label: 'Guards', icon: Users },
	{ to: '/clients', label: 'Clients', icon: Building2 },
	{ to: '/contracts', label: 'Contracts', icon: FileText },
	{ to: '/discipline', label: 'Discipline', icon: Gavel },
	{ to: '/compliance', label: 'Compliance', icon: BadgeCheck },
	{ to: '/billing', label: 'Billing', icon: ReceiptText },
	{ to: '/settings', label: 'Settings', icon: Settings },
]

export default function Layout() {
	const { currentUser, logout, isLoading } = useFrappeAuth()
	const navigate = useNavigate()

	if (isLoading) return <div className="loading">Loading…</div>

	return (
		<div className="app-shell">
			<aside className="sidebar">
				<div className="brand">
					<ShieldCheck size={24} />
					<div>
						<strong>Reestly</strong>
						<span>Guard Billing</span>
					</div>
				</div>
				<nav className="nav">
					{nav.map(({ to, label, icon: Icon }) => (
						<NavLink
							key={to}
							to={to}
							className={({ isActive }) => 'nav-item' + (isActive ? ' active' : '')}
						>
							<Icon size={18} />
							<span>{label}</span>
						</NavLink>
					))}
				</nav>
				<div className="sidebar-footer">
					<div className="user-chip">
						<span className="avatar">{currentUser?.slice(0, 2).toUpperCase()}</span>
						<span className="user-name">{currentUser}</span>
					</div>
					<button
						className="btn-ghost"
						onClick={() => {
							logout().then(() => navigate('/login'))
						}}
					>
						Sign out
					</button>
				</div>
			</aside>
			<main className="main">
				<Outlet />
			</main>
		</div>
	)
}
