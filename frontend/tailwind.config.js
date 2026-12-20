/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        ivory: '#F7F5EF',
        paper: '#FCFBF7',
        mist: '#EEF0E9',
        rule: '#E2E3DC',
        softGrey: '#E7E8E3',
        forest: {
          DEFAULT: '#174C3C',
          deep: '#10382C',
          light: '#236652',
          tint: '#E9F0EC',
        },
        botanical: {
          DEFAULT: '#6D8F68',
          deep: '#4D6B49',
          tint: '#EFF3ED',
        },
        midnight: {
          DEFAULT: '#071426',
          deep: '#040C18',
          soft: '#0B1D34',
        },
        observatory: {
          DEFAULT: '#102A43',
          elevated: '#173756',
          border: '#234768',
        },
        slateMuted: '#5B6A79',
        ink: '#15222E',
        ochre: {
          DEFAULT: '#B97A32',
          bright: '#D89B4E',
          tint: '#F8EFE2',
        },
        terracotta: '#C75E47',
      },
      fontFamily: {
        serif: ['"Newsreader"', 'Georgia', 'Cambria', '"Times New Roman"', 'serif'],
        display: ['"Newsreader"', 'Georgia', 'serif'],
        sans: ['"Plus Jakarta Sans"', 'system-ui', '-apple-system', 'sans-serif'],
        mono: ['"JetBrains Mono"', 'ui-monospace', 'SFMono-Regular', 'monospace'],
      },
      boxShadow: {
        editorial: '0 1px 2px rgba(7, 20, 38, 0.04), 0 8px 24px -12px rgba(7, 20, 38, 0.09)',
        editorialHover: '0 2px 4px rgba(7, 20, 38, 0.05), 0 18px 36px -16px rgba(7, 20, 38, 0.16)',
        observatory: '0 24px 56px -24px rgba(4, 12, 24, 0.55)',
      },
      maxWidth: {
        editorial: '78rem',
      },
    },
  },
  plugins: [],
};
