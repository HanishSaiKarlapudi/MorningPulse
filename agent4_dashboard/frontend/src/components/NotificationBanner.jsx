import { Bell, ChevronRight } from 'lucide-react'

export default function NotificationBanner({ date, onClick }) {
  return (
    <div
      onClick={onClick}
      className="sticky top-0 z-50 cursor-pointer bg-gradient-to-r from-brand-600 via-purple-600 to-brand-500 px-4 py-3 text-center shadow-lg shadow-brand-500/15 hover:shadow-brand-500/25 transition-shadow"
    >
      <p className="text-sm font-medium text-white flex items-center justify-center gap-2">
        <Bell className="w-4 h-4 animate-bounce" />
        Your Morning Pulse for{' '}
        <span className="font-bold">{date}</span>{' '}
        is ready.{' '}
        <span className="underline underline-offset-2 flex items-center gap-1">
          Click to view <ChevronRight className="w-3.5 h-3.5" />
        </span>
      </p>
    </div>
  )
}
