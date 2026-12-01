import { useState } from "react";
import Layout from "../components/Layout";
import { Icon } from "../components/icons";
import { ErrorBox, Field, LanguageSelect, Notice, Spinner, Tip } from "../components/ui";
import { api, errorMessage } from "../lib/api";
import { SOS } from "../lib/constants";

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

  const aside = (
    <Tip title="Helplines that always work">
      <ul className="space-y-1.5">{SOS.map((s) => <li key={s.n}><a href={`tel:${s.n}`} className="font-semibold text-ink">{s.n}</a> <span className="text-muted">{s.l}</span></li>)}</ul>
    </Tip>
  );

  return (
    <Layout title="Find free legal aid" icon="pin" aside={aside} intro="Everyone who cannot afford a lawyer has a right to a free one.">
      <form onSubmit={submit} className="space-y-5">
        <Field label="Your situation" id="s">
          <textarea id="s" required rows={3} className="field" value={f.situation} onChange={set("situation")} placeholder="For example: my brother was arrested and we need a lawyer" />
        </Field>
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="District" id="d"><input id="d" required className="field" value={f.district} onChange={set("district")} /></Field>
          <Field label="State" id="st"><input id="st" className="field" value={f.state} onChange={set("state")} /></Field>
        </div>
        <LanguageSelect value={language} onChange={setLanguage} label="Instructions in" />
        <button className="btn w-full sm:w-auto" disabled={busy}>{busy ? "Searching..." : "Find help"}</button>
      </form>
      {busy && <Spinner />}
      <ErrorBox message={err} />
      {res && (
        <div className="mt-8 space-y-6 border-t border-ink-100 pt-6">
          {res.note && <Notice tone="ink">{res.note}</Notice>}
          {res.what_to_say && (
            <div className="rounded-lg bg-ink-50 p-5">
              <h2 className="text-xl font-bold">What to say when you call</h2>
              <p className="mt-1">{res.what_to_say}</p>
            </div>
          )}
          <ul className="divide-rows">
            {res.options.map((o) => (
              <li key={o.id} className="grid gap-3 py-5 md:grid-cols-[1fr_auto] md:items-center md:gap-6">
                <div>
                  <h3 className="text-xl font-bold">{o.name}</h3>
                  <p className="text-sm text-muted">{o.type} · {o.district}{o.timing ? ` · ${o.timing}` : ""} · Free</p>
                  <p className="mt-1">{o.address}</p>
                  {o.verified === false && <p className="mt-1 text-sm text-marigold-700">Please confirm the number before you go.</p>}
                  {o.website && <a className="mt-1 inline-block text-sm font-semibold text-ink underline" href={o.website} target="_blank" rel="noreferrer">Website</a>}
                </div>
                {/^[\d\- ]+$/.test(o.phone)
                  ? <a className="btn" href={`tel:${o.phone.replace(/[^\d]/g, "")}`}><Icon name="phone" />Call {o.phone}</a>
                  : <span className="font-semibold text-ink">{o.phone}</span>}
              </li>
            ))}
          </ul>
        </div>
      )}
    </Layout>
  );
}
