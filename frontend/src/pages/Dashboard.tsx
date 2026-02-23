import { useState, useEffect } from 'react'
import { Link } from 'react-router-dom'
import {
  Search, FileText, Quote, Users, Code2, Shield,
  TrendingUp, ArrowRight, AlertCircle
} from 'lucide-react'
import ScoreGauge from '../components/ScoreGauge'
import { api } from '../api/client'
import type { Business } from '../types'

export default function Dashboard() {
  const [business, setBusiness] = useState<Business | null>(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState('')

  useEffect(() => {
    loadBusiness()
  }, [])

  const loadBusiness = async () => {
    try {
      const businesses = await api.listBusinesses()
      if (businesses.length > 0) {
        setBusiness(businesses[0])
      }
    } catch {
      setError('Could not connect to backend')
    } finally {
      setLoading(false)
    }
  }

  const features = [
    {
      to: '/audit',
      icon: Search,
      title: 'AI Visibility Audit',
      description: 'Analyze how AI engines see your website',
      color: 'bg-blue-50 text-blue-600',
    },
    {
      to: '/content',
      icon: FileText,
      title: 'Content Optimizer',
      description: 'Generate content AI engines love to cite',
      color: 'bg-purple-50 text-purple-600',
    },
    {
      to: '/citations',
      icon: Quote,
      title: 'Citation Tracker',
      description: 'Monitor when AI engines mention you',
      color: 'bg-green-50 text-green-600',
    },
    {
      to: '/competitors',
      icon: Users,
      title: 'Competitor Analysis',
      description: 'Compare GEO performance vs competitors',
      color: 'bg-orange-50 text-orange-600',
    },
    {
      to: '/structured-data',
      icon: Code2,
      title: 'Structured Data',
      description: 'Generate schema markup for AI crawlers',
      color: 'bg-cyan-50 text-cyan-600',
    },
    {
      to: '/brand-authority',
      icon: Shield,
      title: 'Brand Authority',
      description: 'Score your trust and expertise signals',
      color: 'bg-pink-50 text-pink-600',
    },
  ]

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-pulse text-gray-400">Loading...</div>
      </div>
    )
  }

  return (
    <div className="space-y-8">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-900">
          GEO Dashboard
        </h1>
        <p className="mt-1 text-gray-500">
          Optimize your presence across AI-powered search engines
        </p>
      </div>

      {error && (
        <div className="card border-yellow-200 bg-yellow-50 flex items-start space-x-3">
          <AlertCircle className="w-5 h-5 text-yellow-600 mt-0.5" />
          <div>
            <p className="text-sm font-medium text-yellow-800">Backend not connected</p>
            <p className="text-sm text-yellow-700 mt-1">
              Start the backend server to enable all features. Run: <code className="bg-yellow-100 px-1 rounded">cd backend && uvicorn app.main:app --reload</code>
            </p>
          </div>
        </div>
      )}

      {/* Business overview or setup prompt */}
      {business ? (
        <div className="card">
          <div className="flex items-center justify-between">
            <div>
              <h2 className="text-lg font-semibold text-gray-900">{business.name}</h2>
              <p className="text-sm text-gray-500">{business.url}</p>
              {business.industry && (
                <span className="inline-block mt-1 text-xs bg-gray-100 text-gray-600 px-2 py-0.5 rounded-full">
                  {business.industry}
                </span>
              )}
            </div>
            <ScoreGauge score={business.geo_score} label="GEO Score" size="md" />
          </div>
        </div>
      ) : (
        <div className="card text-center py-10">
          <TrendingUp className="w-12 h-12 text-primary-400 mx-auto" />
          <h2 className="mt-4 text-lg font-semibold text-gray-900">Get Started</h2>
          <p className="mt-2 text-gray-500 max-w-md mx-auto">
            Add your business to start optimizing for generative AI search engines
          </p>
          <Link to="/setup" className="btn-primary inline-block mt-4">
            Add Your Business
          </Link>
        </div>
      )}

      {/* Feature cards */}
      <div>
        <h2 className="text-lg font-semibold text-gray-900 mb-4">GEO Tools</h2>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {features.map((feature) => (
            <Link
              key={feature.to}
              to={feature.to}
              className="card hover:shadow-md transition-shadow group"
            >
              <div className="flex items-start justify-between">
                <div className={`p-2.5 rounded-lg ${feature.color}`}>
                  <feature.icon className="w-5 h-5" />
                </div>
                <ArrowRight className="w-4 h-4 text-gray-300 group-hover:text-primary-500 transition-colors" />
              </div>
              <h3 className="mt-4 font-semibold text-gray-900">{feature.title}</h3>
              <p className="mt-1 text-sm text-gray-500">{feature.description}</p>
            </Link>
          ))}
        </div>
      </div>

      {/* What is GEO */}
      <div className="card bg-gradient-to-br from-primary-50 to-purple-50 border-primary-100">
        <h2 className="text-lg font-semibold text-primary-900">What is Generative Engine Optimization?</h2>
        <p className="mt-2 text-sm text-primary-800 leading-relaxed">
          GEO is the practice of optimizing your digital presence so that AI-powered search engines
          — like ChatGPT, Google AI Overview, Perplexity, and Microsoft Copilot — accurately reference
          and recommend your business. Unlike traditional SEO, GEO focuses on making your content
          quotable, authoritative, and structured for AI comprehension.
        </p>
        <div className="mt-4 grid grid-cols-2 md:grid-cols-4 gap-4">
          {[
            { label: 'Quotable Content', desc: 'Clear, citable statements' },
            { label: 'Structured Data', desc: 'JSON-LD schema markup' },
            { label: 'Authority Signals', desc: 'E-E-A-T for AI engines' },
            { label: 'Citation Tracking', desc: 'Monitor AI mentions' },
          ].map((item) => (
            <div key={item.label} className="text-center">
              <p className="text-sm font-semibold text-primary-900">{item.label}</p>
              <p className="text-xs text-primary-600 mt-1">{item.desc}</p>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
