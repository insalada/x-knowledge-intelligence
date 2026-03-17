import { useState, useMemo } from 'react'
import { usePosts } from '../hooks/usePosts'
import { PostRow } from './PostRow'
import { SortButton } from './SortButton'
import type { SortField, SortDirection } from '../types/api'

const SORT_FIELDS: { field: SortField; label: string }[] = [
  { field: 'account_username', label: 'Author' },
  { field: 'posted_at',        label: 'Date'   },
  { field: 'content',          label: 'Content' },
]

function SkeletonRow({ index }: { index: number }) {
  return (
    <div
      className="grid grid-cols-[160px_1fr_160px] gap-4 items-start px-5 py-4
        border-b border-ctp-surface0/70 animate-pulse"
      style={{ animationDelay: `${index * 80}ms` }}
    >
      <div className="flex items-center gap-2">
        <div className="w-1.5 h-1.5 rounded-full bg-ctp-surface1" />
        <div className="h-3 rounded bg-ctp-surface1 w-24" />
      </div>
      <div className="space-y-2 pt-0.5">
        <div className="h-3 rounded bg-ctp-surface1 w-full" />
        <div className="h-3 rounded bg-ctp-surface1 w-3/4" />
      </div>
      <div className="flex justify-end">
        <div className="h-3 rounded bg-ctp-surface1 w-28" />
      </div>
    </div>
  )
}

export function DataSection() {
  const [sortField, setSortField] = useState<SortField>('posted_at')
  const [sortDir, setSortDir]     = useState<SortDirection>('desc')
  const [search, setSearch]       = useState('')

  const { data, isLoading, isError, error, refetch } = usePosts(100)

  function handleSort(field: SortField) {
    if (sortField === field) {
      setSortDir(d => d === 'asc' ? 'desc' : 'asc')
    } else {
      setSortField(field)
      setSortDir('asc')
    }
  }

  const sorted = useMemo(() => {
    if (!data?.items) return []
    let items = [...data.items]

    if (search.trim()) {
      const q = search.trim().toLowerCase()
      items = items.filter(p =>
        p.payload.account_username.toLowerCase().includes(q) ||
        p.payload.content.toLowerCase().includes(q)
      )
    }

    return items.sort((a, b) => {
      const va = a.payload[sortField]
      const vb = b.payload[sortField]
      const cmp = String(va).localeCompare(String(vb), undefined, {
        numeric: sortField === 'posted_at',
        sensitivity: 'base',
      })
      return sortDir === 'asc' ? cmp : -cmp
    })
  }, [data, sortField, sortDir, search])

  return (
    <section className="flex flex-col gap-6">
      {/* Section header */}
      <div className="flex items-end justify-between gap-4 flex-wrap">
        <div>
          <div className="flex items-center gap-2 mb-1">
            <div className="w-px h-5 bg-gradient-to-b from-ctp-mauve to-ctp-blue rounded-full" />
            <h2 className="font-display text-xl font-semibold text-ctp-text tracking-tight">
              Data
            </h2>
          </div>
          <p className="text-xs text-ctp-overlay1 font-mono pl-3">
            {isLoading
              ? 'loading posts…'
              : isError
              ? 'error fetching posts'
              : `${sorted.length} of ${data?.total ?? 0} posts`}
          </p>
        </div>

        {/* Controls */}
        <div className="flex items-center gap-3 flex-wrap">
          {/* Search */}
          <div className="relative">
            <span className="absolute left-3 top-1/2 -translate-y-1/2 text-ctp-overlay0 font-mono text-xs pointer-events-none">
              /
            </span>
            <input
              type="text"
              placeholder="search posts…"
              value={search}
              onChange={e => setSearch(e.target.value)}
              className="pl-7 pr-3 py-1.5 rounded-md font-mono text-xs
                bg-ctp-surface0/50 border border-ctp-surface1/60
                text-ctp-subtext1 placeholder:text-ctp-overlay0
                focus:outline-none focus:border-ctp-mauve/60 focus:bg-ctp-surface0
                transition-all duration-200 w-48"
            />
          </div>

          {/* Sort buttons */}
          <div className="flex items-center gap-1.5">
            <span className="text-xs font-mono text-ctp-overlay0 mr-1">sort</span>
            {SORT_FIELDS.map(({ field, label }) => (
              <SortButton
                key={field}
                label={label}
                active={sortField === field}
                direction={sortDir}
                onClick={() => handleSort(field)}
              />
            ))}
          </div>
        </div>
      </div>

      {/* Table */}
      <div className="card-glass rounded-xl overflow-hidden glow-mauve">
        {/* Column headers */}
        <div className="grid grid-cols-[160px_1fr_160px] gap-4 px-5 py-3
          bg-ctp-mantle/60 border-b border-ctp-surface0">
          <span className="font-mono text-[10px] uppercase tracking-widest text-ctp-overlay0">Author</span>
          <span className="font-mono text-[10px] uppercase tracking-widest text-ctp-overlay0">Content</span>
          <span className="font-mono text-[10px] uppercase tracking-widest text-ctp-overlay0 text-right">Date</span>
        </div>

        {/* Body */}
        <div>
          {isLoading && Array.from({ length: 8 }, (_, i) => (
            <SkeletonRow key={i} index={i} />
          ))}

          {isError && (
            <div className="flex flex-col items-center justify-center py-20 gap-4">
              <div className="w-10 h-10 rounded-full bg-ctp-red/10 border border-ctp-red/30
                flex items-center justify-center text-ctp-red text-lg">
                ✕
              </div>
              <div className="text-center">
                <p className="text-sm font-mono text-ctp-red mb-1">Failed to load posts</p>
                <p className="text-xs text-ctp-overlay0 mb-4">
                  {error instanceof Error ? error.message : 'Unknown error'}
                </p>
                <button
                  onClick={() => refetch()}
                  className="px-4 py-1.5 rounded-md font-mono text-xs
                    bg-ctp-surface0 border border-ctp-surface1 text-ctp-subtext1
                    hover:bg-ctp-surface1 hover:text-ctp-text transition-all duration-200"
                >
                  retry
                </button>
              </div>
            </div>
          )}

          {!isLoading && !isError && sorted.length === 0 && (
            <div className="flex flex-col items-center justify-center py-20 gap-3">
              <div className="font-mono text-ctp-overlay0 text-sm">no posts found</div>
              {search && (
                <button
                  onClick={() => setSearch('')}
                  className="font-mono text-xs text-ctp-mauve hover:text-ctp-lavender
                    transition-colors duration-200"
                >
                  clear search
                </button>
              )}
            </div>
          )}

          {!isLoading && !isError && sorted.map((post, i) => (
            <PostRow key={post.id} post={post} index={i} />
          ))}
        </div>

        {/* Footer */}
        {!isLoading && !isError && sorted.length > 0 && (
          <div className="px-5 py-2.5 bg-ctp-mantle/40 border-t border-ctp-surface0
            flex items-center justify-between">
            <span className="font-mono text-[10px] text-ctp-overlay0">
              showing {sorted.length} result{sorted.length !== 1 ? 's' : ''}
            </span>
            <span className="font-mono text-[10px] text-ctp-overlay0">
              sorted by <span className="text-ctp-mauve">{sortField}</span>{' '}
              <span className="text-ctp-overlay1">{sortDir === 'asc' ? '↑' : '↓'}</span>
            </span>
          </div>
        )}
      </div>
    </section>
  )
}
