const API_BASE = '/api'

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { 'Content-Type': 'application/json', ...options?.headers },
    ...options,
  })
  if (!res.ok) {
    const error = await res.json().catch(() => ({ detail: res.statusText }))
    throw new Error(error.detail || 'Request failed')
  }
  return res.json()
}

export const api = {
  // Business
  listBusinesses: () => request<any[]>('/businesses/'),
  createBusiness: (data: any) => request<any>('/businesses/', { method: 'POST', body: JSON.stringify(data) }),
  getBusiness: (id: number) => request<any>(`/businesses/${id}`),
  deleteBusiness: (id: number) => request<any>(`/businesses/${id}`, { method: 'DELETE' }),

  // Audit
  runAudit: (data: { business_id: number; engines?: string[] }) =>
    request<any>('/audit/run', { method: 'POST', body: JSON.stringify(data) }),
  auditHistory: (businessId: number) => request<any[]>(`/audit/history/${businessId}`),

  // Content
  optimizeContent: (data: any) =>
    request<any>('/content/optimize', { method: 'POST', body: JSON.stringify(data) }),
  generateContent: (data: any) =>
    request<any>('/content/generate', { method: 'POST', body: JSON.stringify(data) }),
  listSuggestions: (businessId: number) => request<any[]>(`/content/suggestions/${businessId}`),

  // Citations
  trackCitations: (data: { business_id: number; queries: string[]; engines?: string[] }) =>
    request<any>('/citations/track', { method: 'POST', body: JSON.stringify(data) }),
  citationHistory: (businessId: number) => request<any[]>(`/citations/history/${businessId}`),
  citationTrends: (businessId: number) => request<any[]>(`/citations/trends/${businessId}`),

  // Competitors
  analyzeCompetitors: (data: { business_id: number; competitor_urls: string[] }) =>
    request<any>('/competitors/analyze', { method: 'POST', body: JSON.stringify(data) }),
  listCompetitors: (businessId: number) => request<any[]>(`/competitors/${businessId}`),

  // Structured Data
  generateSchema: (data: { business_id: number; schema_types?: string[]; page_content?: string }) =>
    request<any>('/structured-data/generate', { method: 'POST', body: JSON.stringify(data) }),
  validateSchema: (data: { json_ld: any }) =>
    request<any>('/structured-data/validate', { method: 'POST', body: JSON.stringify(data) }),

  // Brand Authority
  calculateAuthority: (data: { business_id: number }) =>
    request<any>('/brand-authority/score', { method: 'POST', body: JSON.stringify(data) }),
}
