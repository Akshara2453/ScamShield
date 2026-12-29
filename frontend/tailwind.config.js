/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        navy: {
          950: "#0B1221",
          900: "#111A2E",
          800: "#1A2540",
          700: "#263457",
        },
      },
    },
  },
  plugins: [],
};