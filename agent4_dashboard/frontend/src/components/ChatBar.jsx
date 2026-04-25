import { useState } from 'react'
import { MessageSquare, Send, Loader2, Bot, User } from 'lucide-react'

export default function ChatBar({ summary }) {
  const [input, setInput] = useState('')
  const [messages, setMessages] = useState([])
  const [loading, setLoading] = useState(false)

  const handleSend = async () => {
    const question = input.trim()
    if (!question || loading) return

    setInput('')
    const newMessages = [...messages, { role: 'user', text: question }]
    // Keep last 3 exchanges (6 messages)
    if (newMessages.length > 6) newMessages.splice(0, newMessages.length - 6)
    setMessages(newMessages)
    setLoading(true)

    try {
      const res = await fetch('/api/chat', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ question, context: summary }),
      })

      if (!res.ok) throw new Error('Failed to get response')
      const data = await res.json()

      setMessages((prev) => {
        const updated = [...prev, { role: 'assistant', text: data.answer }]
        if (updated.length > 6) updated.splice(0, updated.length - 6)
        return updated
      })
    } catch (err) {
      setMessages((prev) => [
        ...prev,
        { role: 'assistant', text: 'Sorry, I couldn\'t process that. Please try again.' },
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

  return (
    <div className="glass rounded-2xl p-5 ring-1 ring-white/[0.03]">
      <div className="flex items-center gap-2.5 mb-4">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center">
          <MessageSquare className="w-4 h-4 text-white" />
        </div>
        <div>
          <h2 className="text-sm font-bold text-white">Ask about today's intelligence</h2>
          <p className="text-[11px] text-slate-500">Powered by Gemini AI</p>
        </div>
      </div>

      {/* Chat History */}
      {messages.length > 0 && (
        <div className="space-y-3 mb-4 max-h-64 overflow-y-auto pr-1">
          {messages.map((msg, i) => (
            <div
              key={i}
              className={`flex ${msg.role === 'user' ? 'justify-end' : 'justify-start'} animate-fade-in`}
            >
              <div className={`flex items-start gap-2 max-w-[85%]`}>
                {msg.role === 'assistant' && (
                  <div className="w-6 h-6 rounded-md bg-brand-500/15 flex items-center justify-center flex-shrink-0 mt-0.5">
                    <Bot className="w-3.5 h-3.5 text-brand-400" />
                  </div>
                )}
                <div
                  className={`px-4 py-2.5 rounded-2xl text-sm leading-relaxed ${
                    msg.role === 'user'
                      ? 'bg-gradient-to-r from-brand-600/25 to-purple-600/25 text-brand-100 rounded-br-md border border-brand-500/15'
                      : 'bg-white/[0.03] text-slate-300 rounded-bl-md border border-white/[0.04]'
                  }`}
                >
                  {msg.text}
                </div>
                {msg.role === 'user' && (
                  <div className="w-6 h-6 rounded-md bg-purple-500/15 flex items-center justify-center flex-shrink-0 mt-0.5">
                    <User className="w-3.5 h-3.5 text-purple-400" />
                  </div>
                )}
              </div>
            </div>
          ))}
          {loading && (
            <div className="flex justify-start animate-fade-in">
              <div className="flex items-start gap-2">
                <div className="w-6 h-6 rounded-md bg-brand-500/15 flex items-center justify-center flex-shrink-0">
                  <Bot className="w-3.5 h-3.5 text-brand-400" />
                </div>
                <div className="bg-white/[0.03] px-4 py-2.5 rounded-2xl rounded-bl-md border border-white/[0.04]">
                  <div className="flex gap-1.5">
                    <div className="w-2 h-2 bg-brand-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                    <div className="w-2 h-2 bg-brand-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                    <div className="w-2 h-2 bg-brand-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Input Bar */}
      <div className="flex gap-3">
        <input
          id="chat-input"
          type="text"
          value={input}
          onChange={(e) => setInput(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask anything about today's intelligence…"
          disabled={loading}
          className="flex-1 px-4 py-3 rounded-xl bg-white/[0.03] border border-white/[0.06] text-white placeholder-slate-600 text-sm focus:outline-none focus:ring-2 focus:ring-brand-500/30 focus:border-brand-500/30 transition-all duration-200 disabled:opacity-50"
        />
        <button
          id="chat-send-button"
          onClick={handleSend}
          disabled={loading || !input.trim()}
          className="px-5 py-3 rounded-xl bg-gradient-to-r from-brand-500 to-purple-600 text-white text-sm font-semibold hover:from-brand-600 hover:to-purple-700 disabled:opacity-30 transition-all duration-200 shadow-lg shadow-brand-500/20 hover:shadow-brand-500/30 flex items-center gap-2"
        >
          {loading ? (
            <Loader2 className="w-4 h-4 animate-spin" />
          ) : (
            <Send className="w-4 h-4" />
          )}
          <span className="hidden sm:inline">Send</span>
        </button>
      </div>
    </div>
  )
}
