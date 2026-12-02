/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{vue,js}'],
  darkMode: 'class',
  theme: {
    extend: {
      fontFamily: {
        sans: ['"DM Sans"', '"IBM Plex Sans Arabic"', 'system-ui', '-apple-system', '"Segoe UI"', 'sans-serif'],
      },
      colors: {
        canvas: 'var(--canvas)',
        panel: 'var(--panel)',
        ink: 'var(--ink-main)',
        ink2: 'var(--ink-soft)',
        line: 'var(--line)',
        hover: 'var(--hover)',
        brand: '#4f3ff0',
        muted: 'var(--muted)',
        field: 'var(--field)',
      },
      borderRadius: { panel: '26px' },
      boxShadow: {
        pill: '0 2px 6px 0 rgba(136,148,171,.2), 0 24px 20px -24px rgba(71,82,107,.1)',
      },
    },
  },
}
