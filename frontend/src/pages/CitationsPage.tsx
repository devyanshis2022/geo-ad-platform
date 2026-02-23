import { useState, useEffect } from 'react'
import { Quote, Plus, X } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Cell } from 'recharts'
import LoadingSpinner from '../components/LoadingSpinner'
import { api } from '../api/client'
import type { Business } from '../types'

export default function CitationsPage() {
  const [business, setBusiness] = useState<Business | null>(null)
  const [loading, setLoading] = useState(false)
  const [pageLoading, setPageLoading] = useState(true)
  const [result, setResult] = useState<any>(null)
  const [queries, setQueries] = useState<string[]>([])
  const [queryInput, setQueryInput] = useState('')
  const [history, setHistory] = useState<any[]>([])

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    try {
      const businesses = await api.listBusinesses()
      if (businesses.length > 0) {
        setBusiness(businesses[0])
        const h = await api.citationHistory(businesses[0].id)
        setHistory(h)
      }
    } catch {
    } finally {
      setPageLoading(false)
    }
  }

  const addQuery = () => {
    const q = queryInput.trim()
    if (q && !queries.includes(q)) {
      setQueries([...queries, q])
      setQueryInput('')
    }
  }

  const trackCitations = async () => {
    if (!business || queries.length === 0) return
    setLoading(true)
    try {
      const res = await api.trackCitations({
        business_id: business.id,
        queries,
      })
      setResult(res)
    } catch (err: any) {
      alert(err.message)
    } finally {
      setLoading(false)
    }
  }

  if (pageLoading) return <LoadingSpinner text="Loading..." />

  const engineColors: Record<string, string> = {
    chatgpt: '#10B981',
    perplexity: '#6366F1',
    google_ai: '#3B82F6',
    copilot: '#F59E0B',
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 flex items-center space-x-2">
          <Quote className="w-6 h-6 text-green-600" />
          <span>Citation Tracker</span>
        </h1>
        <p className="mt-1 text-gray-500">
          Monitor when and where AI engines cite your business
        </p>
      </div>

      {!business ? (
        <div className="card text-center py-8">
          <p className="text-gray-500">Add a business first from the Business Setup page.</p>
        </div>
      ) : (
        <>
          {/* Query input */}
          <div className="card space-y-4">
            <h3 className="font-semibold text-gray-900">Track Queries</h3>
            <p className="text-sm text-gray-500">
              Enter queries that your target audience might ask AI engines
            </p>
            <div className="flex space-x-2">
              <input
                className="input flex-1"
                placeholder='e.g., "best digital marketing agency near me"'
                value={queryInput}
                onChange={e => setQueryInput(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && (e.preventDefault(), addQuery())}
              />
              <button onClick={addQuery} className="btn-secondary">
                <Plus className="w-4 h-4" />
              </button>
            </div>
            {queries.length > 0 && (
              <div className="flex flex-wrap gap-2">
                {queries.map((q) => (
                  <span key={q} className="inline-flex items-center space-x-1 bg-green-50 text-green-700 px-3 py-1 rounded-full text-sm">
                    <span>{q}</span>
                    <button onClick={() => setQueries(queries.filter(x => x !== q))}>
                      <X className="w-3 h-3" />
                    </button>
                  </span>
                ))}
              </div>
            )}
            <button
              onClick={trackCitations}
              disabled={loading || queries.length === 0}
              className="btn-primary"
            >
              {loading ? 'Tracking...' : 'Track Citations'}
            </button>
          </div>

          {loading && <LoadingSpinner text="Checking AI engines for your citations..." />}

          {/* Results */}
          {result && !loading && (
            <>
              {/* Summary */}
              <div className="card">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">Citation Summary</h3>
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
                  <div className="text-center p-4 bg-gray-50 rounded-lg">
                    <p className="text-3xl font-bold text-gray-900">{result.summary.total_checks}</p>
                    <p className="text-sm text-gray-500 mt-1">Total Checks</p>
                  </div>
                  <div className="text-center p-4 bg-green-50 rounded-lg">
                    <p className="text-3xl font-bold text-green-600">{result.summary.total_citations}</p>
                    <p className="text-sm text-gray-500 mt-1">Citations Found</p>
                  </div>
                  <div className="text-center p-4 bg-blue-50 rounded-lg">
                    <p className="text-3xl font-bold text-blue-600">{result.summary.citation_rate}%</p>
                    <p className="text-sm text-gray-500 mt-1">Citation Rate</p>
                  </div>
                  <div className="text-center p-4 bg-purple-50 rounded-lg">
                    <p className="text-3xl font-bold text-purple-600">{result.summary.engines_checked?.length || 0}</p>
                    <p className="text-sm text-gray-500 mt-1">Engines Checked</p>
                  </div>
                </div>
              </div>

              {/* Engine breakdown chart */}
              {result.summary.engine_breakdown && (
                <div className="card">
                  <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-4">
                    Citation Rate by Engine
                  </h3>
                  <div className="h-64">
                    <ResponsiveContainer width="100%" height="100%">
                      <BarChart
                        data={Object.entries(result.summary.engine_breakdown).map(([engine, data]: [string, any]) => ({
                          engine,
                          rate: data.citation_rate,
                          cited: data.cited,
                          checked: data.checked,
                        }))}
                      >
                        <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                        <XAxis dataKey="engine" tick={{ fontSize: 12 }} />
                        <YAxis tick={{ fontSize: 12 }} domain={[0, 100]} />
                        <Tooltip />
                        <Bar dataKey="rate" name="Citation Rate %" radius={[4, 4, 0, 0]}>
                          {Object.keys(result.summary.engine_breakdown).map((engine) => (
                            <Cell key={engine} fill={engineColors[engine] || '#6B7280'} />
                          ))}
                        </Bar>
                      </BarChart>
                    </ResponsiveContainer>
                  </div>
                </div>
              )}

              {/* Individual citations */}
              <div className="card">
                <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-3">
                  Citation Details
                </h3>
                <div className="space-y-2 max-h-96 overflow-y-auto">
                  {result.citations.map((c: any, i: number) => (
                    <div key={i} className={`p-3 rounded-lg border ${c.cited ? 'border-green-200 bg-green-50' : 'border-gray-100 bg-gray-50'}`}>
                      <div className="flex items-center justify-between">
                        <div>
                          <span className={`text-xs font-medium px-2 py-0.5 rounded-full ${
                            engineColors[c.ai_engine] ? 'text-white' : 'bg-gray-200 text-gray-700'
                          }`} style={{ backgroundColor: engineColors[c.ai_engine] }}>
                            {c.ai_engine}
                          </span>
                          <span className="ml-2 text-sm text-gray-700">{c.query}</span>
                        </div>
                        <span className={`text-sm font-medium ${c.cited ? 'text-green-600' : 'text-gray-400'}`}>
                          {c.cited ? `Cited #${c.position}` : 'Not cited'}
                        </span>
                      </div>
                      {c.snippet && <p className="mt-2 text-xs text-gray-500">{c.snippet}</p>}
                    </div>
                  ))}
                </div>
              </div>
            </>
          )}
        </>
      )}
    </div>
  )
}
