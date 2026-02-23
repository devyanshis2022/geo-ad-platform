import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { Building2, Plus, X } from 'lucide-react'
import { api } from '../api/client'

export default function BusinessSetup() {
  const navigate = useNavigate()
  const [form, setForm] = useState({
    name: '',
    url: '',
    industry: '',
    description: '',
    location: '',
  })
  const [keywords, setKeywords] = useState<string[]>([])
  const [keywordInput, setKeywordInput] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')

  const addKeyword = () => {
    const kw = keywordInput.trim()
    if (kw && !keywords.includes(kw)) {
      setKeywords([...keywords, kw])
      setKeywordInput('')
    }
  }

  const removeKeyword = (kw: string) => {
    setKeywords(keywords.filter((k) => k !== kw))
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    setError('')

    if (!form.name || !form.url) {
      setError('Business name and URL are required')
      return
    }

    setLoading(true)
    try {
      await api.createBusiness({
        ...form,
        target_keywords: keywords.length > 0 ? keywords : undefined,
      })
      navigate('/')
    } catch (err: any) {
      setError(err.message || 'Failed to create business')
    } finally {
      setLoading(false)
    }
  }

  const industries = [
    'Restaurant', 'Retail', 'Healthcare', 'Technology', 'Consulting',
    'Education', 'Real Estate', 'Financial Services', 'Marketing',
    'Legal', 'Construction', 'Fitness', 'Beauty & Wellness', 'Automotive',
  ]

  return (
    <div className="max-w-2xl mx-auto">
      <div className="flex items-center space-x-3 mb-8">
        <div className="p-2.5 rounded-lg bg-primary-50 text-primary-600">
          <Building2 className="w-6 h-6" />
        </div>
        <div>
          <h1 className="text-2xl font-bold text-gray-900">Add Your Business</h1>
          <p className="text-gray-500">Enter your business details to get started with GEO</p>
        </div>
      </div>

      {error && (
        <div className="mb-6 p-3 bg-red-50 border border-red-200 rounded-lg text-sm text-red-700">
          {error}
        </div>
      )}

      <form onSubmit={handleSubmit} className="card space-y-6">
        {/* Name */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Business Name *
          </label>
          <input
            type="text"
            className="input"
            placeholder="Acme Digital Marketing"
            value={form.name}
            onChange={(e) => setForm({ ...form, name: e.target.value })}
          />
        </div>

        {/* URL */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Website URL *
          </label>
          <input
            type="url"
            className="input"
            placeholder="https://www.example.com"
            value={form.url}
            onChange={(e) => setForm({ ...form, url: e.target.value })}
          />
        </div>

        {/* Industry */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Industry
          </label>
          <select
            className="input"
            value={form.industry}
            onChange={(e) => setForm({ ...form, industry: e.target.value })}
          >
            <option value="">Select industry...</option>
            {industries.map((ind) => (
              <option key={ind} value={ind}>{ind}</option>
            ))}
          </select>
        </div>

        {/* Description */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Business Description
          </label>
          <textarea
            className="textarea"
            placeholder="Describe what your business does, your target audience, and key services..."
            rows={3}
            value={form.description}
            onChange={(e) => setForm({ ...form, description: e.target.value })}
          />
        </div>

        {/* Location */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Location
          </label>
          <input
            type="text"
            className="input"
            placeholder="San Francisco, CA"
            value={form.location}
            onChange={(e) => setForm({ ...form, location: e.target.value })}
          />
        </div>

        {/* Keywords */}
        <div>
          <label className="block text-sm font-medium text-gray-700 mb-1">
            Target Keywords
          </label>
          <p className="text-xs text-gray-500 mb-2">
            Keywords you want AI engines to associate with your business
          </p>
          <div className="flex space-x-2">
            <input
              type="text"
              className="input flex-1"
              placeholder="e.g., digital marketing agency"
              value={keywordInput}
              onChange={(e) => setKeywordInput(e.target.value)}
              onKeyDown={(e) => e.key === 'Enter' && (e.preventDefault(), addKeyword())}
            />
            <button type="button" onClick={addKeyword} className="btn-secondary">
              <Plus className="w-4 h-4" />
            </button>
          </div>
          {keywords.length > 0 && (
            <div className="flex flex-wrap gap-2 mt-3">
              {keywords.map((kw) => (
                <span
                  key={kw}
                  className="inline-flex items-center space-x-1 bg-primary-50 text-primary-700 px-2.5 py-1 rounded-full text-sm"
                >
                  <span>{kw}</span>
                  <button type="button" onClick={() => removeKeyword(kw)}>
                    <X className="w-3 h-3" />
                  </button>
                </span>
              ))}
            </div>
          )}
        </div>

        <div className="pt-4 border-t border-gray-100 flex justify-end space-x-3">
          <button
            type="button"
            onClick={() => navigate('/')}
            className="btn-secondary"
          >
            Cancel
          </button>
          <button
            type="submit"
            disabled={loading}
            className="btn-primary"
          >
            {loading ? 'Adding...' : 'Add Business & Start GEO'}
          </button>
        </div>
      </form>
    </div>
  )
}
