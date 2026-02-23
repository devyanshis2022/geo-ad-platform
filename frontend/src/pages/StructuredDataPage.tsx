import { useState, useEffect } from 'react'
import { Code2, Copy, CheckCircle } from 'lucide-react'
import LoadingSpinner from '../components/LoadingSpinner'
import { api } from '../api/client'
import type { Business } from '../types'

export default function StructuredDataPage() {
  const [business, setBusiness] = useState<Business | null>(null)
  const [loading, setLoading] = useState(false)
  const [pageLoading, setPageLoading] = useState(true)
  const [result, setResult] = useState<any>(null)
  const [copiedIdx, setCopiedIdx] = useState<number | null>(null)
  const [selectedTypes, setSelectedTypes] = useState<string[]>([])

  const schemaTypes = [
    { id: 'LocalBusiness', label: 'Local Business', desc: 'Physical business location with address and hours' },
    { id: 'Product', label: 'Product', desc: 'Products with pricing and reviews' },
    { id: 'FAQPage', label: 'FAQ Page', desc: 'Question and answer format' },
    { id: 'Article', label: 'Article', desc: 'Blog posts and articles' },
    { id: 'Organization', label: 'Organization', desc: 'Company information and contacts' },
    { id: 'Review', label: 'Review', desc: 'Customer reviews and ratings' },
  ]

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

  const toggleType = (id: string) => {
    setSelectedTypes(prev =>
      prev.includes(id) ? prev.filter(t => t !== id) : [...prev, id]
    )
  }

  const generate = async () => {
    if (!business) return
    setLoading(true)
    try {
      const res = await api.generateSchema({
        business_id: business.id,
        schema_types: selectedTypes.length > 0 ? selectedTypes : undefined,
      })
      setResult(res)
    } catch (err: any) {
      alert(err.message)
    } finally {
      setLoading(false)
    }
  }

  const copySnippet = (snippet: string, idx: number) => {
    navigator.clipboard.writeText(snippet)
    setCopiedIdx(idx)
    setTimeout(() => setCopiedIdx(null), 2000)
  }

  if (pageLoading) return <LoadingSpinner text="Loading..." />

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold text-gray-900 flex items-center space-x-2">
          <Code2 className="w-6 h-6 text-cyan-600" />
          <span>Structured Data Generator</span>
        </h1>
        <p className="mt-1 text-gray-500">
          Generate JSON-LD schema markup optimized for AI engine parsing
        </p>
      </div>

      {!business ? (
        <div className="card text-center py-8">
          <p className="text-gray-500">Add a business first from the Business Setup page.</p>
        </div>
      ) : (
        <>
          <div className="card space-y-4">
            <h3 className="font-semibold text-gray-900">Select Schema Types</h3>
            <p className="text-sm text-gray-500">
              Choose which schema types to generate, or leave empty for auto-detection based on your industry
            </p>
            <div className="grid grid-cols-2 md:grid-cols-3 gap-3">
              {schemaTypes.map((type) => (
                <button
                  key={type.id}
                  onClick={() => toggleType(type.id)}
                  className={`p-3 rounded-lg border text-left transition-colors ${
                    selectedTypes.includes(type.id)
                      ? 'border-cyan-300 bg-cyan-50'
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                >
                  <p className="font-medium text-sm text-gray-900">{type.label}</p>
                  <p className="text-xs text-gray-500 mt-1">{type.desc}</p>
                </button>
              ))}
            </div>
            <button onClick={generate} disabled={loading} className="btn-primary">
              {loading ? 'Generating...' : 'Generate Schema Markup'}
            </button>
          </div>

          {loading && <LoadingSpinner text="Generating structured data..." />}

          {result && !loading && (
            <>
              {/* Coverage */}
              <div className="card">
                <div className="flex items-center justify-between">
                  <div>
                    <h3 className="font-semibold text-gray-900">Schema Coverage</h3>
                    <p className="text-sm text-gray-500 mt-1">
                      {result.schemas.length} schema types generated
                    </p>
                  </div>
                  <div className="text-right">
                    <p className="text-2xl font-bold text-cyan-600">{result.overall_coverage}%</p>
                    <p className="text-xs text-gray-500">coverage</p>
                  </div>
                </div>
                {result.missing_schemas?.length > 0 && (
                  <div className="mt-3 flex flex-wrap gap-2">
                    <span className="text-xs text-gray-500">Not yet generated:</span>
                    {result.missing_schemas.map((s: string) => (
                      <span key={s} className="text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full">{s}</span>
                    ))}
                  </div>
                )}
              </div>

              {/* Schema results */}
              {result.schemas.map((schema: any, idx: number) => (
                <div key={idx} className="card">
                  <div className="flex items-center justify-between mb-4">
                    <div className="flex items-center space-x-3">
                      <h3 className="font-semibold text-gray-900">{schema.schema_type}</h3>
                      <span className={`score-badge ${
                        schema.validation_status === 'valid' ? 'bg-green-100 text-green-700' :
                        schema.validation_status === 'valid_with_warnings' ? 'bg-yellow-100 text-yellow-700' :
                        'bg-red-100 text-red-700'
                      }`}>
                        {schema.validation_status}
                      </span>
                    </div>
                    <button
                      onClick={() => copySnippet(schema.html_snippet, idx)}
                      className="btn-secondary text-sm flex items-center space-x-1"
                    >
                      {copiedIdx === idx ? (
                        <><CheckCircle className="w-4 h-4 text-green-500" /><span>Copied!</span></>
                      ) : (
                        <><Copy className="w-4 h-4" /><span>Copy HTML</span></>
                      )}
                    </button>
                  </div>

                  {/* JSON-LD preview */}
                  <pre className="bg-gray-900 text-green-400 p-4 rounded-lg overflow-auto max-h-64 text-xs">
                    {JSON.stringify(schema.json_ld, null, 2)}
                  </pre>

                  {/* Recommendations */}
                  {schema.recommendations?.length > 0 && (
                    <div className="mt-4 space-y-1">
                      <h4 className="text-xs font-semibold text-gray-500 uppercase">Recommendations</h4>
                      {schema.recommendations.map((rec: string, i: number) => (
                        <p key={i} className="text-sm text-gray-600 pl-3 border-l-2 border-cyan-200">{rec}</p>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </>
          )}
        </>
      )}
    </div>
  )
}
