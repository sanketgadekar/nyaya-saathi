import { useState } from "react";
import Layout from "../components/Layout";
import { ErrorBox, LanguageSelect, Spinner } from "../components/ui";
import { api, errorMessage } from "../lib/api";

export default function FindHelp() {
  const [f, setF] = useState({ situation: "", district: "", state: "" });
  const [language, setLanguage] = useState("English");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [res, setRes] = useState(null);
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setBusy(true); setErr(""); setRes(null);
    try { setRes((await api.post("/legal-aid", { ...f, language })).data); } catch (x) { setErr(errorMessage(x)); }
    setBusy(false);
  }
  return (
    <Layout title="Find free legal aid" intro="Every person who cannot afford a lawyer has a right to a free one.">
      <form onSubmit={submit} className="space-y-4">
        <div><label className="label" htmlFor="s">Your situation</label>
          <textarea id="s" required rows={3} className="field" value={f.situation} onChange={set("situation")} placeholder="For example: my brother was arrested and we need a lawyer" /></div>
        <div className="grid gap-4 sm:grid-cols-2">
          <div><label className="label" htmlFor="d">District</label><input id="d" required className="field" value={f.district} onChange={set("district")} /></div>
          <div><label className="label" htmlFor="st">State</label><input id="st" className="field" value={f.state} onChange={set("state")} /></div>
        </div>
        <LanguageSelect value={language} onChange={setLanguage} label="Instructions in" />
        <button className="btn" disabled={busy}>{busy ? "Searching..." : "Find help"}</button>
      </form>
      {busy && <Spinner />}
      <ErrorBox message={err} />
      {res && (
        <div className="mt-8 space-y-6">
          {res.note && <p className="note border-ink bg-indigo-50 text-ink">{res.note}</p>}
          {res.what_to_say && <div className="rounded-md bg-white p-4"><h2 className="mb-1 font-semibold text-ink">What to say when you call</h2><p>{res.what_to_say}</p></div>}
          <ul className="rule">
            {res.options.map((o) => (
              <li key={o.id} className="rule py-4">
                <h3 className="text-lg font-bold">{o.name}</h3>
                <p className="text-sm text-muted">{o.type} &middot; {o.district}{o.timing ? ` &middot; ${o.timing}` : ""} &middot; Free</p>
                <p className="mt-1">{o.address}</p>
                <div className="mt-2 flex flex-wrap items-center gap-3">
                  {/^[\d\- ]+$/.test(o.phone) ? <a className="btn !py-2" href={`tel:${o.phone.replace(/[^\d]/g, "")}`}>Call {o.phone}</a> : <span className="font-semibold">{o.phone}</span>}
                  {o.website && <a className="underline" href={o.website} target="_blank" rel="noreferrer">Website</a>}
                  {o.verified === false && <span className="text-sm text-amber-900">Please confirm the number before visiting</span>}
                </div>
              </li>
            ))}
          </ul>
        </div>
      )}
    </Layout>
  );
}
