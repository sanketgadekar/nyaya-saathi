import { useEffect, useRef, useState } from "react";
import Layout from "../components/Layout";
import { Icon } from "../components/icons";
import { ErrorBox, Notice, Tip } from "../components/ui";
import { api, errorMessage } from "../lib/api";
import { LANGUAGES, SPEECH_CODES } from "../lib/constants";

const SAMPLES = ["Can police arrest me without a warrant?", "mujhe jamanat kaise milegi", "What is a zero FIR?", "How do I file an RTI?"];

export default function LegalHelp() {
  const [msgs, setMsgs] = useState([]);
  const [text, setText] = useState("");
  const [language, setLanguage] = useState("auto");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [listening, setListening] = useState(false);
  const end = useRef(null);
  useEffect(() => { if (msgs.length) end.current?.scrollIntoView({ behavior: "smooth", block: "end" }); }, [msgs, busy]);

  async function send(e, preset) {
    e?.preventDefault();
    const q = (preset ?? text).trim();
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

  const aside = (
    <>
      <Tip title="Ask in your own way"><p>Type in any Indian language, or in Hindi using English letters. Tap Speak to talk instead.</p></Tip>
      <Tip title="Good to know" tone="ink"><p>Answers are legal information based on our law database. For your own case, speak to a free legal aid lawyer on 15100.</p></Tip>
    </>
  );

  return (
    <Layout title="Ask a legal question" icon="chat" aside={aside} intro="Ask in any Indian language. We answer in the same language.">
      <div className="mb-4 flex flex-wrap items-center gap-3">
        <label htmlFor="cl" className="text-[15px] font-semibold text-ink">Reply language</label>
        <select id="cl" className="field !min-h-[42px] !w-auto !py-1.5" value={language} onChange={(e) => setLanguage(e.target.value)}>
          <option value="auto">Same as my question</option>
          {LANGUAGES.map((l) => <option key={l}>{l}</option>)}
        </select>
      </div>

      <div className="min-h-[38vh] space-y-4 rounded-lg bg-mist p-3 sm:p-5" aria-live="polite">
        {msgs.length === 0 && (
          <div>
            <p className="mb-3 text-muted">Try one of these:</p>
            <div className="flex flex-wrap gap-2">
              {SAMPLES.map((s) => <button key={s} onClick={() => send(null, s)} className="min-h-[40px] rounded-full border border-ink-200 bg-white px-4 py-1.5 text-[15px] hover:border-ink hover:bg-ink-50">{s}</button>)}
            </div>
          </div>
        )}
        {msgs.map((m, i) => (
          <div key={i} className={`flex ${m.role === "user" ? "justify-end" : "justify-start"}`}>
            <div className={`max-w-[92%] rounded-lg px-4 py-3 sm:max-w-[82%] ${m.role === "user" ? "bg-ink text-white" : "border border-ink-100 bg-white"}`}>
              {m.emergency && <div className="mb-3"><Notice tone="red"><strong>If you are in danger right now, call 112.</strong> For a free lawyer call 15100.</Notice></div>}
              <p className="whitespace-pre-wrap">{m.content}</p>
              {m.role === "assistant" && (
                <div className="mt-3 flex flex-wrap items-center gap-x-4 gap-y-1 border-t border-ink-100 pt-2 text-sm text-muted">
                  <button onClick={() => speak(m)} className="flex min-h-[36px] items-center gap-1.5 font-semibold text-ink"><Icon name="sound" className="h-4 w-4" />Read aloud</button>
                  {m.sources?.length > 0 && <span>Based on: {m.sources.join("; ")}</span>}
                </div>
              )}
            </div>
          </div>
        ))}
        {busy && <div className="flex gap-1.5 px-2 py-3" role="status" aria-label="Thinking"><span className="spin h-5 w-5 rounded-full border-2 border-ink-200 border-t-ink" /></div>}
        <div ref={end} />
      </div>
      <ErrorBox message={err} />

      <form onSubmit={send} className="mt-4 flex gap-2">
        <input className="field" value={text} maxLength={1500} onChange={(e) => setText(e.target.value)} placeholder="Type your question" aria-label="Your question" />
        <button type="button" onClick={listen} className={`btn-alt !px-4 ${listening ? "!border-brick !text-brick" : ""}`} aria-label="Speak your question"><Icon name="mic" /><span className="hidden sm:inline">{listening ? "Listening..." : "Speak"}</span></button>
        <button className="btn !px-4" disabled={busy || !text.trim()} aria-label="Send"><Icon name="send" /><span className="hidden sm:inline">Send</span></button>
      </form>
    </Layout>
  );
}
