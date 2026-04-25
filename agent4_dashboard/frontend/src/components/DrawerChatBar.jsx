import { useState, useRef, useEffect } from 'react'
import { MessageSquare, Send, Loader2, Bot, User, Sparkles } from 'lucide-react'

/**
 * DrawerChatBar — A compact chatbot scoped to a specific category.
 *
 * @param {object}  props
 * @param {string}  props.categoryKey   e.g. "competitor_updates"
 * @param {object}  props.categoryData  The full category data object
 * @param {string}  props.accentColor   Hex color for theming
 * @param {string}  props.categoryTitle e.g. "Competitor Updates"
 */
export default function DrawerChatBar({
  categoryKey,
  categoryData,
  accentColor,
  categoryTitle,
}) {
  const [input, setInput] = useState('')
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)
  const [expanded, setExpanded] = useState(false)
  const messagesEndRef = useRef(null)
  const inputRef = useRef(null)

  // Auto-scroll to bottom when new messages arrive
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }, [messages, loading])

  // Focus input when expanded
  useEffect(() => {
    if (expanded) {
      setTimeout(() => inputRef.current?.focus(), 200)
    }
  }, [expanded])

  const handleSend = async () => {
    const question = input.trim()
    if (!question || loading) return

    setInput('')
    setExpanded(true)

    const newMessages = [...messages, { role: 'user', text: question }]
    // Keep last 4 exchanges (8 messages)
    if (newMessages.length > 8) newMessages.splice(0, newMessages.length - 8)
    setMessages(newMessages)
    setLoading(true)

    try {
      const res = await fetch('/api/chat/category', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          question,
          category: categoryKey,
          category_data: categoryData,
        }),
      })

      if (!res.ok) throw new Error('Failed to get response')
      const data = await res.json()

      setMessages((prev) => {
        const updated = [...prev, { role: 'assistant', text: data.answer }]
        if (updated.length > 8) updated.splice(0, updated.length - 8)
        return updated
      })
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        {
          role: 'assistant',
          text: "Sorry, I couldn't process that right now. Please try again.",
        },
      ])
    } finally {
      setLoading(false)
    }
  }

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault()
      handleSend()
    }
  }

  const accentLight = `${accentColor}20`
  const accentMed = `${accentColor}35`

  return (
    <div className="relative">
      {/* Chat section */}
      <div
        className="rounded-2xl overflow-hidden transition-all duration-300"
        style={{
          border: `1px solid ${accentColor}15`,
          background: 'rgba(255,255,255,0.015)',
        }}
      >
        {/* Header bar — always visible */}
        <button
          onClick={() => setExpanded(!expanded)}
          className="w-full px-4 py-3 flex items-center gap-2.5 hover:bg-white/[0.02] transition-colors duration-200"
        >
          <div
            className="w-7 h-7 rounded-lg flex items-center justify-center"
            style={{ background: accentLight }}
          >
            <Sparkles className="w-3.5 h-3.5" style={{ color: accentColor }} />
          </div>
          <div className="flex-1 text-left">
            <span className="text-xs font-semibold text-slate-400">
              Ask about {categoryTitle}
            </span>
          </div>
          <span className="text-[10px] text-slate-600 font-medium px-2 py-1 rounded-md bg-white/[0.03]">
            AI
          </span>
        </button>

        {/* Expandable chat area */}
        <div
          className="transition-all duration-300 overflow-hidden"
          style={{
            maxHeight: expanded ? '320px' : '0px',
            opacity: expanded ? 1 : 0,
          }}
        >
          {/* Messages */}
          {messages.length > 0 && (
            <div className="px-4 pb-2 max-h-48 overflow-y-auto space-y-2.5 scrollbar-thin">
              {messages.map((msg, i) => (
                <div
                  key={i}
                  className={`flex ${
                    msg.role === 'user' ? 'justify-end' : 'justify-start'
                  } animate-fade-in`}
                >
                  <div className="flex items-start gap-1.5 max-w-[88%]">
                    {msg.role === 'assistant' && (
                      <div
                        className="w-5 h-5 rounded-md flex items-center justify-center flex-shrink-0 mt-0.5"
                        style={{ background: accentLight }}
                      >
                        <Bot
                          className="w-3 h-3"
                          style={{ color: accentColor }}
                        />
                      </div>
                    )}
                    <div
                      className={`px-3 py-2 rounded-xl text-xs leading-relaxed ${
                        msg.role === 'user'
                          ? 'rounded-br-sm text-slate-200'
                          : 'rounded-bl-sm text-slate-300 bg-white/[0.03] border border-white/[0.04]'
                      }`}
                      style={
                        msg.role === 'user'
                          ? { background: accentMed }
                          : undefined
                      }
                    >
                      {msg.text}
                    </div>
                    {msg.role === 'user' && (
                      <div className="w-5 h-5 rounded-md bg-slate-700/50 flex items-center justify-center flex-shrink-0 mt-0.5">
                        <User className="w-3 h-3 text-slate-400" />
                      </div>
                    )}
                  </div>
                </div>
              ))}

              {/* Typing indicator */}
              {loading && (
                <div className="flex justify-start animate-fade-in">
                  <div className="flex items-start gap-1.5">
                    <div
                      className="w-5 h-5 rounded-md flex items-center justify-center flex-shrink-0"
                      style={{ background: accentLight }}
                    >
                      <Bot
                        className="w-3 h-3"
                        style={{ color: accentColor }}
                      />
                    </div>
                    <div className="bg-white/[0.03] px-3 py-2 rounded-xl rounded-bl-sm border border-white/[0.04]">
                      <div className="flex gap-1">
                        <div
                          className="w-1.5 h-1.5 rounded-full animate-bounce"
                          style={{
                            backgroundColor: accentColor,
                            animationDelay: '0ms',
                          }}
                        />
                        <div
                          className="w-1.5 h-1.5 rounded-full animate-bounce"
                          style={{
                            backgroundColor: accentColor,
                            animationDelay: '150ms',
                          }}
                        />
                        <div
                          className="w-1.5 h-1.5 rounded-full animate-bounce"
                          style={{
                            backgroundColor: accentColor,
                            animationDelay: '300ms',
                          }}
                        />
                      </div>
                    </div>
                  </div>
                </div>
              )}

              <div ref={messagesEndRef} />
            </div>
          )}

          {/* Empty state prompt */}
          {messages.length === 0 && (
            <div className="px-4 pb-2">
              <div className="flex flex-wrap gap-1.5">
                {getSuggestedQuestions(categoryKey).map((q, i) => (
                  <button
                    key={i}
                    onClick={() => {
                      setInput(q)
                      setTimeout(() => inputRef.current?.focus(), 50)
                    }}
                    className="text-[10px] text-slate-500 px-2.5 py-1.5 rounded-lg bg-white/[0.02] border border-white/[0.04] hover:bg-white/[0.05] hover:text-slate-300 transition-colors duration-200"
                  >
                    {q}
                  </button>
                ))}
              </div>
            </div>
          )}

          {/* Input */}
          <div className="px-4 pb-3 pt-2">
            <div className="flex gap-2">
              <input
                ref={inputRef}
                id={`drawer-chat-input-${categoryKey}`}
                type="text"
                value={input}
                onChange={(e) => setInput(e.target.value)}
                onKeyDown={handleKeyDown}
                onFocus={() => setExpanded(true)}
                placeholder={`Ask about ${categoryTitle.toLowerCase()}…`}
                disabled={loading}
                className="flex-1 px-3 py-2 rounded-lg bg-white/[0.03] border border-white/[0.06] text-white placeholder-slate-600 text-xs focus:outline-none focus:ring-1 transition-all duration-200 disabled:opacity-50"
                style={{
                  '--tw-ring-color': `${accentColor}40`,
                  focusBorderColor: `${accentColor}40`,
                }}
              />
              <button
                id={`drawer-chat-send-${categoryKey}`}
                onClick={handleSend}
                disabled={loading || !input.trim()}
                className="px-3 py-2 rounded-lg text-white text-xs font-semibold disabled:opacity-25 transition-all duration-200 flex items-center gap-1.5 hover:opacity-90"
                style={{ background: accentColor }}
              >
                {loading ? (
                  <Loader2 className="w-3.5 h-3.5 animate-spin" />
                ) : (
                  <Send className="w-3.5 h-3.5" />
                )}
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}


/**
 * Category-specific suggested questions for quick prompts.
 */
function getSuggestedQuestions(categoryKey) {
  const questions = {
    competitor_updates: [
      'What are competitors doing?',
      'Biggest competitive threat?',
      'Any new product launches?',
    ],
    user_pain_points: [
      'Top teacher frustrations?',
      'What tools do they need?',
      'Common complaints?',
    ],
    tech_trends: [
      'Trending EdTech innovations?',
      'What AI tools are emerging?',
      'Key tech opportunities?',
    ],
  }
  return questions[categoryKey] || ['Summarize the key findings']
}
