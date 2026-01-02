/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        'valorant-red': '#FF4655',
        'valorant-black': '#0F1419',
        'gaming-blue': '#3B82F6',
        'gaming-purple': '#A855F7',
        'gaming-orange': '#F97316',
        'dark-blue': '#0A0E27',
        'midnight': '#1A1F3A',
        'slate-dark': '#0F172A',
        'steel': '#1E293B',
      },
      animation: {
        'float': 'float 3s ease-in-out infinite',
        'pulse-slow': 'pulse 3s cubic-bezier(0.4, 0, 0.6, 1) infinite',
        'gaming-bounce': 'gaming-bounce 2s ease-in-out infinite',
        'neon-flicker': 'neon-flicker 2s infinite alternate',
        'rainbow-border': 'rainbow-border 3s linear infinite',
        'particle-float': 'particle-float 10s linear infinite',
      },
      keyframes: {
        float: {
          '0%, 100%': { transform: 'translateY(0px) rotate(0deg)' },
          '25%': { transform: 'translateY(-5px) rotate(1deg)' },
          '75%': { transform: 'translateY(5px) rotate(-1deg)' },
        },
        'gaming-bounce': {
          '0%, 100%': { transform: 'translateY(0) scale(1)' },
          '50%': { transform: 'translateY(-10px) scale(1.05)' },
        },
        'neon-flicker': {
          '0%, 100%': { opacity: 1 },
          '50%': { opacity: 0.8 },
        },
        'rainbow-border': {
          '0%': { borderColor: '#ef4444' },
          '25%': { borderColor: '#3b82f6' },
          '50%': { borderColor: '#a855f7' },
          '75%': { borderColor: '#10b981' },
          '100%': { borderColor: '#ef4444' },
        },
        'particle-float': {
          '0%': { transform: 'translateY(100vh) rotate(0deg)', opacity: 0 },
          '10%': { opacity: 1 },
          '90%': { opacity: 1 },
          '100%': { transform: 'translateY(-100vh) rotate(360deg)', opacity: 0 },
        },
      },
      fontFamily: {
        'gaming': ['Space Grotesk', 'sans-serif'],
        'gaming-title': ['Orbitron', 'monospace'],
      },
      backdropBlur: {
        'xs': '2px',
      },
    },
  },
  plugins: [],
}
