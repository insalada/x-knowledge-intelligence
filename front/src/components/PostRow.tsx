import type { PostResponse } from '../types/api'

interface PostRowProps {
  post: PostResponse
  index: number
}

function formatDate(iso: string): string {
  const d = new Date(iso)
  if (isNaN(d.getTime())) return iso
  return new Intl.DateTimeFormat('en-US', {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
    hour12: false,
  }).format(d)
}

export function PostRow({ post, index }: PostRowProps) {
  const { payload } = post
  const delay = Math.min(index * 30, 600)

  return (
    <div
      className="group grid grid-cols-[160px_1fr_160px] gap-4 items-start px-5 py-4
        border-b border-ctp-surface0/70 hover:bg-ctp-surface0/30
        transition-colors duration-150 animate-fade-up"
      style={{ animationDelay: `${delay}ms` }}
    >
      {/* Author */}
      <div className="flex items-center gap-2 min-w-0">
        <div
          className="w-1.5 h-1.5 rounded-full flex-shrink-0 bg-ctp-mauve
            group-hover:bg-ctp-lavender transition-colors duration-200"
        />
        <span className="font-mono text-xs font-medium text-ctp-mauve truncate
          group-hover:text-ctp-lavender transition-colors duration-200">
          @{payload.account_username}
        </span>
      </div>

      {/* Content */}
      <p className="text-sm text-ctp-subtext1 leading-relaxed line-clamp-3
        group-hover:text-ctp-text transition-colors duration-200 font-body">
        {payload.content}
      </p>

      {/* Date */}
      <div className="text-right">
        <span className="font-mono text-xs text-ctp-overlay1
          group-hover:text-ctp-subtext0 transition-colors duration-200 whitespace-nowrap">
          {formatDate(payload.posted_at)}
        </span>
      </div>
    </div>
  )
}
