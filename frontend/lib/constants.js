export const LANGUAGES = ["English", "Hindi", "Marathi", "Tamil", "Telugu", "Bengali", "Gujarati", "Kannada", "Malayalam", "Punjabi", "Odia"];
export const SPEECH_CODES = { English: "en-IN", Hindi: "hi-IN", Marathi: "mr-IN", Tamil: "ta-IN", Telugu: "te-IN", Bengali: "bn-IN", Gujarati: "gu-IN", Kannada: "kn-IN", Malayalam: "ml-IN", Punjabi: "pa-IN", Odia: "or-IN" };
export const TOOLS = [
  { href: "/bail-help", name: "Bail help", text: "Check bail eligibility and get a ready bail application as PDF." },
  { href: "/fir-explainer", name: "Understand my FIR", text: "Upload a photo. See each charge, how serious it is, and what to do." },
  { href: "/my-rights", name: "My rights", text: "Tell us what happened. Get the rights that apply and what to say." },
  { href: "/legal-help", name: "Ask a legal question", text: "Chat in your language. Type or speak." },
  { href: "/documents", name: "Make a document", text: "RTI, complaints, notices, affidavits and more, as PDF." },
  { href: "/find-help", name: "Find free legal aid", text: "Nearest legal aid office and helplines for your situation." },
  { href: "/reminders", name: "Court date reminders", text: "Get WhatsApp reminders before each hearing." },
];
export const URGENCY = {
  HIGH: { text: "Serious: act today", cls: "border-brick bg-red-50 text-brick" },
  MEDIUM: { text: "Needs attention soon", cls: "border-marigold bg-amber-50 text-amber-900" },
  LOW: { text: "Less serious: bail is usually a right", cls: "border-teal bg-teal-50 text-teal" },
};
