import { cn } from '../../lib/utils'

/**
 * FlippingCard — 3D card that flips on hover to reveal back content.
 * Adapted from the shadcn FlippingCard component for JSX.
 */
export function FlippingCard({
  className,
  frontContent,
  backContent,
  height = 300,
  width = 350,
}) {
  return (
    <div
      className="group/flipping-card [perspective:1000px] w-full"
      style={{
        '--height': `${height}px`,
        '--width': `${width}px`,
      }}
    >
      <div
        className={cn(
          'relative rounded-2xl border border-white/[0.06] bg-surface-800/80 shadow-xl transition-all duration-700 [transform-style:preserve-3d] group-hover/flipping-card:[transform:rotateY(180deg)]',
          'h-[var(--height)] w-full',
          className
        )}
      >
        {/* Front Face */}
        <div className="absolute inset-0 h-full w-full rounded-[inherit] bg-surface-800/90 text-white [transform-style:preserve-3d] [backface-visibility:hidden] [transform:rotateY(0deg)]">
          <div className="[transform:translateZ(50px)_scale(.95)] h-full w-full">
            {frontContent}
          </div>
        </div>
        {/* Back Face */}
        <div className="absolute inset-0 h-full w-full rounded-[inherit] bg-surface-800/95 text-white [transform-style:preserve-3d] [backface-visibility:hidden] [transform:rotateY(180deg)]">
          <div className="[transform:translateZ(50px)_scale(.95)] h-full w-full">
            {backContent}
          </div>
        </div>
      </div>
    </div>
  )
}
