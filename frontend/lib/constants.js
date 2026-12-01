export const LANGUAGES = ["English", "Hindi", "Marathi", "Tamil", "Telugu", "Bengali", "Gujarati", "Kannada", "Malayalam", "Punjabi", "Odia"];
export const SCRIPT_NAMES = ["English", "हिन्दी", "मराठी", "தமிழ்", "తెలుగు", "বাংলা", "ગુજરાતી", "ಕನ್ನಡ", "മലയാളം", "ਪੰਜਾਬੀ", "ଓଡ଼ିଆ"];
export const SPEECH_CODES = { English: "en-IN", Hindi: "hi-IN", Marathi: "mr-IN", Tamil: "ta-IN", Telugu: "te-IN", Bengali: "bn-IN", Gujarati: "gu-IN", Kannada: "kn-IN", Malayalam: "ml-IN", Punjabi: "pa-IN", Odia: "or-IN" };

export const TOOLS = [
  { href: "/bail-help", icon: "scale", name: "Bail help", text: "Check eligibility and get a ready bail application as PDF." },
  { href: "/fir-explainer", icon: "file", name: "Understand my FIR", text: "Upload a photo. See each charge, how serious it is, and what to do." },
  { href: "/my-rights", icon: "shield", name: "My rights", text: "Tell us what happened. Get the rights that apply and what to say." },
  { href: "/legal-help", icon: "chat", name: "Ask a legal question", text: "Chat in your language. Type or speak." },
  { href: "/documents", icon: "pen", name: "Make a document", text: "RTI, complaints, notices, affidavits and more, as PDF." },
  { href: "/find-help", icon: "pin", name: "Find free legal aid", text: "Nearest legal aid office and helplines for your situation." },
  { href: "/reminders", icon: "bell", name: "Court date reminders", text: "WhatsApp reminders before each hearing." },
];

export const SOS = [
  { n: "112", l: "Police emergency" },
  { n: "15100", l: "Free lawyer (NALSA)" },
  { n: "181", l: "Women helpline" },
  { n: "1098", l: "Child helpline" },
  { n: "1930", l: "Cyber fraud" },
];

export const URGENCY = {
  HIGH: { text: "Serious: act today", cls: "border-brick bg-brick-50 text-brick" },
  MEDIUM: { text: "Needs attention soon", cls: "border-marigold bg-marigold-50 text-marigold-700" },
  LOW: { text: "Less serious: bail is usually a right", cls: "border-teal bg-teal-50 text-teal" },
};
