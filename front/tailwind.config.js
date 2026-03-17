/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        // Catppuccin Macchiato
        ctp: {
          base:      '#24273a',
          mantle:    '#1e2030',
          crust:     '#181926',
          surface0:  '#363a4f',
          surface1:  '#494d64',
          surface2:  '#5b6078',
          overlay0:  '#6e738d',
          overlay1:  '#8087a2',
          overlay2:  '#939ab7',
          subtext0:  '#a5adcb',
          subtext1:  '#b8c0e0',
          text:      '#cad3f5',
          lavender:  '#b7bdf8',
          blue:      '#8aadf4',
          sapphire:  '#7dc4e4',
          sky:       '#91d7e3',
          teal:      '#8bd5ca',
          green:     '#a6da95',
          yellow:    '#eed49f',
          peach:     '#f5a97f',
          maroon:    '#ee99a0',
          red:       '#ed8796',
          mauve:     '#c6a0f6',
          pink:      '#f5bde6',
          flamingo:  '#f0c6c6',
          rosewater: '#f4dbd6',
        },
      },
      fontFamily: {
        display: ['"Syne"', 'sans-serif'],
        mono:    ['"JetBrains Mono"', 'monospace'],
        body:    ['"DM Sans"', 'sans-serif'],
      },
      keyframes: {
        'fade-up': {
          '0%':   { opacity: '0', transform: 'translateY(12px)' },
          '100%': { opacity: '1', transform: 'translateY(0)' },
        },
        'shimmer': {
          '0%':   { backgroundPosition: '-200% 0' },
          '100%': { backgroundPosition: '200% 0' },
        },
        'pulse-ring': {
          '0%, 100%': { opacity: '0.4', transform: 'scale(1)' },
          '50%':      { opacity: '1',   transform: 'scale(1.05)' },
        },
      },
      animation: {
        'fade-up':    'fade-up 0.4s ease-out both',
        'shimmer':    'shimmer 2s linear infinite',
        'pulse-ring': 'pulse-ring 2s ease-in-out infinite',
      },
    },
  },
  plugins: [],
}
