export default function NotificationBanner({ date, onClick }) {
  return (
    <div
      onClick={onClick}
      className="sticky top-0 z-50 cursor-pointer bg-gradient-to-r from-brand-600 via-purple-600 to-brand-600 bg-[length:200%_100%] animate-[shimmer_3s_linear_infinite] px-4 py-3 text-center"
    >
      <p className="text-sm font-medium text-white">
        🔔 Your Morning Pulse for{' '}
        <span className="font-bold">{date}</span>{' '}
        is ready.{' '}
        <span className="underline underline-offset-2">Click to view →</span>
      </p>
    </div>
  )
}
