import { Routes, Route } from 'react-router-dom'
import Layout from './components/Layout'
import Dashboard from './pages/Dashboard'
import AuditPage from './pages/AuditPage'
import ContentPage from './pages/ContentPage'
import CitationsPage from './pages/CitationsPage'
import CompetitorsPage from './pages/CompetitorsPage'
import StructuredDataPage from './pages/StructuredDataPage'
import BrandAuthorityPage from './pages/BrandAuthorityPage'
import BusinessSetup from './pages/BusinessSetup'

export default function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        <Route index element={<Dashboard />} />
        <Route path="setup" element={<BusinessSetup />} />
        <Route path="audit" element={<AuditPage />} />
        <Route path="content" element={<ContentPage />} />
        <Route path="citations" element={<CitationsPage />} />
        <Route path="competitors" element={<CompetitorsPage />} />
        <Route path="structured-data" element={<StructuredDataPage />} />
        <Route path="brand-authority" element={<BrandAuthorityPage />} />
      </Route>
    </Routes>
  )
}
