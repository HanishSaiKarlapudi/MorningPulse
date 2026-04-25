/**
 * Utility: merge Tailwind class names conditionally.
 * Lightweight alternative to clsx/cn without external dependencies.
 */
export function cn(...classes) {
  return classes.filter(Boolean).join(' ')
}
