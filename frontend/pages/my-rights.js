import { useState } from "react";
import Layout from "../components/Layout";
import { ErrorBox, LanguageSelect, Notice, Spinner } from "../components/ui";
import { api, errorMessage } from "../lib/api";

const EXAMPLES = ["Police picked up my brother and will not tell us why", "I was arrested and they are asking me to sign papers", "Police refused to register my complaint", "My husband beats me and demands dowry"];

export default function MyRights() {
  const [situation, setSituation] = useState("");
  const [language, setLanguage] = useState("English");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [res, setRes] = useState(null);

  async function submit(e) {
    e.preventDefault();
    setBusy(true); setErr(""); setRes(null);
    try { setRes((await api.post("/rights", { situation, language })).data); } catch (x) { setErr(errorMessage(x)); }
    setBusy(false);
  }
  return (
    <Layout title="My rights" intro="Describe what happened. We show the rights that apply and the exact words to use.">
      <form onSubmit={submit} className="space-y-4">
        <div>
          <label className="label" htmlFor="s">What happened?</label>
          <textarea id="s" required minLength={5} rows={4} className="field" value={situation} onChange={(e) => setSituation(e.target.value)} />
          <div className="mt-2 flex flex-wrap gap-2">
            {EXAMPLES.map((x) => <button type="button" key={x} onClick={() => setSituation(x)} className="rounded-full border border-slate-300 bg-white px-3 py-1 text-sm hover:border-ink">{x}</button>)}
          </div>
        </div>
        <LanguageSelect value={language} onChange={setLanguage} label="Answer in" />
        <button className="btn" disabled={busy || situation.length < 5}>{busy ? "Finding..." : "Show my rights"}</button>
      </form>
      {busy && <Spinner />}
      <ErrorBox message={err} />
      {res && (
        <div className="mt-8">
          {!res.ai_available && <Notice>The AI is offline, so these are the standard rights in English.</Notice>}
          <ol className="rule mt-4">
            {res.rights.map((r) => (
              <li key={r.id} className="rule py-4">
                <h3 className="text-lg font-bold">{r.title}</h3>
                <p className="text-sm font-semibold text-teal">{r.section}</p>
                <p className="mt-1">{r.meaning}</p>
                <p className="mt-2 rounded bg-white px-3 py-2"><strong>Do this:</strong> {r.action}</p>
              </li>
            ))}
          </ol>
        </div>
      )}
    </Layout>
  );
}
