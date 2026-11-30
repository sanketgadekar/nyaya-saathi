import { useState } from "react";
import Layout from "../components/Layout";
import { ErrorBox, FilePick, LanguageSelect, Notice, Spinner } from "../components/ui";
import { api, errorMessage } from "../lib/api";
import { URGENCY } from "../lib/constants";

export default function FirExplainer() {
  const [file, setFile] = useState(null);
  const [language, setLanguage] = useState("English");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [res, setRes] = useState(null);

  async function submit(e) {
    e.preventDefault();
    if (!file) return setErr("Choose a photo or PDF of the FIR first.");
    setBusy(true); setErr(""); setRes(null);
    const fd = new FormData();
    fd.append("file", file); fd.append("language", language);
    try { setRes((await api.post("/fir/explain", fd)).data); } catch (x) { setErr(errorMessage(x)); }
    setBusy(false);
  }
  const u = res && URGENCY[res.urgency];

  return (
    <Layout title="Understand my FIR" intro="Upload a clear photo of the FIR. We read it, look up each section, and explain it simply.">
      <form onSubmit={submit} className="space-y-4">
        <FilePick file={file} onFile={setFile} hint="Keep all four corners visible and avoid shadows." />
        <LanguageSelect value={language} onChange={setLanguage} label="Explain in" />
        <button className="btn" disabled={busy}>{busy ? "Reading..." : "Explain this FIR"}</button>
      </form>
      {busy && <Spinner text="Reading the FIR and looking up each section. This takes about 15 seconds." />}
      <ErrorBox message={err} />

      {res?.status === "low_confidence" && <div className="mt-6"><Notice tone="red">{res.message}</Notice></div>}
      {res?.status === "success" && (
        <div className="mt-8 space-y-6">
          <div className={`note ${u.cls}`}><strong className="font-head text-lg">{u.text}</strong></div>
          {!res.ai_available && <Notice>The AI explainer is offline, so these are standard explanations.</Notice>}
          {res.law.assumed && <Notice>No date was found on the FIR, so we assumed the new law (BNS). If the offence happened before 1 July 2024 it is the old IPC, so please check with a lawyer.</Notice>}
          {res.summary && <p className="text-lg">{res.summary}</p>}

          <section>
            <h2 className="mb-2 text-xl font-semibold">Charges ({res.law.law})</h2>
            <ul className="rule">
              {res.charges.map((c) => (
                <li key={c.label} className="rule py-4">
                  <div className="flex flex-wrap items-baseline gap-x-3">
                    <h3 className="text-lg font-bold">{c.label}{c.title ? `: ${c.title}` : ""}</h3>
                    {c.found && <span className={`rounded px-2 text-sm font-semibold ${c.bailable ? "bg-teal-50 text-teal" : "bg-red-50 text-brick"}`}>{c.bailable ? "Bailable" : "Non-bailable"}</span>}
                  </div>
                  {c.plain && <p className="mt-1">{c.plain}</p>}
                  {c.found && <p className="mt-1 text-sm text-muted">Maximum punishment: {c.punishment}. Same offence in the {c.equivalent?.startsWith("BNS") ? "new" : "old"} law: {c.equivalent}.</p>}
                  {c.note && <p className="mt-1 text-sm text-amber-900">{c.note}</p>}
                </li>
              ))}
            </ul>
          </section>

          <section>
            <h2 className="mb-2 text-xl font-semibold">What to do now</h2>
            <ul className="list-disc space-y-1 pl-6">{res.next_steps.map((s, i) => <li key={i}>{s}</li>)}</ul>
          </section>
        </div>
      )}
    </Layout>
  );
}
