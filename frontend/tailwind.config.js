module.exports = {
  content: ["./pages/**/*.{js,jsx}", "./components/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: "#1B2A5C", chalk: "#F6F7FB", marigold: "#E8A200", teal: { DEFAULT: "#0F766E", 50: "#E6F4F2" }, brick: "#B42318", muted: "#5F636E",
      },
      fontFamily: {
        head: ["Bitter", "Georgia", "serif"],
        body: ["Mukta", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
