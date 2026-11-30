import { useEffect, useRef, useState } from "react";
import Layout from "../components/Layout";
import { ErrorBox, FilePick, LanguageSelect, Notice, PdfButton, copy } from "../components/ui";
import { api, errorMessage, fileUrl } from "../lib/api";

const BLANK = { fir_number: "", police_station: "", district: "", state: "", date_of_fir: "", date_of_offence: "", accused_name: "", sections: "", brief_facts: "" };

function Eligibility({ el, law }) {
  const tone = el.eligible === true ? "teal" : el.eligible === false ? "ink" : "amber";
  return (
    <div className="space-y-3">
      <Notice tone={tone}>
        <p className="font-head text-lg font-bold">
          {el.eligible === true ? "Bail looks available" : el.eligible === false ? "Not eligible under this rule yet" : "Cannot be calculated safely"}
          {" "}({el.section})
        </p>
        <p className="mt-1">{el.reason}</p>
      </Notice>
      {el.served_pct != null && (
        <div>
          <div className="relative h-3 rounded bg-slate-200" role="img" aria-label={`${el.served_pct}% of the maximum sentence served; ${el.threshold_pct}% needed`}>
            <div className="h-3 rounded bg-ink" style={{ width: `${Math.min(100, el.served_pct)}%` }} />
            <div className="absolute top-[-4px] h-5 w-0.5 bg-marigold" style={{ left: `${el.threshold_pct}%` }} />
          </div>
          <p className="mt-1 text-sm text-muted">{el.served_pct}% served. Yellow mark: {el.threshold_pct}% needed. Law used: {law.law}{law.assumed ? " (assumed)" : ""}.</p>
        </div>
      )}
      {el.resolved?.length > 0 && <p className="text-sm text-muted">Sections checked: {el.resolved.join("; ")}</p>}
      <ul className="list-disc space-y-1 pl-6 text-[15px] text-muted">{el.caveats.map((c, i) => <li key={i}>{c}</li>)}</ul>
    </div>
  );
}

function Quick() {
  const [f, setF] = useState({ sections: "", months: "", offence: "", first: true, pending: false });
  const [res, setRes] = useState(null); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  async function go(e) {
    e.preventDefault(); setBusy(true); setErr(""); setRes(null);
    try {
      setRes((await api.post("/bail/eligibility", { sections: f.sections.split(/[,;\n]/).map((s) => s.trim()).filter(Boolean), months_in_custody: Number(f.months), is_first_offender: f.first, other_pending_cases: f.pending, date_of_offence: f.offence || null })).data);
    } catch (x) { setErr(errorMessage(x)); }
    setBusy(false);
  }
  return (
    <form onSubmit={go} className="space-y-4">
      <div><label className="label" htmlFor="qs">Sections in the FIR</label>
        <input id="qs" required className="field" value={f.sections} onChange={(e) => setF({ ...f, sections: e.target.value })} placeholder="BNS 303(2), IPC 420" /></div>
      <div className="grid gap-4 sm:grid-cols-2">
        <div><label className="label" htmlFor="qm">Months in custody so far</label>
          <input id="qm" required type="number" min="0" step="0.5" className="field" value={f.months} onChange={(e) => setF({ ...f, months: e.target.value })} /></div>
        <div><label className="label" htmlFor="qo">Date of offence (optional)</label>
          <input id="qo" type="date" className="field" value={f.offence} onChange={(e) => setF({ ...f, offence: e.target.value })} /></div>
      </div>
      <label className="flex items-center gap-2"><input type="checkbox" checked={f.first} onChange={(e) => setF({ ...f, first: e.target.checked })} /> Never convicted before (first-time offender)</label>
      <label className="flex items-center gap-2"><input type="checkbox" checked={f.pending} onChange={(e) => setF({ ...f, pending: e.target.checked })} /> Other cases are also pending against the accused</label>
      <button className="btn" disabled={busy}>Check eligibility</button>
      <ErrorBox message={err} />
      {res && <div className="pt-4"><Eligibility el={res.eligibility} law={res.law} /></div>}
    </form>
  );
}

