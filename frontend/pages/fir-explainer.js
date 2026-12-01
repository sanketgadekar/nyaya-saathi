import { useState } from "react";
import Layout from "../components/Layout";
import { Icon } from "../components/icons";
import { ErrorBox, FilePick, LanguageSelect, Notice, Spinner, Tip } from "../components/ui";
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
  const u = res?.status === "success" && URGENCY[res.urgency];

  const aside = (
    <>
      <Tip title="For a clear photo">
        <ul className="list-disc space-y-1 pl-5">
          <li>Lay the FIR flat in daylight.</li>
          <li>Keep all four corners in the picture.</li>
          <li>No shadows or fingers over the text.</li>
          <li>Several pages? Upload the first page or make one PDF.</li>
        </ul>
      </Tip>
      <Tip title="Your privacy" tone="ink"><p>The photo is deleted from our server as soon as it has been read.</p></Tip>
    </>
  );

  return (
    <Layout title="Understand my FIR" icon="file" aside={aside}
      intro="Upload a clear photo of the FIR. We read it, look up each section, and explain it in simple words.">
      <form onSubmit={submit} className="space-y-5">
        <FilePick file={file} onFile={setFile} />
        <LanguageSelect value={language} onChange={setLanguage} label="Explain in" />
        <button className="btn w-full sm:w-auto" disabled={busy}>{busy ? "Reading..." : "Explain this FIR"}</button>
      </form>
      {busy && <Spinner text="Reading the FIR and looking up each section. About 15 seconds." />}
      <ErrorBox message={err} />

      {res?.status === "low_confidence" && <div className="mt-6"><Notice tone="red">{res.message}</Notice></div>}
      {res?.status === "success" && (
        <div className="mt-8 space-y-6 border-t border-ink-100 pt-6">
          <div className={`note items-center ${u.cls}`}><Icon name="alert" className="h-6 w-6 shrink-0" /><strong className="font-head text-xl">{u.text}</strong></div>
          {!res.ai_available && <Notice>The AI explainer is offline, so these are standard explanations.</Notice>}
          {res.law.assumed && <Notice>No date was found on the FIR, so we assumed the new law (BNS). If the offence happened before 1 July 2024 it is the old IPC, so please check with a lawyer.</Notice>}
          {res.summary && <p className="text-xl leading-relaxed">{res.summary}</p>}

          <section>
            <h2 className="text-2xl font-bold">Charges under {res.law.law}</h2>
            <ul className="divide-rows mt-2">
              {res.charges.map((c) => (
                <li key={c.label} className="grid gap-2 py-5 md:grid-cols-[170px_1fr] md:gap-6">
                  <div>
                    <p className="font-head text-xl font-bold text-ink">{c.label}</p>
                    {c.found && <span className={`badge mt-1 ${c.bailable ? "bg-teal-50 text-teal" : "bg-brick-50 text-brick"}`}>{c.bailable ? "Bailable" : "Non-bailable"}</span>}
                  </div>
                  <div>
                    {c.title && <h3 className="text-lg font-bold">{c.title}</h3>}
                    {c.plain && <p className="mt-1">{c.plain}</p>}
                    {c.found && <p className="mt-2 text-sm text-muted">Maximum punishment: {c.punishment}. Same offence in the {c.equivalent?.startsWith("BNS") ? "new" : "old"} law: {c.equivalent}.</p>}
                    {c.note && <p className="mt-1 text-sm text-marigold-700">{c.note}</p>}
                  </div>
                </li>
              ))}
            </ul>
          </section>

          <section className="rounded-lg bg-ink-50 p-5">
            <h2 className="text-2xl font-bold">What to do now</h2>
            <ul className="mt-3 space-y-2">
              {res.next_steps.map((s, i) => <li key={i} className="flex gap-3"><Icon name="check" className="mt-1 h-5 w-5 shrink-0 text-teal" strokeWidth={2.5} /><span>{s}</span></li>)}
            </ul>
          </section>
        </div>
      )}
    </Layout>
  );
}
