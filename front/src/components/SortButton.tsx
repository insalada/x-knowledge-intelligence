import type { SortDirection } from '../types/api'

interface SortButtonProps {
  label: string
  active: boolean
  direction: SortDirection
  onClick: () => void
}

export function SortButton({ label, active, direction, onClick }: SortButtonProps) {
  return (
    <button
      onClick={onClick}
      className={`
        inline-flex items-center gap-1.5 px-3 py-1.5 rounded-md font-mono text-xs
        transition-all duration-200 select-none
        ${active
          ? 'bg-ctp-surface1 text-ctp-mauve border border-ctp-mauve/40 glow-mauve'
          : 'bg-ctp-surface0/50 text-ctp-overlay1 border border-ctp-surface1/60 hover:bg-ctp-surface0 hover:text-ctp-subtext1 hover:border-ctp-surface2'
        }
      `}
    >
      <span>{label}</span>
      <span
        className={`transition-all duration-200 ${active ? 'text-ctp-mauve' : 'text-ctp-overlay0'}`}
      >
        {active ? (direction === 'asc' ? '↑' : '↓') : '↕'}
      </span>
    </button>
  )
}