function Full() {
  const [file, setFile] = useState(null);
  const [fir, setFir] = useState(null);
  const [conf, setConf] = useState(null);
  const [preview, setPreview] = useState(null);
  const [opts, setOpts] = useState({ months: "", first: true, pending: false, language: "English", law: "" });
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [job, setJob] = useState(null);
  const timer = useRef(null);
  useEffect(() => () => clearInterval(timer.current), []);
  const sf = (k) => (e) => setFir({ ...fir, [k]: e.target.value });

  async function read(e) {
    e.preventDefault();
    if (!file) return setErr("Choose a photo or PDF of the FIR first.");
    setBusy(true); setErr("");
    const fd = new FormData(); fd.append("file", file);
    try {
      const { data } = await api.post("/bail/extract", fd);
      const x = data.fir_data;
      setFir({ ...BLANK, ...x, sections: (x.sections_charged || []).join(", ") }); setConf(data.confidence); setPreview(data);
    } catch (x) { setErr(errorMessage(x)); }
    setBusy(false);
  }
  const payload = () => ({ ...fir, sections_charged: fir.sections.split(/[,;\n]/).map((s) => s.trim()).filter(Boolean) });
  async function recheck() {
    try { setPreview((await api.post("/bail/preview", payload())).data); } catch { /* ignore */ }
  }
  async function generate(e) {
    e.preventDefault(); setErr(""); setBusy(true); setJob(null);
    const fd = new FormData();
    fd.append("fir_data", JSON.stringify(payload()));
    fd.append("months_in_custody", opts.months); fd.append("is_first_offender", opts.first);
    fd.append("other_pending_cases", opts.pending); fd.append("language", opts.language);
    if (opts.law) fd.append("law_override", opts.law);
    try {
      const { data } = await api.post("/bail/jobs", fd);
      timer.current = setInterval(async () => {
        try {
          const j = (await api.get(`/bail/jobs/${data.job_id}`)).data;
          setJob(j);
          if (j.status === "done" || j.status === "error") { clearInterval(timer.current); setBusy(false); if (j.error) setErr(j.error); }
        } catch (x) { clearInterval(timer.current); setBusy(false); setErr(errorMessage(x)); }
      }, 1500);
    } catch (x) { setErr(errorMessage(x)); setBusy(false); }
  }

  if (!fir) {
    return (
      <form onSubmit={read} className="space-y-4">
        <FilePick file={file} onFile={setFile} label="Step 1. Upload the FIR (photo or PDF)" hint="You will be able to check and correct what we read before anything is drafted." />
        <div className="flex flex-wrap gap-3">
          <button className="btn" disabled={busy}>{busy ? "Reading the FIR..." : "Read the FIR"}</button>
          <button type="button" className="btn-alt" onClick={() => { setFir({ ...BLANK }); setConf(null); }}>I will type the details</button>
        </div>
        <ErrorBox message={err} />
      </form>
    );
  }
  const result = job?.result;
  return (
    <div className="space-y-8">
      <form onSubmit={generate} className="space-y-6">
        <section className="space-y-3">
          <h2 className="text-xl font-semibold">Step 2. Check the details</h2>
          {conf !== null && conf < 0.8 && <Notice>We could only read {Math.round(conf * 100)}% of the key fields. Please fill in or correct anything missing.</Notice>}
          <div className="grid gap-3 sm:grid-cols-2">
            {[["fir_number", "FIR number"], ["police_station", "Police station"], ["district", "District"], ["state", "State"], ["date_of_fir", "Date of FIR (DD/MM/YYYY)"], ["date_of_offence", "Date of offence (DD/MM/YYYY)"], ["accused_name", "Accused name"]].map(([k, l]) => (
              <div key={k}><label className="label" htmlFor={k}>{l}</label><input id={k} className="field" value={fir[k] || ""} onChange={sf(k)} onBlur={k.startsWith("date") ? recheck : undefined} /></div>
            ))}
          </div>
          <div><label className="label" htmlFor="secs">Sections charged (comma separated)</label>
            <input id="secs" required className="field" value={fir.sections} onChange={sf("sections")} onBlur={recheck} placeholder="BNS 303(2), IPC 420" />
            {preview && (
              <ul className="mt-2 text-sm">
                {preview.sections.map((s) => <li key={s.label} className={s.found ? "text-teal" : "text-brick"}>{s.label}: {s.found ? s.title : "not in our data. Eligibility cannot be calculated for it"}</li>)}
                <li className="text-muted">Law: {preview.law.law}{preview.law.assumed ? " (assumed because no date was given)" : ""}</li>
              </ul>
            )}
          </div>
          <div><label className="label" htmlFor="facts">Brief facts (optional)</label><textarea id="facts" rows={3} className="field" value={fir.brief_facts || ""} onChange={sf("brief_facts")} /></div>
        </section>

        <section className="space-y-3">
          <h2 className="text-xl font-semibold">Step 3. About the accused</h2>
          <div className="grid gap-4 sm:grid-cols-2">
            <div><label className="label" htmlFor="m">Months in custody</label><input id="m" required type="number" min="0" step="0.5" className="field" value={opts.months} onChange={(e) => setOpts({ ...opts, months: e.target.value })} /></div>
            <LanguageSelect value={opts.language} onChange={(v) => setOpts({ ...opts, language: v })} label="Application language" />
          </div>
          <label className="flex items-center gap-2"><input type="checkbox" checked={opts.first} onChange={(e) => setOpts({ ...opts, first: e.target.checked })} /> Never convicted before (first-time offender)</label>
          <label className="flex items-center gap-2"><input type="checkbox" checked={opts.pending} onChange={(e) => setOpts({ ...opts, pending: e.target.checked })} /> Other cases are also pending</label>
          <div><label className="label" htmlFor="law">Law (leave on automatic unless you are sure)</label>
            <select id="law" className="field" value={opts.law} onChange={(e) => setOpts({ ...opts, law: e.target.value })}>
              <option value="">Automatic from the dates</option><option value="IPC">Old law: IPC / CrPC (offence before 1 July 2024)</option><option value="BNS">New law: BNS / BNSS</option>
            </select></div>
        </section>
        <div className="flex gap-3">
          <button className="btn" disabled={busy}>{busy ? "Working..." : "Create bail application"}</button>
          <button type="button" className="btn-alt" disabled={busy} onClick={() => { setFir(null); setJob(null); setErr(""); }}>Start over</button>
        </div>
      </form>
      <ErrorBox message={err} />

      {job && (
        <section aria-live="polite">
          <ol className="space-y-1">
            {job.steps.map((s) => (
              <li key={s.id} className={s.state === "done" ? "text-teal" : s.state === "running" ? "font-semibold text-ink" : "text-slate-400"}>
                {s.state === "done" ? "Done: " : s.state === "running" ? "Now: " : s.state === "skipped" ? "Skipped: " : ""}{s.label}
              </li>
            ))}
          </ol>
        </section>
      )}
      {result?.status === "success" && (
        <section className="space-y-4">
          <Eligibility el={result.bail_eligibility} law={result.applicable_law} />
          {result.warnings.map((w, i) => <Notice key={i}>{w}</Notice>)}
          {result.flagged_sections.length > 0 && <Notice tone="red"><strong>A lawyer must check:</strong><ul className="list-disc pl-5">{result.flagged_sections.map((f, i) => <li key={i}>{f}</li>)}</ul></Notice>}
          <p>To be filed in the <strong>{result.court_name}</strong>. Drafting confidence: {Math.round(result.confidence_score * 100)}%.</p>
          <div className="flex flex-wrap gap-3">
            <PdfButton url={fileUrl(result.pdf_url)}>Download application (PDF)</PdfButton>
            <button className="btn-alt" onClick={() => copy(result.draft_text)}>Copy text</button>
          </div>
          <details><summary className="cursor-pointer font-semibold text-ink">Read the draft</summary>
            <pre className="mt-2 whitespace-pre-wrap rounded-md border border-slate-300 bg-white p-4 font-body text-[16px]">{result.draft_text}</pre></details>
          <p className="text-sm text-muted">The PDF link works for 30 minutes. Take it to a legal aid lawyer (call 15100) before filing.</p>
        </section>
      )}
    </div>
  );
}

export default function BailHelp() {
  const [tab, setTab] = useState("quick");
  return (
    <Layout title="Bail help" intro="Find out if an undertrial prisoner can get bail under the new law, and get a ready application.">
      <div role="tablist" className="mb-6 flex gap-2 border-b border-slate-300">
        {[["quick", "Quick eligibility check"], ["full", "Bail application (PDF)"]].map(([k, l]) => (
          <button key={k} role="tab" aria-selected={tab === k} onClick={() => setTab(k)}
            className={`-mb-px border-b-4 px-3 py-2 font-semibold ${tab === k ? "border-marigold text-ink" : "border-transparent text-muted"}`}>{l}</button>
        ))}
      </div>
      {tab === "quick" ? <Quick /> : <Full />}
    </Layout>
  );
}
