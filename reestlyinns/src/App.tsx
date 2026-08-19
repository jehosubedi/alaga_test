import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom'
import { FrappeProvider } from 'frappe-react-sdk'
import './App.css'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import Guards from './pages/Guards'
import Clients from './pages/Clients'
import Contracts from './pages/Contracts'
import Discipline from './pages/Discipline'
import Compliance from './pages/Compliance'
import Billing from './pages/Billing'
import SettingsPage from './pages/Settings'

export default function App() {
	return (
		<FrappeProvider siteName="reestlyinns.localhost" enableSocket={false}>
			<BrowserRouter>
				<Routes>
					<Route path="/" element={<Layout />}>
						<Route index element={<Navigate to="/dashboard" replace />} />
						<Route path="dashboard" element={<Dashboard />} />
						<Route path="guards" element={<Guards />} />
						<Route path="clients" element={<Clients />} />
						<Route path="contracts" element={<Contracts />} />
						<Route path="discipline" element={<Discipline />} />
						<Route path="compliance" element={<Compliance />} />
						<Route path="billing" element={<Billing />} />
						<Route path="settings" element={<SettingsPage />} />
					</Route>
				</Routes>
			</BrowserRouter>
		</FrappeProvider>
	)
}
