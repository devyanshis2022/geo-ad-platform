import { useState, useEffect } from 'react'
import { Users, Plus, X } from 'lucide-react'
import { BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, Legend } from 'recharts'
import ScoreGauge from '../components/ScoreGauge'
import LoadingSpinner from '../components/LoadingSpinner'
import { api } from '../api/client'
import type { Business } from '../types'

export default function CompetitorsPage() {
  const [business, setBusiness] = useState<Business | null>(null)
  const [loading, setLoading] = useState(false)
  const [pageLoading, setPageLoading] = useState(true)
  const [result, setResult] = useState<any>(null)
  const [urls, setUrls] = useState<string[]>([])
  const [urlInput, setUrlInput] = useState('')

  useEffect(() => {
    loadBusiness()
  }, [])

  const loadBusiness = async () => {
    try {
      const businesses = await api.listBusinesses()
      if (businesses.length > 0) setBusiness(businesses[0])
    } catch {
    } finally {
      setPageLoading(false)
    }
  }

  const addUrl = () => {
    const u = urlInput.trim()
    if (u && !urls.includes(u)) {
      setUrls([...urls, u])
      setUrlInput('')
    }
  }

  const analyze = async () => {
    if (!business || urls.length === 0) return
    setLoading(true)
    try {
      const res = await api.analyzeCompetitors({ business_id: business.id, competitor_urls: urls })
      setResult(res)
    } catch (err: any) {
      alert(err.message)
    } finally {
      setLoading(false)
    }
  }

  if (pageLoading) return <LoadingSpinner text="Loading..." />

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 flex items-center space-x-2">
          <Users className="w-6 h-6 text-orange-600" />
          <span>Competitor Analysis</span>
        </h1>
        <p className="mt-1 text-gray-500">
          Compare your GEO performance against competitors
        </p>
      </div>

      {!business ? (
        <div className="card text-center py-8">
          <p className="text-gray-500">Add a business first from the Business Setup page.</p>
        </div>
      ) : (
        <>
          <div className="card space-y-4">
            <h3 className="font-semibold text-gray-900">Competitor URLs</h3>
            <div className="flex space-x-2">
              <input
                className="input flex-1"
                placeholder="https://www.competitor.com"
                value={urlInput}
                onChange={e => setUrlInput(e.target.value)}
                onKeyDown={e => e.key === 'Enter' && (e.preventDefault(), addUrl())}
              />
              <button onClick={addUrl} className="btn-secondary">
                <Plus className="w-4 h-4" />
              </button>
            </div>
            {urls.length > 0 && (
              <div className="flex flex-wrap gap-2">
                {urls.map((u) => (
                  <span key={u} className="inline-flex items-center space-x-1 bg-orange-50 text-orange-700 px-3 py-1 rounded-full text-sm truncate max-w-xs">
                    <span>{u}</span>
                    <button onClick={() => setUrls(urls.filter(x => x !== u))}>
                      <X className="w-3 h-3" />
                    </button>
                  </span>
                ))}
              </div>
            )}
            <button onClick={analyze} disabled={loading || urls.length === 0} className="btn-primary">
              {loading ? 'Analyzing...' : 'Analyze Competitors'}
            </button>
          </div>

          {loading && <LoadingSpinner text="Analyzing competitor websites..." />}

          {result && !loading && (
            <>
              {/* Score comparison */}
              <div className="card">
                <h3 className="text-lg font-semibold text-gray-900 mb-6">GEO Score Comparison</h3>
                <div className="flex justify-around flex-wrap gap-8">
                  <div className="text-center">
                    <ScoreGauge score={result.business_score} label="Your Score" size="lg" />
                    <p className="mt-2 text-sm font-medium text-primary-600">{business.name}</p>
                  </div>
                  {result.competitors.map((c: any) => (
                    <div key={c.competitor_url} className="text-center">
                      <ScoreGauge score={c.geo_score} label="GEO Score" size="md" />
                      <p className="mt-2 text-sm font-medium text-gray-600">{c.competitor_name}</p>
                    </div>
                  ))}
                </div>
              </div>

              {/* Bar chart comparison */}
              <div className="card">
                <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-4">
                  Score & Citation Rate Comparison
                </h3>
                <div className="h-64">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={[
                      { name: business.name, geo_score: result.business_score, citation_rate: 0 },
                      ...result.competitors.map((c: any) => ({
                        name: c.competitor_name,
                        geo_score: c.geo_score,
                        citation_rate: c.citation_rate,
                      })),
                    ]}>
                      <CartesianGrid strokeDasharray="3 3" stroke="#f0f0f0" />
                      <XAxis dataKey="name" tick={{ fontSize: 12 }} />
                      <YAxis tick={{ fontSize: 12 }} domain={[0, 100]} />
                      <Tooltip />
                      <Legend />
                      <Bar dataKey="geo_score" name="GEO Score" fill="#6366F1" radius={[4, 4, 0, 0]} />
                      <Bar dataKey="citation_rate" name="Citation Rate" fill="#22C55E" radius={[4, 4, 0, 0]} />
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>

              {/* Insights */}
              {result.insights && result.insights.length > 0 && (
                <div className="card">
                  <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-3">Key Insights</h3>
                  <div className="space-y-3">
                    {result.insights.map((insight: any, i: number) => (
                      <div key={i} className={`p-4 rounded-lg ${
                        insight.type === 'positive' ? 'bg-green-50 border border-green-200' :
                        insight.type === 'opportunity' ? 'bg-yellow-50 border border-yellow-200' :
                        'bg-blue-50 border border-blue-200'
                      }`}>
                        <h4 className="font-semibold text-gray-900">{insight.title}</h4>
                        <p className="text-sm text-gray-700 mt-1">{insight.message}</p>
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Competitor details */}
              {result.competitors.map((comp: any) => (
                <div key={comp.competitor_url} className="card">
                  <div className="flex items-center justify-between mb-4">
                    <div>
                      <h3 className="font-semibold text-gray-900">{comp.competitor_name}</h3>
                      <p className="text-sm text-gray-500">{comp.competitor_url}</p>
                    </div>
                    <ScoreGauge score={comp.geo_score} label="GEO" size="sm" />
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    {comp.strengths?.length > 0 && (
                      <div>
                        <h4 className="text-sm font-medium text-red-600 mb-2">Their Strengths (your gaps)</h4>
                        {comp.strengths.map((s: any, i: number) => (
                          <div key={i} className="text-sm text-gray-700 p-2 bg-red-50 rounded mb-1">
                            <span className="font-medium">{s.area}:</span> {s.description}
                          </div>
                        ))}
                      </div>
                    )}
                    {comp.weaknesses?.length > 0 && (
                      <div>
                        <h4 className="text-sm font-medium text-green-600 mb-2">Their Weaknesses (your advantages)</h4>
                        {comp.weaknesses.map((w: any, i: number) => (
                          <div key={i} className="text-sm text-gray-700 p-2 bg-green-50 rounded mb-1">
                            <span className="font-medium">{w.area}:</span> {w.description}
                          </div>
                        ))}
                      </div>
                    )}
                  </div>
                </div>
              ))}
            </>
          )}
        </>
      )}
    </div>
  )
}
