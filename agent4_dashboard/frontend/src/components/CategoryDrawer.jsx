import { useEffect } from 'react'
import {
  X,
  ArrowUpRight,
  FileText,
  BarChart3,
} from 'lucide-react'
import DrawerChatBar from './DrawerChatBar'

export default function CategoryDrawer({ config, data, onClose }) {
  // Close on Escape
  useEffect(() => {
    const handleEsc = (e) => { if (e.key === 'Escape') onClose() }
    window.addEventListener('keydown', handleEsc)
    return () => window.removeEventListener('keydown', handleEsc)
  }, [onClose])

  // Prevent body scroll when modal is open
  useEffect(() => {
    document.body.style.overflow = 'hidden'
    return () => { document.body.style.overflow = '' }
  }, [])

  if (!data) return null

  const items = data.items || []
  const overallSummary = data.summary || ''

  return (
    <>
      {/* Backdrop */}
      <div
        className="fixed inset-0 bg-black/70 backdrop-blur-md z-50 animate-fade-in"
        onClick={onClose}
      />

      {/* Centered Modal */}
      <div className="fixed inset-0 z-50 flex items-center justify-center p-4 sm:p-6 pointer-events-none">
        <div
          className="pointer-events-auto w-full max-w-2xl max-h-[85vh] bg-[#0c1222] border border-white/[0.08] rounded-2xl flex flex-col overflow-hidden shadow-2xl shadow-black/50"
          style={{
            animation: 'modal-pop 0.3s cubic-bezier(0.16, 1, 0.3, 1) forwards',
          }}
        >
          {/* Header */}
          <div
            className="px-6 py-5 border-b border-white/[0.06] flex items-center justify-between flex-shrink-0"
            style={{ borderLeftColor: config.accentColor, borderLeftWidth: 4 }}
          >
            <div className="flex items-center gap-3">
              <div
                className="w-10 h-10 rounded-xl flex items-center justify-center"
                style={{ backgroundColor: `${config.accentColor}15` }}
              >
                <span className="text-xl">{config.icon}</span>
              </div>
              <div>
                <h2 className="text-lg font-bold text-white">{config.title}</h2>
                <p className="text-xs text-slate-500 font-medium">{data.count ?? 0} items analyzed</p>
              </div>
            </div>
            <button
              id={`drawer-close-${config.key}`}
              onClick={onClose}
              className="p-2 rounded-lg hover:bg-white/[0.05] transition-colors duration-200 text-slate-500 hover:text-white"
            >
              <X className="w-5 h-5" />
            </button>
          </div>

          {/* Content — scrollable */}
          <div className="flex-1 overflow-y-auto p-6 space-y-4">

            {/* ── AI Chatbot (TOP) ── */}
            <DrawerChatBar
              categoryKey={config.key}
              categoryData={data}
              accentColor={config.accentColor}
              categoryTitle={config.title}
            />

            {/* Divider after chat */}
            <div className="h-px bg-white/[0.04]" />

            {/* Overall Summary (brief) */}
            {overallSummary && items.length > 0 && (
              <div className="mb-2">
                <div className="flex items-center gap-2 mb-2.5">
                  <BarChart3 className="w-4 h-4 text-slate-500" />
                  <h3 className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Overview</h3>
                </div>
                <p className="text-sm text-slate-400 leading-relaxed">
                  {overallSummary.length > 200 ? overallSummary.slice(0, 200) + '…' : overallSummary}
                </p>
              </div>
            )}

            {/* Divider */}
            {items.length > 0 && <div className="h-px bg-white/[0.04]" />}

            {/* Per-Post Summaries */}
            {items.length > 0 && (
              <div>
                <div className="flex items-center gap-2 mb-4">
                  <FileText className="w-4 h-4 text-slate-500" />
                  <h3 className="text-xs font-semibold text-slate-500 uppercase tracking-wider">
                    Detailed Insights ({items.length})
                  </h3>
                </div>
                <ul className="space-y-3">
                  {items.map((item, i) => (
                    <li
                      key={i}
                      className="group flex items-start gap-3 p-3 rounded-xl hover:bg-white/[0.02] transition-colors duration-200"
                    >
                      {/* Accent dot */}
                      <span
                        className="mt-1.5 w-2 h-2 rounded-full flex-shrink-0"
                        style={{ backgroundColor: config.accentColor }}
                      />

                      {/* Summary text */}
                      <div className="flex-1 min-w-0">
                        <p className="text-sm text-slate-300 leading-relaxed">
                          {item.summary}
                          {/* Inline source link arrow */}
                          {item.url && (
                            <a
                              href={item.url}
                              target="_blank"
                              rel="noopener noreferrer"
                              className="inline-flex items-center ml-1.5 text-brand-400 hover:text-brand-300 transition-colors duration-200"
                              title={`View on ${item.source || 'source'}`}
                              onClick={(e) => e.stopPropagation()}
                            >
                              <ArrowUpRight className="w-3.5 h-3.5" />
                            </a>
                          )}
                        </p>
                        {item.source && (
                          <span className="text-[11px] text-slate-600 mt-1 inline-block">
                            via {item.source}
                          </span>
                        )}
                      </div>
                    </li>
                  ))}
                </ul>
              </div>
            )}

            {/* Empty state */}
            {items.length === 0 && !overallSummary && (
              <div className="text-center py-12">
                <p className="text-sm text-slate-500">No detailed items available for this category.</p>
              </div>
            )}

            {/* Fallback: show old-style summary if no items but has summary */}
            {items.length === 0 && overallSummary && (
              <div>
                <div className="flex items-center gap-2 mb-3">
                  <FileText className="w-4 h-4 text-slate-500" />
                  <h3 className="text-xs font-semibold text-slate-500 uppercase tracking-wider">Summary</h3>
                </div>
                <p className="text-sm text-slate-300 leading-relaxed">{overallSummary}</p>
              </div>
            )}
          </div>

          {/* Footer */}
          <div className="px-6 py-4 border-t border-white/[0.06] flex-shrink-0">
            <button
              onClick={onClose}
              className="w-full py-3 rounded-xl bg-white/[0.03] text-slate-400 text-sm font-medium hover:bg-white/[0.06] hover:text-white transition-all duration-200 border border-white/[0.04]"
            >
              Close
            </button>
          </div>
        </div>
      </div>
    </>
  )
}
