/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        brand: "#38BDF8",
        brandLight: "#E0F2FE",
        ink: "#0F172A"
      },
      fontFamily: {
        sans: ["'Space Grotesk'", "'IBM Plex Sans'", "sans-serif"]
      }
    }
  },
  plugins: []
};
