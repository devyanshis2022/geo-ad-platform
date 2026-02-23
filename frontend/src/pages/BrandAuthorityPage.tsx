import { useState, useEffect } from 'react'
import { Shield } from 'lucide-react'
import { RadarChart, Radar, PolarGrid, PolarAngleAxis, PolarRadiusAxis, ResponsiveContainer } from 'recharts'
import ScoreGauge from '../components/ScoreGauge'
import LoadingSpinner from '../components/LoadingSpinner'
import { api } from '../api/client'
import type { Business } from '../types'

export default function BrandAuthorityPage() {
  const [business, setBusiness] = useState<Business | null>(null)
  const [loading, setLoading] = useState(false)
  const [pageLoading, setPageLoading] = useState(true)
  const [result, setResult] = useState<any>(null)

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

  const calculate = async () => {
    if (!business) return
    setLoading(true)
    try {
      const res = await api.calculateAuthority({ business_id: business.id })
      setResult(res)
    } catch (err: any) {
      alert(err.message)
    } finally {
      setLoading(false)
    }
  }

  if (pageLoading) return <LoadingSpinner text="Loading..." />

  const signalTypeColors: Record<string, string> = {
    trust: 'bg-blue-100 text-blue-700',
    review: 'bg-yellow-100 text-yellow-700',
    expertise: 'bg-purple-100 text-purple-700',
    credential: 'bg-indigo-100 text-indigo-700',
    mention: 'bg-green-100 text-green-700',
    backlink: 'bg-cyan-100 text-cyan-700',
    social: 'bg-pink-100 text-pink-700',
  }

  return (
    <div className="space-y-6">
      <div className="flex items-center justify-between">
        <div>
          <h1 className="text-2xl font-bold text-gray-900 flex items-center space-x-2">
            <Shield className="w-6 h-6 text-pink-600" />
            <span>Brand Authority Score</span>
          </h1>
          <p className="mt-1 text-gray-500">
            Measure your E-E-A-T signals for generative AI engines
          </p>
        </div>
        <button onClick={calculate} disabled={loading || !business} className="btn-primary">
          {loading ? 'Analyzing...' : 'Calculate Authority'}
        </button>
      </div>

      {!business && (
        <div className="card text-center py-8">
          <p className="text-gray-500">Add a business first from the Business Setup page.</p>
        </div>
      )}

      {loading && <LoadingSpinner text="Analyzing your brand authority signals..." />}

      {result && !loading && (
        <>
          {/* Overall score + dimensions */}
          <div className="card">
            <h3 className="text-lg font-semibold text-gray-900 mb-6">Authority Overview</h3>
            <div className="flex justify-around flex-wrap gap-6">
              <ScoreGauge score={result.overall_score} label="Overall Authority" size="lg" />
              <ScoreGauge score={result.trust_score} label="Trust" size="sm" />
              <ScoreGauge score={result.expertise_score} label="Expertise" size="sm" />
              <ScoreGauge score={result.prominence_score} label="Prominence" size="sm" />
            </div>
          </div>

          {/* Radar chart */}
          <div className="card">
            <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-4">
              Authority Dimensions
            </h3>
            <div className="h-72">
              <ResponsiveContainer width="100%" height="100%">
                <RadarChart data={[
                  { dimension: 'Trust', score: result.trust_score },
                  { dimension: 'Expertise', score: result.expertise_score },
                  { dimension: 'Prominence', score: result.prominence_score },
                ]}>
                  <PolarGrid stroke="#e5e7eb" />
                  <PolarAngleAxis dataKey="dimension" tick={{ fontSize: 12 }} />
                  <PolarRadiusAxis angle={90} domain={[0, 100]} tick={{ fontSize: 10 }} />
                  <Radar
                    name="Score"
                    dataKey="score"
                    stroke="#EC4899"
                    fill="#EC4899"
                    fillOpacity={0.2}
                    strokeWidth={2}
                  />
                </RadarChart>
              </ResponsiveContainer>
            </div>
          </div>

          {/* Score breakdown */}
          {result.score_breakdown && (
            <div className="card">
              <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-3">
                Score Breakdown
              </h3>
              <div className="grid grid-cols-3 gap-4">
                {Object.entries(result.score_breakdown).map(([key, data]: [string, any]) => (
                  <div key={key} className="p-4 bg-gray-50 rounded-lg">
                    <h4 className="font-medium text-gray-900 capitalize">{key}</h4>
                    <div className="mt-2 space-y-1 text-sm text-gray-600">
                      <p>Score: <span className="font-semibold">{data.score}</span></p>
                      <p>Weight: <span className="font-semibold">{(data.weight * 100).toFixed(0)}%</span></p>
                      <p>Weighted: <span className="font-semibold">{data.weighted_score}</span></p>
                      <p>Signals: <span className="font-semibold">{data.signals_count}</span></p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Signals */}
          <div className="card">
            <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-3">
              Authority Signals
            </h3>
            <div className="space-y-2">
              {result.signals.map((signal: any, i: number) => (
                <div key={i} className="flex items-center justify-between p-3 rounded-lg bg-gray-50">
                  <div className="flex items-center space-x-3">
                    <span className={`score-badge ${signalTypeColors[signal.signal_type] || 'bg-gray-100 text-gray-600'}`}>
                      {signal.signal_type}
                    </span>
                    <span className="text-sm text-gray-700">{signal.details}</span>
                  </div>
                  <div className="flex items-center space-x-2">
                    <div className="w-24 h-2 bg-gray-200 rounded-full overflow-hidden">
                      <div
                        className={`h-full rounded-full transition-all ${
                          signal.score >= 60 ? 'bg-green-500' : signal.score >= 30 ? 'bg-yellow-500' : 'bg-red-500'
                        }`}
                        style={{ width: `${signal.score}%` }}
                      />
                    </div>
                    <span className="text-sm font-medium text-gray-900 w-12 text-right">{Math.round(signal.score)}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          {/* Recommendations */}
          {result.recommendations?.length > 0 && (
            <div className="card">
              <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-3">
                Recommendations
              </h3>
              <div className="space-y-2">
                {result.recommendations.map((rec: any, i: number) => (
                  <div key={i} className="p-3 rounded-lg border border-gray-100">
                    <div className="flex items-start space-x-3">
                      <span className={`score-badge mt-0.5 ${
                        rec.priority === 'critical' ? 'bg-red-100 text-red-700' :
                        rec.priority === 'high' ? 'bg-orange-100 text-orange-700' :
                        'bg-yellow-100 text-yellow-700'
                      }`}>
                        {rec.priority}
                      </span>
                      <div>
                        <span className="text-xs text-gray-400 uppercase">{rec.category}</span>
                        <p className="text-sm text-gray-700">{rec.action}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}
