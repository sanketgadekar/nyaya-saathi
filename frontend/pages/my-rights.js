import { useState } from "react";
import Layout from "../components/Layout";
import { Icon } from "../components/icons";
import { ErrorBox, Field, LanguageSelect, Notice, Spinner, Tip } from "../components/ui";
import { api, errorMessage } from "../lib/api";

const EXAMPLES = ["Police picked up my brother and will not tell us why", "I was arrested and they want me to sign papers", "Police refused to register my complaint", "My husband beats me and demands dowry"];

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

  const aside = (
    <>
      <Tip title="Three rights everyone has">
        <ul className="space-y-2">
          <li><strong>Know why.</strong> Police must tell you the reason for arrest.</li>
          <li><strong>Call someone.</strong> A relative or friend must be informed.</li>
          <li><strong>Free lawyer.</strong> If you cannot pay, the State must give you one. Call 15100.</li>
        </ul>
      </Tip>
    </>
  );

  return (
    <Layout title="My rights" icon="shield" aside={aside} intro="Describe what happened. We show the rights that apply and what to do right now.">
      <form onSubmit={submit} className="space-y-5">
        <Field label="What happened?" id="s">
          <textarea id="s" required minLength={5} rows={4} className="field" value={situation} onChange={(e) => setSituation(e.target.value)} placeholder="Write in your own words" />
        </Field>
        <div>
          <p className="mb-2 text-sm text-muted">Or tap an example:</p>
          <div className="flex flex-wrap gap-2">
            {EXAMPLES.map((x) => <button type="button" key={x} onClick={() => setSituation(x)} className="min-h-[40px] rounded-full border border-ink-200 bg-white px-4 py-1.5 text-left text-[15px] hover:border-ink hover:bg-ink-50">{x}</button>)}
          </div>
        </div>
        <LanguageSelect value={language} onChange={setLanguage} label="Answer in" />
        <button className="btn w-full sm:w-auto" disabled={busy || situation.length < 5}>{busy ? "Finding..." : "Show my rights"}</button>
      </form>
      {busy && <Spinner />}
      <ErrorBox message={err} />

      {res && (
        <div className="mt-8 border-t border-ink-100 pt-6">
          {!res.ai_available && <Notice>The AI is offline, so these are the standard rights in English.</Notice>}
          <h2 className="mt-4 text-2xl font-bold">{res.rights.length} rights that apply to you</h2>
          <ol className="divide-rows mt-2">
            {res.rights.map((r) => (
              <li key={r.id} className="py-5">
                <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
                  <h3 className="text-xl font-bold">{r.title}</h3>
                  <span className="badge bg-ink-50 text-ink">{r.section}</span>
                </div>
                <p className="mt-2">{r.meaning}</p>
                <p className="mt-3 flex gap-3 rounded-md border-l-4 border-teal bg-teal-50 px-4 py-3"><Icon name="check" className="mt-1 h-5 w-5 shrink-0 text-teal" strokeWidth={2.5} /><span><strong className="text-teal">Do this: </strong>{r.action}</span></p>
              </li>
            ))}
          </ol>
        </div>
      )}
    </Layout>
  );
}
