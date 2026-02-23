interface ScoreGaugeProps {
  score: number
  label: string
  size?: 'sm' | 'md' | 'lg'
}

export default function ScoreGauge({ score, label, size = 'md' }: ScoreGaugeProps) {
  const getColor = (s: number) => {
    if (s >= 80) return { ring: 'text-green-500', bg: 'text-green-50', label: 'Excellent' }
    if (s >= 60) return { ring: 'text-blue-500', bg: 'text-blue-50', label: 'Good' }
    if (s >= 40) return { ring: 'text-yellow-500', bg: 'text-yellow-50', label: 'Fair' }
    if (s >= 20) return { ring: 'text-orange-500', bg: 'text-orange-50', label: 'Poor' }
    return { ring: 'text-red-500', bg: 'text-red-50', label: 'Critical' }
  }

  const dimensions = {
    sm: { size: 80, stroke: 6, fontSize: 'text-lg', labelSize: 'text-xs' },
    md: { size: 120, stroke: 8, fontSize: 'text-2xl', labelSize: 'text-sm' },
    lg: { size: 160, stroke: 10, fontSize: 'text-3xl', labelSize: 'text-base' },
  }

  const d = dimensions[size]
  const radius = (d.size - d.stroke) / 2
  const circumference = 2 * Math.PI * radius
  const offset = circumference - (score / 100) * circumference
  const colors = getColor(score)

  return (
    <div className="flex flex-col items-center">
      <div className="relative" style={{ width: d.size, height: d.size }}>
        <svg className="transform -rotate-90" width={d.size} height={d.size}>
          <circle
            cx={d.size / 2}
            cy={d.size / 2}
            r={radius}
            stroke="currentColor"
            strokeWidth={d.stroke}
            fill="none"
            className="text-gray-100"
          />
          <circle
            cx={d.size / 2}
            cy={d.size / 2}
            r={radius}
            stroke="currentColor"
            strokeWidth={d.stroke}
            fill="none"
            strokeLinecap="round"
            strokeDasharray={circumference}
            strokeDashoffset={offset}
            className={`${colors.ring} transition-all duration-1000 ease-out`}
          />
        </svg>
        <div className="absolute inset-0 flex flex-col items-center justify-center">
          <span className={`${d.fontSize} font-bold text-gray-900`}>{Math.round(score)}</span>
        </div>
      </div>
      <p className={`mt-2 ${d.labelSize} font-medium text-gray-600`}>{label}</p>
      <span className={`score-badge mt-1 ${
        score >= 60 ? 'bg-green-100 text-green-700' : score >= 40 ? 'bg-yellow-100 text-yellow-700' : 'bg-red-100 text-red-700'
      }`}>
        {colors.label}
      </span>
    </div>
  )
}
