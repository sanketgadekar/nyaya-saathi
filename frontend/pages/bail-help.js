import { useEffect, useRef, useState } from "react";
import Layout from "../components/Layout";
import { Icon } from "../components/icons";
import { CopyButton, ErrorBox, Field, FilePick, LanguageSelect, Notice, PdfButton, Steps, Tip } from "../components/ui";
import { api, errorMessage, fileUrl } from "../lib/api";

const BLANK = { fir_number: "", police_station: "", district: "", state: "", date_of_fir: "", date_of_offence: "", accused_name: "", sections: "", brief_facts: "" };
const splitSecs = (s) => s.split(/[,;\n]/).map((x) => x.trim()).filter(Boolean);

function Eligibility({ el, law }) {
  const tone = el.eligible === true ? "teal" : el.eligible === false ? "ink" : "amber";
  const head = el.eligible === true ? "Bail looks available" : el.eligible === false ? "Not eligible under this rule yet" : "Cannot be calculated safely";
  return (
    <div className="space-y-4">
      <Notice tone={tone}>
        <p className="font-head text-xl font-bold">{head} <span className="font-body text-base font-normal">({el.section})</span></p>
        <p className="mt-1">{el.reason}</p>
      </Notice>
      {el.served_pct != null && (
        <div>
          <div className="mb-1.5 flex justify-between text-sm"><span className="font-semibold text-ink">Served: {el.served_pct}%</span><span className="text-marigold-700">Needed: {el.threshold_pct}%</span></div>
          <div className="relative h-4 rounded-full bg-ink-100" role="img" aria-label={`${el.served_pct}% of the maximum sentence served; ${el.threshold_pct}% needed`}>
            <div className={`h-4 rounded-full ${el.eligible ? "bg-teal" : "bg-ink"}`} style={{ width: `${Math.min(100, el.served_pct)}%` }} />
            <div className="absolute -top-1 h-6 w-1 rounded bg-marigold" style={{ left: `calc(${el.threshold_pct}% - 2px)` }} />
          </div>
          <p className="mt-2 text-sm text-muted">Law used: {law.law}{law.assumed ? " (assumed)" : ""}. Maximum sentence: {el.max_years} years.</p>
        </div>
      )}
      {el.resolved?.length > 0 && <p className="text-sm text-muted">Sections checked: {el.resolved.join("; ")}</p>}
      {el.caveats?.length > 0 && (
        <details className="rounded-md bg-mist px-4 py-3 text-[15px]">
          <summary className="cursor-pointer font-semibold text-ink">Things a lawyer will check ({el.caveats.length})</summary>
          <ul className="mt-2 list-disc space-y-1 pl-5 text-muted">{el.caveats.map((c, i) => <li key={i}>{c}</li>)}</ul>
        </details>
      )}
    </div>
  );
}

