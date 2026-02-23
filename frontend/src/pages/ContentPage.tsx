import { useState, useEffect } from 'react'
import { FileText, Wand2, PenTool } from 'lucide-react'
import ScoreGauge from '../components/ScoreGauge'
import LoadingSpinner from '../components/LoadingSpinner'
import { api } from '../api/client'
import type { Business } from '../types'

export default function ContentPage() {
  const [business, setBusiness] = useState<Business | null>(null)
  const [mode, setMode] = useState<'optimize' | 'generate'>('optimize')
  const [loading, setLoading] = useState(false)
  const [pageLoading, setPageLoading] = useState(true)
  const [result, setResult] = useState<any>(null)

  // Optimize form
  const [contentType, setContentType] = useState('blog')
  const [title, setTitle] = useState('')
  const [originalContent, setOriginalContent] = useState('')
  const [targetQueries, setTargetQueries] = useState('')

  // Generate form
  const [genTopic, setGenTopic] = useState('')
  const [genType, setGenType] = useState('blog')
  const [genQueries, setGenQueries] = useState('')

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

  const handleOptimize = async () => {
    if (!business || !originalContent.trim()) return
    setLoading(true)
    setResult(null)
    try {
      const queries = targetQueries.split(',').map(q => q.trim()).filter(Boolean)
      const res = await api.optimizeContent({
        business_id: business.id,
        content_type: contentType,
        title: title || undefined,
        original_content: originalContent,
        target_queries: queries.length > 0 ? queries : undefined,
      })
      setResult(res)
    } catch (err: any) {
      alert(err.message)
    } finally {
      setLoading(false)
    }
  }

  const handleGenerate = async () => {
    if (!business || !genTopic.trim()) return
    setLoading(true)
    setResult(null)
    try {
      const queries = genQueries.split(',').map(q => q.trim()).filter(Boolean)
      const res = await api.generateContent({
        business_id: business.id,
        content_type: genType,
        topic: genTopic,
        target_queries: queries.length > 0 ? queries : undefined,
      })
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
          <FileText className="w-6 h-6 text-purple-600" />
          <span>Content Optimizer</span>
        </h1>
        <p className="mt-1 text-gray-500">
          Create and optimize content that AI engines will cite and recommend
        </p>
      </div>

      {!business && (
        <div className="card text-center py-8">
          <p className="text-gray-500">Add a business first from the Business Setup page.</p>
        </div>
      )}

      {business && (
        <>
          {/* Mode tabs */}
          <div className="flex space-x-1 bg-gray-100 p-1 rounded-lg w-fit">
            <button
              onClick={() => { setMode('optimize'); setResult(null) }}
              className={`flex items-center space-x-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                mode === 'optimize' ? 'bg-white shadow-sm text-gray-900' : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              <PenTool className="w-4 h-4" />
              <span>Optimize Existing</span>
            </button>
            <button
              onClick={() => { setMode('generate'); setResult(null) }}
              className={`flex items-center space-x-2 px-4 py-2 rounded-md text-sm font-medium transition-colors ${
                mode === 'generate' ? 'bg-white shadow-sm text-gray-900' : 'text-gray-500 hover:text-gray-700'
              }`}
            >
              <Wand2 className="w-4 h-4" />
              <span>Generate New</span>
            </button>
          </div>

          {/* Optimize form */}
          {mode === 'optimize' && (
            <div className="card space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Content Type</label>
                  <select className="input" value={contentType} onChange={e => setContentType(e.target.value)}>
                    <option value="blog">Blog Post</option>
                    <option value="faq">FAQ Page</option>
                    <option value="landing_page">Landing Page</option>
                    <option value="product_desc">Product Description</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Title (optional)</label>
                  <input className="input" placeholder="Content title" value={title} onChange={e => setTitle(e.target.value)} />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Your Content</label>
                <textarea
                  className="textarea"
                  rows={8}
                  placeholder="Paste your existing content here..."
                  value={originalContent}
                  onChange={e => setOriginalContent(e.target.value)}
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Target AI Queries (comma-separated)</label>
                <input
                  className="input"
                  placeholder="best marketing agency, how to grow online presence"
                  value={targetQueries}
                  onChange={e => setTargetQueries(e.target.value)}
                />
              </div>
              <button
                onClick={handleOptimize}
                disabled={loading || !originalContent.trim()}
                className="btn-primary"
              >
                {loading ? 'Optimizing...' : 'Optimize for GEO'}
              </button>
            </div>
          )}

          {/* Generate form */}
          {mode === 'generate' && (
            <div className="card space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Content Type</label>
                  <select className="input" value={genType} onChange={e => setGenType(e.target.value)}>
                    <option value="blog">Blog Post</option>
                    <option value="faq">FAQ Page</option>
                    <option value="landing_page">Landing Page</option>
                    <option value="product_desc">Product Description</option>
                  </select>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-1">Topic</label>
                  <input
                    className="input"
                    placeholder="e.g., Benefits of digital marketing for small businesses"
                    value={genTopic}
                    onChange={e => setGenTopic(e.target.value)}
                  />
                </div>
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Target AI Queries (comma-separated)</label>
                <input
                  className="input"
                  placeholder="best marketing strategies, digital marketing tips"
                  value={genQueries}
                  onChange={e => setGenQueries(e.target.value)}
                />
              </div>
              <button
                onClick={handleGenerate}
                disabled={loading || !genTopic.trim()}
                className="btn-primary"
              >
                {loading ? 'Generating...' : 'Generate GEO Content'}
              </button>
            </div>
          )}

          {loading && <LoadingSpinner text="Processing content for GEO optimization..." />}

          {/* Results */}
          {result && !loading && (
            <div className="space-y-4">
              {/* Score comparison */}
              <div className="card">
                <h3 className="text-lg font-semibold text-gray-900 mb-4">GEO Score</h3>
                <div className="flex items-center justify-center gap-12">
                  {mode === 'optimize' && (
                    <ScoreGauge score={result.geo_score_before} label="Before" size="md" />
                  )}
                  <ScoreGauge
                    score={mode === 'optimize' ? result.geo_score_after : result.geo_score_after || 0}
                    label={mode === 'optimize' ? 'After' : 'Estimated Score'}
                    size="lg"
                  />
                </div>
              </div>

              {/* Optimization notes */}
              {result.optimization_notes && result.optimization_notes.length > 0 && (
                <div className="card">
                  <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-3">Optimization Notes</h3>
                  <div className="space-y-2">
                    {result.optimization_notes.map((note: any, i: number) => (
                      <div key={i} className={`p-3 rounded-lg text-sm ${
                        note.severity === 'warning' ? 'bg-yellow-50 text-yellow-800' :
                        note.severity === 'error' ? 'bg-red-50 text-red-800' :
                        'bg-blue-50 text-blue-800'
                      }`}>
                        <span className="font-medium capitalize">{note.type}:</span> {note.message}
                      </div>
                    ))}
                  </div>
                </div>
              )}

              {/* Optimized content */}
              <div className="card">
                <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-3">
                  {mode === 'optimize' ? 'Optimized Content' : 'Generated Content'}
                </h3>
                <pre className="whitespace-pre-wrap text-sm text-gray-700 bg-gray-50 p-4 rounded-lg overflow-auto max-h-96">
                  {result.optimized_content}
                </pre>
                <button
                  className="btn-secondary mt-3"
                  onClick={() => navigator.clipboard.writeText(result.optimized_content)}
                >
                  Copy to Clipboard
                </button>
              </div>
            </div>
          )}
        </>
      )}
    </div>
  )
}
