import { useState } from 'react'
import { DataSection } from './components/DataSection'

type NavItem = 'data'

const NAV: { id: NavItem; label: string }[] = [
  { id: 'data', label: 'Data' },
]

export function App() {
  const [active, setActive] = useState<NavItem>('data')

  return (
    <div className="min-h-screen bg-ctp-base grid-bg">
      {/* Top bar */}
      <header className="sticky top-0 z-10 border-b border-ctp-surface0/60
        bg-ctp-mantle/80 backdrop-blur-md">
        <div className="max-w-7xl mx-auto px-6 h-14 flex items-center justify-between gap-6">
          {/* Logo */}
          <div className="flex items-center gap-3 flex-shrink-0">
            <div className="relative w-7 h-7 flex-shrink-0">
              <div className="absolute inset-0 rounded bg-ctp-mauve/20 border border-ctp-mauve/40
                flex items-center justify-center animate-pulse-ring">
                <span className="font-display font-black text-ctp-mauve text-sm leading-none">X</span>
              </div>
            </div>
            <div className="flex flex-col">
              <span className="font-display font-bold text-ctp-text text-sm tracking-tight leading-none">
                X-KNOWLEDGE
              </span>
              <span className="font-mono text-[9px] text-ctp-overlay0 tracking-widest uppercase leading-none mt-0.5">
                intelligence
              </span>
            </div>
          </div>

          {/* Nav */}
          <nav className="flex items-center gap-1">
            {NAV.map(({ id, label }) => (
              <button
                key={id}
                onClick={() => setActive(id)}
                className={`
                  px-3 py-1.5 rounded-md font-mono text-xs transition-all duration-200
                  ${active === id
                    ? 'bg-ctp-surface0 text-ctp-text border border-ctp-surface1'
                    : 'text-ctp-overlay1 hover:text-ctp-subtext1 hover:bg-ctp-surface0/40'
                  }
                `}
              >
                {label}
              </button>
            ))}
          </nav>

          {/* Status indicator */}
          <div className="flex items-center gap-2 flex-shrink-0">
            <div className="w-1.5 h-1.5 rounded-full bg-ctp-green animate-pulse" />
            <span className="font-mono text-[10px] text-ctp-overlay0 uppercase tracking-widest">live</span>
          </div>
        </div>
      </header>

      {/* Main content */}
      <main className="max-w-7xl mx-auto px-6 py-10">
        {active === 'data' && <DataSection />}
      </main>

      {/* Footer */}
      <footer className="border-t border-ctp-surface0/40 mt-20">
        <div className="max-w-7xl mx-auto px-6 py-5 flex items-center justify-between">
          <span className="font-mono text-[10px] text-ctp-overlay0 uppercase tracking-widest">
            x-knowledge-intelligence
          </span>
          <span className="font-mono text-[10px] text-ctp-overlay0">
            by insalada
          </span>
        </div>
      </footer>
    </div>
  )
}