function Quick() {
  const [f, setF] = useState({ sections: "", months: "", offence: "", first: true, pending: false });
  const [res, setRes] = useState(null); const [err, setErr] = useState(""); const [busy, setBusy] = useState(false);
  async function go(e) {
    e.preventDefault(); setBusy(true); setErr(""); setRes(null);
    try {
      setRes((await api.post("/bail/eligibility", { sections: splitSecs(f.sections), months_in_custody: Number(f.months), is_first_offender: f.first, other_pending_cases: f.pending, date_of_offence: f.offence || null })).data);
    } catch (x) { setErr(errorMessage(x)); }
    setBusy(false);
  }
  return (
    <form onSubmit={go} className="space-y-5">
      <Field label="Sections in the FIR" id="qs" hint="Separate with commas. Example: BNS 303(2), IPC 420"><input id="qs" required className="field" value={f.sections} onChange={(e) => setF({ ...f, sections: e.target.value })} /></Field>
      <div className="grid gap-4 sm:grid-cols-2">
        <Field label="Months in custody so far" id="qm"><input id="qm" required type="number" inputMode="decimal" min="0" step="0.5" className="field" value={f.months} onChange={(e) => setF({ ...f, months: e.target.value })} /></Field>
        <Field label="Date of offence (optional)" id="qo"><input id="qo" type="date" className="field" value={f.offence} onChange={(e) => setF({ ...f, offence: e.target.value })} /></Field>
      </div>
      <label className="flex min-h-[44px] items-center gap-3"><input className="h-5 w-5 accent-[#1B2A5C]" type="checkbox" checked={f.first} onChange={(e) => setF({ ...f, first: e.target.checked })} />Never convicted before (first-time offender)</label>
      <label className="flex min-h-[44px] items-center gap-3"><input className="h-5 w-5 accent-[#1B2A5C]" type="checkbox" checked={f.pending} onChange={(e) => setF({ ...f, pending: e.target.checked })} />Other cases are also pending against the accused</label>
      <button className="btn w-full sm:w-auto" disabled={busy}>{busy ? "Checking..." : "Check eligibility"}</button>
      <ErrorBox message={err} />
      {res && <div className="border-t border-ink-100 pt-6"><Eligibility el={res.eligibility} law={res.law} /></div>}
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
      setFir({ ...BLANK, ...data.fir_data, sections: (data.fir_data.sections_charged || []).join(", ") }); setConf(data.confidence); setPreview(data);
    } catch (x) { setErr(errorMessage(x)); }
    setBusy(false);
  }
  const payload = () => ({ ...fir, sections_charged: splitSecs(fir.sections) });
  async function recheck() { try { setPreview((await api.post("/bail/preview", payload())).data); } catch { /* ignore */ } }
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
      <form onSubmit={read} className="space-y-5">
        <h2 className="text-2xl font-bold"><span className="mr-2 text-marigold-700">1.</span>Upload the FIR</h2>
        <FilePick file={file} onFile={setFile} label="Photo or PDF of the FIR" hint="You will check and correct what we read before anything is drafted." />
        <div className="flex flex-wrap gap-3">
          <button className="btn w-full sm:w-auto" disabled={busy}>{busy ? "Reading the FIR..." : "Read the FIR"}</button>
          <button type="button" className="btn-alt w-full sm:w-auto" onClick={() => { setFir({ ...BLANK }); setConf(null); }}>I will type the details</button>
        </div>
        <ErrorBox message={err} />
      </form>
    );
  }
  const result = job?.result;
  return (
    <div className="space-y-10">
      <form onSubmit={generate} className="space-y-10">
        <section className="space-y-4">
          <h2 className="text-2xl font-bold"><span className="mr-2 text-marigold-700">2.</span>Check the details</h2>
          {conf !== null && conf < 0.8 && <Notice>We could only read {Math.round(conf * 100)}% of the key fields. Please fill in or correct anything missing.</Notice>}
          <div className="grid gap-4 sm:grid-cols-2">
            {[["fir_number", "FIR number"], ["police_station", "Police station"], ["district", "District"], ["state", "State"], ["date_of_fir", "Date of FIR (DD/MM/YYYY)"], ["date_of_offence", "Date of offence (DD/MM/YYYY)"]].map(([k, l]) => (
              <Field key={k} label={l} id={k}><input id={k} className="field" value={fir[k] || ""} onChange={sf(k)} onBlur={k.startsWith("date") ? recheck : undefined} /></Field>
            ))}
            <div className="sm:col-span-2"><Field label="Accused name" id="accused_name"><input id="accused_name" className="field" value={fir.accused_name || ""} onChange={sf("accused_name")} /></Field></div>
          </div>
          <Field label="Sections charged (comma separated)" id="secs" hint="Example: BNS 303(2), IPC 420">
            <input id="secs" required className="field" value={fir.sections} onChange={sf("sections")} onBlur={recheck} />
          </Field>
          {preview && (
            <ul className="space-y-1 rounded-md bg-mist px-4 py-3 text-[15px]">
              {preview.sections.map((s) => (
                <li key={s.label} className={`flex items-start gap-2 ${s.found ? "text-teal" : "text-brick"}`}>
                  <Icon name={s.found ? "check" : "alert"} className="mt-1 h-4 w-4 shrink-0" strokeWidth={2.5} />
                  <span><strong>{s.label}</strong>: {s.found ? s.title : "not in our data. Eligibility cannot be calculated for it."}</span>
                </li>
              ))}
              <li className="text-muted">Law: {preview.law.law}{preview.law.assumed ? " (assumed because no date was given)" : ""}</li>
            </ul>
          )}
          <Field label="Brief facts (optional)" id="facts"><textarea id="facts" rows={3} className="field" value={fir.brief_facts || ""} onChange={sf("brief_facts")} /></Field>
        </section>

        <section className="space-y-4">
          <h2 className="text-2xl font-bold"><span className="mr-2 text-marigold-700">3.</span>About the accused</h2>
          <div className="grid gap-4 sm:grid-cols-2">
            <Field label="Months in custody" id="m"><input id="m" required type="number" inputMode="decimal" min="0" step="0.5" className="field" value={opts.months} onChange={(e) => setOpts({ ...opts, months: e.target.value })} /></Field>
            <LanguageSelect value={opts.language} onChange={(v) => setOpts({ ...opts, language: v })} label="Application language" />
          </div>
          <label className="flex min-h-[44px] items-center gap-3"><input className="h-5 w-5 accent-[#1B2A5C]" type="checkbox" checked={opts.first} onChange={(e) => setOpts({ ...opts, first: e.target.checked })} />Never convicted before (first-time offender)</label>
          <label className="flex min-h-[44px] items-center gap-3"><input className="h-5 w-5 accent-[#1B2A5C]" type="checkbox" checked={opts.pending} onChange={(e) => setOpts({ ...opts, pending: e.target.checked })} />Other cases are also pending</label>
          <Field label="Which law applies?" id="law" hint="Leave on automatic unless you are sure.">
            <select id="law" className="field" value={opts.law} onChange={(e) => setOpts({ ...opts, law: e.target.value })}>
              <option value="">Automatic from the dates</option><option value="IPC">Old law: IPC / CrPC (offence before 1 July 2024)</option><option value="BNS">New law: BNS / BNSS</option>
            </select>
          </Field>
        </section>
        <div className="flex flex-wrap gap-3">
          <button className="btn w-full sm:w-auto" disabled={busy}>{busy ? "Working..." : "Create bail application"}</button>
          <button type="button" className="btn-alt w-full sm:w-auto" disabled={busy} onClick={() => { setFir(null); setJob(null); setErr(""); }}>Start over</button>
        </div>
      </form>
      <ErrorBox message={err} />

      {job && (
        <section className="rounded-lg bg-mist p-5" aria-label="Progress">
          <h2 className="mb-2 text-xl font-bold">{job.status === "done" ? "Your application is ready" : "Preparing your application"}</h2>
          <Steps steps={job.steps} />
        </section>
      )}
      {result?.status === "success" && (
        <section className="space-y-5 border-t border-ink-100 pt-8">
          <Eligibility el={result.bail_eligibility} law={result.applicable_law} />
          {result.warnings.map((w, i) => <Notice key={i}>{w}</Notice>)}
          {result.flagged_sections.length > 0 && <Notice tone="red"><strong>A lawyer must check:</strong><ul className="mt-1 list-disc pl-5">{result.flagged_sections.map((f, i) => <li key={i}>{f}</li>)}</ul></Notice>}
          <p>To be filed in the <strong>{result.court_name}</strong>. Drafting confidence: <strong>{Math.round(result.confidence_score * 100)}%</strong>.</p>
          <div className="flex flex-wrap gap-3"><PdfButton url={fileUrl(result.pdf_url)}>Download application (PDF)</PdfButton><CopyButton text={result.draft_text} /></div>
          <details><summary className="cursor-pointer text-lg font-semibold text-ink">Read the draft</summary><pre className="draft mt-3">{result.draft_text}</pre></details>
          <p className="text-sm text-muted">The PDF link works for 30 minutes. Take it to a legal aid lawyer (call 15100) before filing.</p>
        </section>
      )}
    </div>
  );
}

