import { useEffect } from 'react'

export default function CategoryDrawer({ config, data, onClose }) {
  // Close on Escape
  useEffect(() => {
    const handleEsc = (e) => { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', handleEsc)
    return () => window.removeEventListener('keydown', handleEsc)
  }, [onClose])

  // Prevent body scroll when drawer is open
  useEffect(() => {
    document.body.style.overflow = 'hidden'
    return () => { document.body.style.overflow = '' }
  }, [])

  if (!data) return null

  const { summary, key_insight, pain_points_list, sources } = data

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-black/60 backdrop-blur-sm z-50 animate-fade-in"
        onClick={onClose}
      />

      {/* Drawer panel */}
      <div className="fixed top-0 right-0 h-full w-full max-w-lg z-50 animate-slide-in-right">
        <div className="h-full bg-surface-800 border-l border-surface-200/10 flex flex-col overflow-hidden">
          {/* Header */}
          <div
            className="px-6 py-5 border-b border-surface-200/10 flex items-center justify-between"
            style={{ borderLeftColor: config.accentColor, borderLeftWidth: 4 }}
          >
            <div className="flex items-center gap-3">
              <span className="text-2xl">{config.icon}</span>
              <div>
                <h2 className="text-lg font-bold text-white">{config.title}</h2>
                <p className="text-xs text-surface-200/50">{data.count ?? 0} items analyzed</p>
              </div>
            </div>
            <button
              id={`drawer-close-${config.key}`}
              onClick={onClose}
              className="p-2 rounded-lg hover:bg-surface-200/10 transition-colors duration-200 text-surface-200/60 hover:text-white"
            >
              <svg className="w-5 h-5" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                <path strokeLinecap="round" strokeLinejoin="round" d="M6 18L18 6M6 6l12 12" />
              </svg>
            </button>
          </div>

          {/* Content */}
          <div className="flex-1 overflow-y-auto p-6 space-y-6">
            {/* Summary */}
            <section>
              <h3 className="text-sm font-semibold text-surface-200/50 uppercase tracking-wider mb-2">Summary</h3>
              <p className="text-sm text-surface-200/80 leading-relaxed">{summary}</p>
            </section>

            {/* Key Insight */}
            {key_insight && (
              <section>
                <div
                  className="rounded-xl p-4"
                  style={{
                    backgroundColor: `${config.accentColor}10`,
                    borderLeft: `3px solid ${config.accentColor}`,
                  }}
                >
                  <p className="text-sm font-semibold leading-relaxed" style={{ color: config.accentColor }}>
                    {key_insight}
                  </p>
                </div>
              </section>
            )}

            {/* Pain Points / Details */}
            {pain_points_list && pain_points_list.length > 0 && (
              <section>
                <h3 className="text-sm font-semibold text-surface-200/50 uppercase tracking-wider mb-3">Key Details</h3>
                <ul className="space-y-2">
                  {pain_points_list.map((point, i) => (
                    <li key={i} className="flex items-start gap-2.5 text-sm text-surface-200/70">
                      <span className="mt-1.5 w-1.5 h-1.5 rounded-full flex-shrink-0" style={{ backgroundColor: config.accentColor }} />
                      {point}
                    </li>
                  ))}
                </ul>
              </section>
            )}

            {/* Sources */}
            {sources && sources.length > 0 && (
              <section>
                <h3 className="text-sm font-semibold text-surface-200/50 uppercase tracking-wider mb-3">Sources</h3>
                <div className="space-y-2">
                  {sources.map((url, i) => (
                    <a
                      key={i}
                      href={url}
                      target="_blank"
                      rel="noopener noreferrer"
                      className="flex items-center gap-2 text-sm text-brand-400 hover:text-brand-300 transition-colors duration-200 group"
                    >
                      <svg className="w-4 h-4 flex-shrink-0" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
                        <path strokeLinecap="round" strokeLinejoin="round" d="M13.828 10.172a4 4 0 00-5.656 0l-4 4a4 4 0 105.656 5.656l1.102-1.101m-.758-4.899a4 4 0 005.656 0l4-4a4 4 0 00-5.656-5.656l-1.1 1.1" />
                      </svg>
                      <span className="truncate group-hover:underline">Source {i + 1} — {url.replace(/https?:\/\//, '').slice(0, 50)}</span>
                    </a>
                  ))}
                </div>
              </section>
            )}
          </div>

          {/* Footer */}
          <div className="px-6 py-4 border-t border-surface-200/10">
            <button
              onClick={onClose}
              className="w-full py-2.5 rounded-xl bg-surface-200/5 text-surface-200/60 text-sm font-medium hover:bg-surface-200/10 hover:text-white transition-all duration-200"
            >
              Close
            </button>
          </div>
        </div>
      </div>
    </>
  )
}
