module.exports = {
  content: ["./pages/**/*.{js,jsx}", "./components/**/*.{js,jsx}"],
  theme: {
    extend: {
      colors: {
        ink: { DEFAULT: "#1B2A5C", 50: "#EEF1F8", 100: "#DCE2F0", 200: "#B9C3E0", 700: "#14204A", 900: "#0E1736" },
        marigold: { DEFAULT: "#E8A200", 50: "#FFF6DD", 100: "#FDE9B0", 700: "#8F6200" },
        teal: { DEFAULT: "#0F766E", 50: "#E6F4F2", 100: "#C5E6E2" },
        brick: { DEFAULT: "#B42318", 50: "#FDECEA", 100: "#F8CFCB" },
        muted: "#505567",
        mist: "#F3F5FA",
      },
      fontFamily: {
        head: ["Bitter", "Georgia", "serif"],
        body: ["Mukta", "Nirmala UI", "system-ui", "sans-serif"],
      },
    },
  },
  plugins: [],
};
