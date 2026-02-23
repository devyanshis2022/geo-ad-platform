export interface Business {
  id: number
  name: string
  url: string
  industry?: string
  description?: string
  location?: string
  target_keywords?: string[]
  geo_score: number
}

export interface AuditReport {
  id: number
  business_id: number
  overall_score: number
  ai_visibility_score: number
  content_quality_score: number
  structured_data_score: number
  authority_score: number
  findings?: Finding[]
  recommendations?: Recommendation[]
  ai_engines_checked?: string[]
}

export interface Finding {
  category: string
  severity: 'good' | 'warning' | 'error' | 'critical'
  message: string
}

export interface Recommendation {
  priority: 'low' | 'medium' | 'high' | 'critical'
  action: string
}

export interface ContentSuggestion {
  id: number
  business_id: number
  content_type: string
  title?: string
  original_content?: string
  optimized_content?: string
  optimization_notes?: OptimizationNote[]
  geo_score_before: number
  geo_score_after: number
  target_queries?: string[]
}

export interface OptimizationNote {
  type: string
  severity: 'info' | 'warning' | 'error'
  message: string
}

export interface Citation {
  id: number
  business_id: number
  ai_engine: string
  query: string
  cited: number
  position?: number
  snippet?: string
  url_cited?: string
}

export interface CitationTrend {
  id: number
  business_id: number
  period: string
  total_queries_checked: number
  total_citations: number
  citation_rate: number
  engines_breakdown?: Record<string, unknown>
}

export interface Competitor {
  id: number
  business_id: number
  competitor_name: string
  competitor_url: string
  geo_score: number
  citation_rate: number
  strengths?: { area: string; description: string; value: unknown }[]
  weaknesses?: { area: string; description: string; value: unknown }[]
  comparison_data?: Record<string, unknown>
}

export interface SchemaResult {
  schema_type: string
  json_ld: Record<string, unknown>
  html_snippet: string
  validation_status: string
  recommendations: string[]
}

export interface AuthoritySignal {
  source: string
  signal_type: string
  score: number
  details: string
  url?: string
}

export interface AuthorityResponse {
  overall_score: number
  trust_score: number
  expertise_score: number
  prominence_score: number
  signals: AuthoritySignal[]
  recommendations: { category: string; priority: string; action: string }[]
  score_breakdown: Record<string, {
    score: number
    weight: number
    weighted_score: number
    signals_count: number
  }>
}
