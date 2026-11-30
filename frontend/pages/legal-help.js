import { useEffect, useRef, useState } from "react";
import Layout from "../components/Layout";
import { ErrorBox, Notice } from "../components/ui";
import { api, errorMessage } from "../lib/api";
import { LANGUAGES, SPEECH_CODES } from "../lib/constants";

export default function LegalHelp() {
  const [msgs, setMsgs] = useState([]);
  const [text, setText] = useState("");
  const [language, setLanguage] = useState("auto");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [listening, setListening] = useState(false);
  const end = useRef(null);
  useEffect(() => end.current?.scrollIntoView({ behavior: "smooth" }), [msgs, busy]);

  async function send(e) {
    e?.preventDefault();
    const q = text.trim();
    if (!q || busy) return;
    const history = msgs.map((m) => ({ role: m.role, content: m.content }));
    setMsgs((m) => [...m, { role: "user", content: q }]); setText(""); setBusy(true); setErr("");
    try {
      const { data } = await api.post("/chat", { message: q, history, language });
      setMsgs((m) => [...m, { role: "assistant", content: data.answer, sources: data.sources, emergency: data.emergency, lang: data.detected_language }]);
    } catch (x) { setErr(errorMessage(x)); }
    setBusy(false);
  }
  function listen() {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) return setErr("Voice input is not supported in this browser. Try Chrome.");
    const r = new SR();
    r.lang = SPEECH_CODES[language] || "hi-IN";
    r.onresult = (ev) => setText(ev.results[0][0].transcript);
    r.onend = () => setListening(false);
    r.onerror = () => setListening(false);
    setListening(true); r.start();
  }
  function speak(m) {
    if (!window.speechSynthesis) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(m.content);
    u.lang = SPEECH_CODES[m.lang] || "en-IN";
    window.speechSynthesis.speak(u);
  }

  return (
    <Layout title="Ask a legal question" intro="Ask in any Indian language, even Hindi typed in English letters. Tap the microphone to speak.">
      <div className="mb-3 flex items-center gap-2">
        <label htmlFor="cl" className="text-sm font-semibold text-ink">Reply language</label>
        <select id="cl" className="field !w-auto !py-1.5" value={language} onChange={(e) => setLanguage(e.target.value)}>
          <option value="auto">Same as my question</option>
          {LANGUAGES.map((l) => <option key={l}>{l}</option>)}
        </select>
      </div>

      <div className="min-h-[40vh] space-y-4" aria-live="polite">
        {msgs.length === 0 && <p className="text-muted">Examples: &ldquo;Can police arrest me without a warrant?&rdquo; &middot; &ldquo;mujhe jamanat kaise milegi&rdquo; &middot; &ldquo;What is zero FIR?&rdquo;</p>}
        {msgs.map((m, i) => (
          <div key={i} className={m.role === "user" ? "ml-10 rounded-md bg-ink px-4 py-3 text-white" : "mr-6 rounded-md border border-slate-300 bg-white px-4 py-3"}>
            {m.emergency && <div className="mb-2"><Notice tone="red"><strong>If you are in danger right now, call 112.</strong> For a free lawyer call 15100.</Notice></div>}
            <p className="whitespace-pre-wrap">{m.content}</p>
            {m.role === "assistant" && (
              <div className="mt-2 flex flex-wrap items-center gap-3 text-sm text-muted">
                <button onClick={() => speak(m)} className="underline">Read aloud</button>
                {m.sources?.length > 0 && <span>Based on: {m.sources.join("; ")}</span>}
              </div>
            )}
          </div>
        ))}
        {busy && <p className="text-muted">Thinking...</p>}
        <div ref={end} />
      </div>
      <ErrorBox message={err} />

      <form onSubmit={send} className="mt-4 flex gap-2">
        <input className="field" value={text} maxLength={1500} onChange={(e) => setText(e.target.value)} placeholder="Type your question" aria-label="Your question" />
        <button type="button" onClick={listen} className="btn-alt" aria-label="Speak your question">{listening ? "Listening..." : "Speak"}</button>
        <button className="btn" disabled={busy || !text.trim()}>Send</button>
      </form>
    </Layout>
  );
}
