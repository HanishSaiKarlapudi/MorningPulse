import { FlippingCard } from './ui/FlippingCard'
import {
  Building2,
  AlertTriangle,
  Rocket,
  ExternalLink,
  ChevronRight,
  Eye,
  Lightbulb,
  TrendingUp,
} from 'lucide-react'

const ICON_MAP = {
  competitor_updates: Building2,
  user_pain_points: AlertTriangle,
  tech_trends: Rocket,
}

const ACCENT_GRADIENTS = {
  competitor_updates: 'from-amber-500 to-orange-600',
  user_pain_points: 'from-rose-500 to-pink-600',
  tech_trends: 'from-cyan-400 to-blue-600',
}

const ACCENT_COLORS = {
  competitor_updates: {
    bg: 'bg-amber-500/10',
    border: 'border-amber-500/30',
    text: 'text-amber-400',
    badge: 'bg-gradient-to-r from-amber-500 to-orange-500',
    glow: 'shadow-amber-500/25',
    icon: 'text-amber-400',
    ring: 'ring-amber-500/20',
  },
  user_pain_points: {
    bg: 'bg-rose-500/10',
    border: 'border-rose-500/30',
    text: 'text-rose-400',
    badge: 'bg-gradient-to-r from-rose-500 to-pink-500',
    glow: 'shadow-rose-500/25',
    icon: 'text-rose-400',
    ring: 'ring-rose-500/20',
  },
  tech_trends: {
    bg: 'bg-cyan-500/10',
    border: 'border-cyan-500/30',
    text: 'text-cyan-400',
    badge: 'bg-gradient-to-r from-cyan-400 to-blue-500',
    glow: 'shadow-cyan-500/25',
    icon: 'text-cyan-400',
    ring: 'ring-cyan-500/20',
  },
}

export default function CategoryFlipCard({ config, data, viewed, onView }) {
  const count = data?.count ?? 0
  const summary = data?.summary ?? 'No data available for this category.'
  const preview = summary.length > 100 ? summary.slice(0, 100) + '…' : summary
  const keyInsight = data?.key_insight ?? ''
  const painPoints = data?.pain_points_list ?? []

  const IconComponent = ICON_MAP[config.key] || Rocket
  const colors = ACCENT_COLORS[config.key]
  const gradient = ACCENT_GRADIENTS[config.key]

  const frontContent = (
    <div className="flex flex-col h-full w-full p-5 relative">
      {/* Notification Badge — hidden after viewing */}
      {count > 0 && !viewed && (
        <div
          className={`absolute -top-1 -right-1 min-w-[28px] h-7 px-2 rounded-full flex items-center justify-center text-xs font-bold text-white ${colors.badge} shadow-lg ${colors.glow} badge-pulse z-10`}
        >
          {count}
        </div>
      )}

      {/* Icon + Title */}
      <div className="flex items-center gap-3 mb-4">
        <div className={`w-10 h-10 rounded-xl ${colors.bg} ${colors.border} border flex items-center justify-center`}>
          <IconComponent className={`w-5 h-5 ${colors.icon}`} />
        </div>
        <h3 className="text-[15px] font-bold text-white">{config.title}</h3>
      </div>

      {/* Summary Preview */}
      <p className="text-[13px] text-slate-400 leading-relaxed flex-1">
        {preview}
      </p>

      {/* Hover Hint */}
      <div className="mt-4 flex items-center justify-between">
        <span className="text-xs text-slate-500 flex items-center gap-1.5">
          <Eye className="w-3.5 h-3.5" />
          Hover to reveal insights
        </span>
        <ChevronRight className="w-4 h-4 text-slate-600 group-hover/flipping-card:translate-x-1 transition-transform" />
      </div>
    </div>
  )

  const backContent = (
    <div className="flex flex-col h-full w-full p-5 overflow-hidden">
      {/* Back Header */}
      <div className="flex items-center gap-2 mb-3">
        <Lightbulb className={`w-4 h-4 ${colors.icon}`} />
        <h4 className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
          Key Insights
        </h4>
      </div>

      {/* Key Insight */}
      {keyInsight && (
        <div className={`rounded-lg p-3 ${colors.bg} border ${colors.border} mb-3`}>
          <p className={`text-xs leading-relaxed ${colors.text} font-medium`}>
            {keyInsight.replace('Key Insight: ', '')}
          </p>
        </div>
      )}

      {/* Pain Points */}
      {painPoints.length > 0 && (
        <ul className="space-y-1.5 flex-1 overflow-y-auto pr-1">
          {painPoints.slice(0, 3).map((point, i) => (
            <li key={i} className="flex items-start gap-2 text-xs text-slate-400">
              <span className={`mt-1 w-1.5 h-1.5 rounded-full flex-shrink-0 bg-gradient-to-r ${gradient}`} />
              <span className="leading-relaxed">{point.length > 60 ? point.slice(0, 60) + '…' : point}</span>
            </li>
          ))}
        </ul>
      )}

      {/* View Full Details Button */}
      <button
        onClick={(e) => {
          e.stopPropagation()
          onView()
        }}
        className={`mt-3 w-full py-2.5 rounded-xl bg-gradient-to-r ${gradient} text-white text-xs font-semibold flex items-center justify-center gap-2 hover:opacity-90 transition-opacity shadow-lg ${colors.glow}`}
      >
        <ExternalLink className="w-3.5 h-3.5" />
        View Full Details
      </button>
    </div>
  )

  return (
    <FlippingCard
      height={280}
      frontContent={frontContent}
      backContent={backContent}
    />
  )
}
