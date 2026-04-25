import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import {
  Sun,
  LogOut,
  Building2,
  AlertTriangle,
  Rocket,
  RefreshCw,
  Calendar,
  Sparkles,
} from 'lucide-react'
import ChatBar from '../components/ChatBar'
import CategoryFlipCard from '../components/CategoryFlipCard'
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
  const [viewedCards, setViewedCards] = useState({})
  const navigate = useNavigate()

  const today = new Date().toISOString().split('T')[0]

  useEffect(() => {
    // Check for notification banner
    if (localStorage.getItem('morningpulse_show_banner') === 'true') {
      setShowBanner(true)
      localStorage.removeItem('morningpulse_show_banner')
    }

    // Load previously viewed cards for today from localStorage
    const storedViewed = localStorage.getItem('morningpulse_viewed_cards')
    if (storedViewed) {
      try {
        const parsed = JSON.parse(storedViewed)
        if (parsed.date === today) {
          setViewedCards(parsed.cards || {})
        }
      } catch (e) {
        // ignore parse errors
      }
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
          summary: 'Class ON App is promoting its AI-powered School ERP for school management. MyLeading Campus is pushing NEP-aligned holistic report cards and smart campus ERP solutions. SpeakMonk launched an interactive AI teacher for NCERT curriculum with real-time voice and Hinglish support.',
          key_insight: 'Key Insight: Competitors are increasingly focusing on AI-driven personalization and interactive learning, alongside robust ERP solutions — Campus Cortex must accelerate its AI roadmap.',
          pain_points_list: ['Manual attendance tracking is still the norm', 'Integration gaps between LMS platforms', 'No single platform handles both grading and communication'],
          count: 12,
          items: [
            { summary: 'Class ON App promotes its AI-powered School ERP for centralizing attendance, fees, exams, transport, and communication on one secure platform for school leaders.', url: 'https://www.linkedin.com/feed/update/urn:li:activity:7424071069676007425/', source: 'Class ON App' },
            { summary: 'MyLeading Campus is pushing NEP-aligned Holistic Progress Cards, urging school leaders to shift report cards from measuring memory to measuring growth.', url: 'https://www.linkedin.com/feed/update/urn:li:activity:7432328776887427072/', source: 'MyLeading Campus' },
            { summary: 'SpeakMonk launched an interactive AI Teacher for NCERT curriculum that uses animations, real-time questions, and Hinglish audio to ensure active student engagement.', url: 'https://www.linkedin.com/feed/update/urn:li:activity:7452965018179895297/', source: 'SpeakMonk' },
            { summary: 'EaseLearn AI launched the Immersive Classroom on Product Hunt — the first AI classroom with real-time voice tutoring, auto-generated visual slides, and interactive quizzes across 50+ languages.', url: 'https://www.linkedin.com/feed/update/urn:li:activity:7450807716148625408/', source: 'EaseLearn AI' },
            { summary: 'MyLeading Campus highlights that 87% of autonomous colleges still depend on legacy software, promoting their modern ERP to digitize curriculum, exams, and compliance.', url: 'https://www.linkedin.com/feed/update/urn:li:activity:7405816908131966976/', source: 'MyLeading Campus' },
            { summary: 'Class ON App emphasizes that schools need smart management systems to reduce teacher workload, and positions itself as the solution for administration simplification.', url: 'https://www.linkedin.com/feed/update/urn:li:activity:7426851945828540416/', source: 'Class ON App' },
          ],
        },
        user_pain_points: {
          summary: 'Educators report overwhelming workload from grading, state-mandated testing, and classroom management challenges. Teachers are frustrated with excessive AI adoption mandates and feel unsupported by administration.',
          key_insight: 'Key Insight: The #1 pain point is time spent on repetitive grading and administrative tasks — teachers want AI to handle rubric-based scoring while they focus on feedback.',
          pain_points_list: ['Excessive time on grading and admin', 'Fragmented tool ecosystem', 'AI cheating concerns', 'Lack of admin support', 'Student behavior management challenges'],
          count: 18,
          items: [
            { summary: 'Teachers debate the value of AI for grading — some report massive time savings while others worry about loss of personal assessment quality.', url: 'https://reddit.com/r/Teachers/comments/1r3pwak/grading_with_ai/', source: 'r/Teachers' },
            { summary: 'A district is forcing teachers to incorporate AI into classrooms and adding it as an observation indicator, causing frustration and pushback from educators.', url: 'https://reddit.com/r/Teachers/comments/1stpced/next_year_my_district_is_forcing_teachers_to/', source: 'r/Teachers' },
            { summary: 'Teachers express frustration with state-mandated testing that disrupts schedules for days and produces predictable results based on socioeconomics.', url: 'https://reddit.com/r/Teachers/comments/1st46wh/state_mandated_testing_is_stupid/', source: 'r/Teachers' },
            { summary: 'An 11th-year teacher considers going minimal-tech in the classroom, tired of fighting video games and YouTube distractions during class.', url: 'https://reddit.com/r/Teachers/comments/1sjj2sh/considering_making_the_leap_to_the_minimal_tech/', source: 'r/Teachers' },
            { summary: 'Teachers report colleagues openly copy-pasting ChatGPT output for lesson plans and school policy without any critical thought or review.', url: 'https://reddit.com/r/Teachers/comments/1sryzzh/anybody_seeing_more_of_their_colleagues_put_no/', source: 'r/Teachers' },
            { summary: 'A first-year teacher struggles with lack of admin support, student accountability issues, and staff reductions that threaten job security.', url: 'https://reddit.com/r/Teachers/comments/1sqdhlc/is_this_normal_for_a_1st_year_teacher/', source: 'r/Teachers' },
            { summary: 'A teacher paid for an EdTech certification course only to find all content — videos, audio, images, and questions — was entirely AI-generated.', url: 'https://reddit.com/r/Teachers/comments/1smi7bc/your_certification_course_you_paid_for_is_by_ai/', source: 'r/Teachers' },
          ],
        },
        tech_trends: {
          summary: 'Growing backlash against excessive EdTech in classrooms, with research showing device use correlates with lower test scores. Meanwhile, AI-powered tools face scrutiny as schools debate meaningful integration vs. superficial adoption.',
          key_insight: 'Key Insight: The EdTech industry faces a critical juncture — tools must demonstrate tangible learning improvements rather than just digitizing existing workflows to overcome growing skepticism.',
          pain_points_list: ['EdTech spending ($30B) shows poor learning outcomes', 'AI checkers causing student anxiety', 'Screen time backlash movement growing'],
          count: 8,
          items: [
            { summary: 'An Economist article reveals EdTech is a $165B industry globally but correlates with declining student scores — teachers debate whether technology is inherently harmful or just misused.', url: 'https://reddit.com/r/Teachers/comments/1qs8x92/ed_tech_is_useless/', source: 'r/Teachers' },
            { summary: 'Students discovered AI writing checkers and are now deliberately writing poorly to avoid being flagged — teachers worry the tools are discouraging good writing.', url: 'https://reddit.com/r/Teachers/comments/1p85k9h/my_students_discovered_ai_checkers_and_are_now/', source: 'r/Teachers' },
            { summary: 'A Fortune article acknowledges tech-for-the-sake-of-tech may not work in schools, sparking discussion about whether AI will repeat the same mistakes as Chromebook adoption.', url: 'https://reddit.com/r/Teachers/comments/1simc0h/tech_for_the_sake_of_tech_may_not_work/', source: 'r/Teachers' },
            { summary: 'Teachers call for more nuance in the EdTech debate — simulations, dynamic graphs, and modeling tools add value, but low-quality tasks on screens are no better than on paper.', url: 'https://reddit.com/r/Teachers/comments/1qsiq1k/weve_been_seeing_an_uptick_in_the_antied_tech/', source: 'r/Teachers' },
          ],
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

  const handleViewCard = (key) => {
    // Mark card as viewed → badge disappears
    const newViewed = { ...viewedCards, [key]: true }
    setViewedCards(newViewed)
    // Persist to localStorage
    localStorage.setItem(
      'morningpulse_viewed_cards',
      JSON.stringify({ date: today, cards: newViewed })
    )
    // Open the drawer
    setActiveDrawer(key)
  }

  const getGreeting = () => {
    const hour = new Date().getHours()
    if (hour < 12) return 'Good morning'
    if (hour < 17) return 'Good afternoon'
    return 'Good evening'
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center animate-fade-in">
          <div className="inline-flex items-center justify-center w-16 h-16 rounded-2xl bg-gradient-to-br from-brand-500 to-purple-600 mb-5 shadow-glow animate-pulse-soft">
            <Sun className="w-7 h-7 text-white" />
          </div>
          <p className="text-slate-400 text-sm font-medium">Loading your intelligence brief…</p>
          <div className="mt-4 flex items-center justify-center gap-1.5">
            <div className="w-2 h-2 bg-brand-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
            <div className="w-2 h-2 bg-brand-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
            <div className="w-2 h-2 bg-brand-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
          </div>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen pb-16">
      {/* Notification Banner */}
      {showBanner && (
        <NotificationBanner date={today} onClick={handleBannerClick} />
      )}

      {/* ── Top Nav ── */}
      <nav className="sticky top-0 z-40 glass border-b border-white/[0.04]">
        <div className="max-w-7xl mx-auto px-6 py-3.5 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-xl bg-gradient-to-br from-brand-500 to-purple-600 flex items-center justify-center shadow-glow">
              <Sun className="w-4.5 h-4.5 text-white" />
            </div>
            <div>
              <span className="font-bold text-white text-sm tracking-wide">MorningPulse</span>
              <span className="hidden sm:inline text-xs text-slate-500 ml-2 font-medium">Market Intelligence</span>
            </div>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={fetchSummary}
              className="p-2 rounded-lg hover:bg-white/[0.04] text-slate-500 hover:text-white transition-all duration-200"
              title="Refresh data"
            >
              <RefreshCw className="w-4 h-4" />
            </button>
            <button
              id="logout-button"
              onClick={handleLogout}
              className="flex items-center gap-2 text-xs text-slate-400 hover:text-white transition-colors duration-200 px-3 py-2 rounded-lg hover:bg-white/[0.04]"
            >
              <LogOut className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">Sign out</span>
            </button>
          </div>
        </div>
      </nav>

      <div className="max-w-7xl mx-auto px-6 pt-10">
        {/* ── Page Header ── */}
        <header className="mb-10 animate-slide-up">
          <div className="flex items-center gap-2 text-slate-500 text-xs font-medium mb-2">
            <Calendar className="w-3.5 h-3.5" />
            {new Date().toLocaleDateString('en-US', { weekday: 'long', year: 'numeric', month: 'long', day: 'numeric' })}
          </div>
          <h1 className="text-3xl md:text-4xl font-extrabold text-white leading-tight tracking-tight">
            {getGreeting()} — here's your{' '}
            <span className="gradient-text">Morning Pulse</span>
          </h1>
          {summary?.headline && (
            <div className="mt-3 flex items-start gap-2 max-w-3xl">
              <Sparkles className="w-4 h-4 text-brand-400 mt-0.5 flex-shrink-0" />
              <p className="text-slate-400 text-sm leading-relaxed">
                {summary.headline}
              </p>
            </div>
          )}
        </header>

        {/* ── Chatbot Bar ── */}
        <section className="mb-12 animate-slide-up" style={{ animationDelay: '0.1s' }}>
          <ChatBar summary={summary} />
        </section>

        {/* ── Section Label ── */}
        <div className="flex items-center gap-3 mb-6 animate-slide-up" style={{ animationDelay: '0.15s' }}>
          <h2 className="text-sm font-semibold text-slate-400 uppercase tracking-widest">Intelligence Cards</h2>
          <div className="flex-1 h-px bg-white/[0.06]" />
          <span className="text-xs text-slate-600 font-medium">Hover to reveal • Click for details</span>
        </div>

        {/* ── Flipping Category Cards ── */}
        <section className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {Object.values(CATEGORY_CONFIG).map((cat, i) => (
            <div key={cat.key} className="animate-slide-up" style={{ animationDelay: `${0.2 + i * 0.1}s` }}>
              <CategoryFlipCard
                config={cat}
                data={summary?.[cat.key]}
                viewed={!!viewedCards[cat.key]}
                onView={() => handleViewCard(cat.key)}
              />
            </div>
          ))}
        </section>

        {/* ── Footer ── */}
        <footer className="mt-16 text-center animate-fade-in" style={{ animationDelay: '0.5s' }}>
          <div className="h-px bg-white/[0.04] mb-6" />
          <p className="text-xs text-slate-600">
            © {new Date().getFullYear()} Campus Cortex AI · MorningPulse Market Intelligence Engine
          </p>
        </footer>
      </div>

      {/* ── Drawer ── */}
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
