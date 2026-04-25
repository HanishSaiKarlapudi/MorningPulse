export default function CategoryCard({ config, data, onClick }) {
  const count = data?.count ?? 0
  const summary = data?.summary ?? 'No data available for this category.'
  const preview = summary.length > 120 ? summary.slice(0, 120) + '…' : summary

  return (
    <button
      id={`card-${config.key}`}
      onClick={onClick}
      className={`w-full text-left glass rounded-2xl p-6 ${config.colorClass} hover:shadow-card-hover hover:scale-[1.02] transition-all duration-300 cursor-pointer group relative`}
    >
      {/* Badge */}
      {count > 0 && (
        <div
          className="absolute -top-2 -right-2 w-7 h-7 rounded-full flex items-center justify-center text-xs font-bold text-white badge-pulse shadow-lg"
          style={{ backgroundColor: config.accentColor }}
        >
          {count}
        </div>
      )}

      {/* Icon + Title */}
      <div className="flex items-center gap-3 mb-3">
        <span className="text-2xl card-icon">{config.icon}</span>
        <h3 className="text-base font-bold text-white group-hover:text-brand-300 transition-colors duration-200">
          {config.title}
        </h3>
      </div>

      {/* Preview */}
      <p className="text-sm text-surface-200/60 leading-relaxed">
        {preview}
      </p>

      {/* Expand hint */}
      <div className="mt-4 flex items-center gap-1 text-xs text-brand-400/60 group-hover:text-brand-400 transition-colors duration-200">
        <span>View details</span>
        <svg className="w-3.5 h-3.5 transform group-hover:translate-x-1 transition-transform duration-200" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
          <path strokeLinecap="round" strokeLinejoin="round" d="M9 5l7 7-7 7" />
        </svg>
      </div>
    </button>
  )
}
