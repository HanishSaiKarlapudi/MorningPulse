import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import ChatBar from '../components/ChatBar'
import CategoryCard from '../components/CategoryCard'
import CategoryDrawer from '../components/CategoryDrawer'
import NotificationBanner from '../components/NotificationBanner'

const CATEGORY_CONFIG = {
  competitor_updates: {
    key: 'competitor_updates',
    title: 'Competitor Updates',
    icon: '🏢',
    colorClass: 'card-competitor',
    accentColor: '#f59e0b',
  },
  user_pain_points: {
    key: 'user_pain_points',
    title: 'User Pain Points',
    icon: '😤',
    colorClass: 'card-painpoint',
    accentColor: '#ef4444',
  },
  tech_trends: {
    key: 'tech_trends',
    title: 'Tech Trends',
    icon: '🚀',
    colorClass: 'card-techtrend',
    accentColor: '#06b6d4',
  },
}

export default function Dashboard() {
  const [summary, setSummary] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [showBanner, setShowBanner] = useState(false)
  const [activeDrawer, setActiveDrawer] = useState(null)
  const navigate = useNavigate()

  const today = new Date().toISOString().split('T')[0]

  useEffect(() => {
    // Check for notification banner
    if (localStorage.getItem('morningpulse_show_banner') === 'true') {
      setShowBanner(true)
      localStorage.removeItem('morningpulse_show_banner')
    }

    fetchSummary()
  }, [])

  const fetchSummary = async () => {
    setLoading(true)
    setError(null)
    try {
      const res = await fetch(`/api/summary?date=today`)
      if (!res.ok) throw new Error(`No data for today (${res.status})`)
      const data = await res.json()
      setSummary(data)
    } catch (err) {
      setError(err.message)
      // Use demo data for development
      setSummary({
        date: today,
        headline: 'Teachers are abandoning gradebooks — and 3 competitors just launched AI alternatives',
        competitor_updates: {
          summary: 'Class ON App launched a new AI-powered attendance module. MyLeading Campus announced integration with Google Classroom. Entrar released a parent communication portal with real-time grade syncing.',
          key_insight: 'Key Insight: Three competitors shipped AI features this week — Campus Cortex must accelerate its AI roadmap or risk falling behind in the automated grading space.',
          pain_points_list: ['Manual attendance tracking is still the norm', 'Integration gaps between LMS platforms', 'No single platform handles both grading and communication'],
          sources: ['https://linkedin.com/posts/example1', 'https://linkedin.com/posts/example2'],
          count: 12,
        },
        user_pain_points: {
          summary: 'Educators across India report spending 3+ hours daily on manual grading and report generation. Several teachers expressed frustration with fragmented tooling — using 4-5 different apps for what should be one workflow.',
          key_insight: 'Key Insight: The #1 pain point is time spent on repetitive grading — teachers want AI to handle rubric-based scoring while they focus on feedback.',
          pain_points_list: ['3+ hours daily on manual grading', 'Fragmented tool ecosystem (4-5 apps)', 'No bulk report generation', 'Parent communication is manual and time-consuming', 'Student data scattered across platforms'],
          sources: ['https://linkedin.com/posts/example3', 'https://linkedin.com/posts/example4'],
          count: 18,
        },
        tech_trends: {
          summary: 'AI-powered assessment tools are trending heavily in EdTech India discussions. RAG-based tutoring systems and voice-enabled classroom assistants are gaining traction among forward-looking institutions.',
          key_insight: 'Key Insight: Voice AI in classrooms is the next frontier — early movers who integrate Hindi/regional language voice assistants will capture tier-2 and tier-3 city markets.',
          pain_points_list: ['AI grading still lacks nuance for subjective answers', 'Privacy concerns around student data in AI systems'],
          sources: ['https://linkedin.com/posts/example5'],
          count: 8,
        },
      })
    } finally {
      setLoading(false)
    }
  }

  const handleLogout = () => {
    localStorage.removeItem('morningpulse_auth')
    navigate('/login')
  }

  const handleBannerClick = () => {
    setShowBanner(false)
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center animate-fade-in">
          <div className="inline-flex items-center justify-center w-14 h-14 rounded-2xl bg-gradient-to-br from-brand-500 to-purple-600 mb-4 shadow-glow animate-pulse-soft">
            <span className="text-xl">☀️</span>
          </div>
          <p className="text-surface-200/60 text-sm">Loading your intelligence brief…</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen pb-12">
      {/* Notification Banner */}
      {showBanner && (
        <NotificationBanner date={today} onClick={handleBannerClick} />
      )}

      {/* Top Nav */}
      <nav className="sticky top-0 z-40 glass border-b border-surface-200/5">
        <div className="max-w-7xl mx-auto px-6 py-3 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center shadow-glow">
              <span className="text-sm">☀️</span>
            </div>
            <span className="font-bold text-white text-sm tracking-wide">MorningPulse</span>
          </div>
          <button
            id="logout-button"
            onClick={handleLogout}
            className="text-xs text-surface-200/50 hover:text-white transition-colors duration-200 px-3 py-1.5 rounded-lg hover:bg-surface-200/5"
          >
            Sign out
          </button>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 pt-8">
        {/* Page Header */}
        <header className="mb-8 animate-slide-up">
          <p className="text-surface-200/50 text-sm mb-1">
            {new Date().toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
          </p>
          <h1 className="text-2xl md:text-3xl font-extrabold text-white leading-tight">
            Good morning — here's your{' '}
            <span className="gradient-text">Morning Pulse</span>
          </h1>
          {summary?.headline && (
            <p className="mt-2 text-surface-200/60 text-sm max-w-2xl">
              📰 {summary.headline}
            </p>
          )}
        </header>

        {/* Chatbot Bar */}
        <section className="mb-10 animate-slide-up" style={{ animationDelay: '0.1s' }}>
          <ChatBar summary={summary} />
        </section>

        {/* Category Cards */}
        <section className="grid grid-cols-1 md:grid-cols-3 gap-5">
          {Object.values(CATEGORY_CONFIG).map((cat, i) => (
            <div key={cat.key} className="animate-slide-up" style={{ animationDelay: `${0.2 + i * 0.1}s` }}>
              <CategoryCard
                config={cat}
                data={summary?.[cat.key]}
                onClick={() => setActiveDrawer(cat.key)}
              />
            </div>
          ))}
        </section>
      </div>

      {/* Drawer */}
      {activeDrawer && (
        <CategoryDrawer
          config={CATEGORY_CONFIG[activeDrawer]}
          data={summary?.[activeDrawer]}
          onClose={() => setActiveDrawer(null)}
        />
      )}
    </div>
  )
}
