/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        dark: {
          bg: "#0A0F1D",        // Deep tech dark blue background
          card: "#121A2E",      // Dark navy cards
          border: "#1E2A4A",    // Border details
          accent: "#2D3E70"
        },
        brand: {
          cyan: "#00F0FF",      // Cyberpunk cyan accent
          blue: "#3B82F6",      // Primary dashboard blue
          crimson: "#EF4444",   // Red threat indicator
          amber: "#F59E0B",     // Warning orange
          emerald: "#10B981"    // Safe green
        }
      }
    },
  },
  plugins: [],
}
