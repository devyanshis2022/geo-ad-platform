import { AlertTriangle, CheckCircle, Info, XCircle } from 'lucide-react'

interface Finding {
  category: string
  severity: string
  message: string
}

interface Recommendation {
  priority: string
  action: string
}

interface FindingsListProps {
  findings: Finding[]
  recommendations: Recommendation[]
}

export default function FindingsList({ findings, recommendations }: FindingsListProps) {
  const severityIcon = (severity: string) => {
    switch (severity) {
      case 'good': return <CheckCircle className="w-5 h-5 text-green-500" />
      case 'warning': return <AlertTriangle className="w-5 h-5 text-yellow-500" />
      case 'error': return <XCircle className="w-5 h-5 text-red-500" />
      case 'critical': return <XCircle className="w-5 h-5 text-red-600" />
      default: return <Info className="w-5 h-5 text-blue-500" />
    }
  }

  const priorityBadge = (priority: string) => {
    const colors: Record<string, string> = {
      critical: 'bg-red-100 text-red-700',
      high: 'bg-orange-100 text-orange-700',
      medium: 'bg-yellow-100 text-yellow-700',
      low: 'bg-gray-100 text-gray-600',
    }
    return (
      <span className={`score-badge ${colors[priority] || colors.medium}`}>
        {priority}
      </span>
    )
  }

  return (
    <div className="space-y-6">
      {/* Findings */}
      <div>
        <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-3">Findings</h3>
        <div className="space-y-2">
          {findings.map((f, i) => (
            <div key={i} className="flex items-start space-x-3 p-3 rounded-lg bg-gray-50">
              {severityIcon(f.severity)}
              <div className="flex-1">
                <span className="text-sm text-gray-700">{f.message}</span>
                <span className="ml-2 text-xs text-gray-400">{f.category}</span>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Recommendations */}
      <div>
        <h3 className="text-sm font-semibold text-gray-500 uppercase tracking-wider mb-3">Recommendations</h3>
        <div className="space-y-2">
          {recommendations.map((r, i) => (
            <div key={i} className="flex items-start space-x-3 p-3 rounded-lg border border-gray-100">
              <div className="mt-0.5">{priorityBadge(r.priority)}</div>
              <span className="text-sm text-gray-700 flex-1">{r.action}</span>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}
