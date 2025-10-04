module.exports = {
  content: ["./index.html", "./src/**/*.{js,jsx,ts,tsx}"],
  theme: { extend: { fontFamily: { inter: ['Inter','ui-sans-serif','system-ui'] } } },
  plugins: [require("@tailwindcss/line-clamp")],
};
