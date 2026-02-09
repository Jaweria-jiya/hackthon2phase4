/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: 'class',
  content: [
    './app/**/*.{js,ts,jsx,tsx,mdx}',
    './components/**/*.{js,ts,jsx,tsx,mdx}',
    './lib/**/*.{js,ts,jsx,tsx,mdx}',
  ],
  theme: {
    extend: {
      colors: {
        primary: '#a47ec2',        // Purple - buttons, accents, active states
        'primary-dark': '#8a5ea3', // Darker purple for hover states
        cream: '#F6E3BA',          // Cream - backgrounds, cards, light mode
        'cream-dark': '#e8d4a5',   // Darker cream for hover states
        secondary: '#F6E3BA',      // Alias for cream
        'secondary-dark': '#e8d4a5',
        neutral: '#000000',        // Black - text, borders, dark mode
      },
      fontFamily: {
        'display': ['Playfair Display', 'serif'],
        'sans': ['Inter', 'system-ui', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
