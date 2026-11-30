import axios from "axios";

export const API_BASE = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");
export const api = axios.create({ baseURL: `${API_BASE}/api`, timeout: 120000 });

/** Turn any axios error into a message a person can act on. */
export function errorMessage(err) {
  const d = err?.response?.data?.detail;
  if (typeof d === "string") return d;
  if (Array.isArray(d)) return d.map((x) => x.msg).join(". ");
  if (err?.code === "ECONNABORTED") return "This is taking too long. Please try again.";
  if (!err?.response) return "Cannot reach the server. Check your internet, or try again in a minute (the free server may be waking up).";
  return err.message || "Something went wrong.";
}

export const fileUrl = (path) => (path?.startsWith("http") ? path : `${API_BASE}${path}`);
