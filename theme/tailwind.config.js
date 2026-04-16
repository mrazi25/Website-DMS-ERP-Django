/** @type {import('tailwindcss').Config} */
module.exports = {
  content: [
    "../templates/**/*.html",
    "../../templates/**/*.html",
    "../../**/templates/**/*.html",
  ],

  theme: {
    extend: {
      colors: {
        dmsBlue: "#071974",
        dmsRed: "#cb1a0b",
      },
    },
  },
  daisyui: {
    themes: [
      {
        dms: {
          primary: "#071974",
          secondary: "#cb1a0b",
          accent: "#ffffff",
          neutral: "#1f2937",
          "base-100": "#ffffff",
        },
      },
    ],
  },

  plugins: [require("daisyui")],
};
