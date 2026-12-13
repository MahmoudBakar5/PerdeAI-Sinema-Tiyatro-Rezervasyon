/** @type {import('tailwindcss').Config} */
export default {
  content: ["./index.html", "./src/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        salon: "#120b14",      // salon karanlığı
        koltuk: "#1e1422",     // yüzeyler
        kenar: "#382a3e",
        perde: "#8e1f35",      // kadife perde
        pirinc: "#e8b04b",     // pirinç: ana eylem rengi
        isik: "#f4ede4",       // perdeye düşen ışık
        duman: "#b3a4b5",
      },
      fontFamily: {
        afis: ['"Yeseva One"', "Georgia", "serif"],
        sans: ['"Figtree Variable"', "Segoe UI", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
