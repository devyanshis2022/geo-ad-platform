import { useState, useEffect } from 'react'
import { Search } from 'lucide-react'
import ScoreGauge from '../components/ScoreGauge'
import FindingsList from '../components/FindingsList'
import LoadingSpinner from '../components/LoadingSpinner'
import { api } from '../api/client'
import type { Business, AuditReport } from '../types'

export default function AuditPage() {
  const [business, setBusiness] = useState<Business | null>(null)
  const [report, setReport] = useState<AuditReport | null>(null)
  const [history, setHistory] = useState<AuditReport[]>([])
  const [loading, setLoading] = useState(false)
  const [pageLoading, setPageLoading] = useState(true)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const businesses = await api.listBusinesses()
      if (businesses.length > 0) {
        setBusiness(businesses[0])
        const reports = await api.auditHistory(businesses[0].id)
        setHistory(reports)
        if (reports.length > 0) setReport(reports[0])
      }
    } catch {
    } finally {
      setPageLoading(false)
    }
  }

  const runAudit = async () => {
    if (!business) return
    setLoading(true)
    try {
      const result = await api.runAudit({ business_id: business.id })
      setReport(result)
      setHistory([result, ...history])
    } catch (err: any) {
      alert(err.message)
    } finally {
      setLoading(false)
    }
  }

  if (pageLoading) return <LoadingSpinner text="Loading..." />

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 flex items-center space-x-2">
            <Search className="w-6 h-6 text-blue-600" />
            <span>AI Visibility Audit</span>
          </h1>
          <p className="mt-1 text-gray-500">
            Analyze how well-optimized your website is for AI search engines
          </p>
        </div>
        <button
          onClick={runAudit}
          disabled={loading || !business}
          className="btn-primary"
        >
          {loading ? 'Running Audit...' : 'Run GEO Audit'}
        </button>
      </div>

      {!business && (
        <div className="card text-center py-8">
          <p className="text-gray-500">Add a business first from the Business Setup page.</p>
        </div>
      )}

      {loading && <LoadingSpinner text="Analyzing your website for GEO optimization..." />}

      {report && !loading && (
        <>
          {/* Score Overview */}
          <div className="card">
            <h2 className="text-lg font-semibold text-gray-900 mb-6">GEO Scores</h2>
            <div className="flex justify-around flex-wrap gap-6">
              <ScoreGauge score={report.overall_score} label="Overall GEO" size="lg" />
              <ScoreGauge score={report.ai_visibility_score} label="AI Optimization" size="sm" />
              <ScoreGauge score={report.content_quality_score} label="Content Quality" size="sm" />
              <ScoreGauge score={report.structured_data_score} label="Structured Data" size="sm" />
              <ScoreGauge score={report.authority_score} label="Authority" size="sm" />
            </div>
          </div>

          {/* Engines checked */}
          {report.ai_engines_checked && (
            <div className="card">
              <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-3">
                AI Engines Analyzed
              </h3>
              <div className="flex gap-2">
                {report.ai_engines_checked.map((engine) => (
                  <span key={engine} className="bg-blue-50 text-blue-700 px-3 py-1 rounded-full text-sm font-medium">
                    {engine}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Findings & Recommendations */}
          <div className="card">
            <FindingsList
              findings={report.findings || []}
              recommendations={report.recommendations || []}
            />
          </div>
        </>
      )}

      {/* History */}
      {history.length > 1 && (
        <div className="card">
          <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-3">
            Audit History
          </h3>
          <div className="space-y-2">
            {history.map((r, i) => (
              <button
                key={r.id}
                onClick={() => setReport(r)}
                className={`w-full text-left p-3 rounded-lg transition-colors ${
                  report?.id === r.id ? 'bg-primary-50 border border-primary-200' : 'hover:bg-gray-50'
                }`}
              >
                <div className="flex items-center justify-between">
                  <span className="text-sm text-gray-700">Audit #{history.length - i}</span>
                  <span className={`score-badge ${
                    r.overall_score >= 60 ? 'bg-green-100 text-green-700' : 'bg-yellow-100 text-yellow-700'
                  }`}>
                    {Math.round(r.overall_score)} / 100
                  </span>
                </div>
              </button>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}