export default function BailHelp() {
  const [tab, setTab] = useState("quick");
  const aside = (
    <>
      <Tip title="What is Section 479?">
        <p>Under BNSS Section 479, an undertrial who has been in jail for one-third (first-time offender) or one-half of the maximum sentence for the offence can be released on bail.</p>
        <p>It does not apply to offences punishable with death or life imprisonment, or when other cases are pending.</p>
      </Tip>
      <Tip title="Need a lawyer?" tone="ink"><p>Free legal aid is your right. Call <a className="font-semibold" href="tel:15100">15100</a>.</p></Tip>
    </>
  );
  return (
    <Layout title="Bail help" icon="scale" aside={aside} intro="Find out if an undertrial prisoner can get bail, and get a ready application.">
      <div role="tablist" aria-label="Bail tools" className="mb-6 grid grid-cols-2 gap-1 rounded-lg bg-mist p-1">
        {[["quick", "Quick check"], ["full", "Full application"]].map(([k, l]) => (
          <button key={k} role="tab" aria-selected={tab === k} onClick={() => setTab(k)}
            className={`min-h-[46px] rounded-md px-3 font-semibold transition-colors ${tab === k ? "bg-white text-ink shadow-sm" : "text-muted hover:text-ink"}`}>{l}</button>
        ))}
      </div>
      {tab === "quick" ? <Quick /> : <Full />}
    </Layout>
  );
}
