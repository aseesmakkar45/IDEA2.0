/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        rfigDark: '#0B1120',
        rfigCard: '#1E293B',
        rfigAccent: '#38BDF8',
        rfigDanger: '#F43F5E',
        rfigSuccess: '#10B981',
      }
    },
  },
  plugins: [],
}
