import { useEffect, useState } from "react";
import Layout from "../components/Layout";
import { ErrorBox, LanguageSelect, Notice, PdfButton, Spinner, copy } from "../components/ui";
import { api, errorMessage, fileUrl } from "../lib/api";

const human = (k) => k.replace(/_/g, " ").replace(/^./, (c) => c.toUpperCase());

export default function Documents() {
  const [types, setTypes] = useState([]);
  const [docType, setDocType] = useState("auto");
  const [situation, setSituation] = useState("");
  const [language, setLanguage] = useState("English");
  const [d, setD] = useState({ name: "", address: "", phone: "", district: "", state: "" });
  const [extra, setExtra] = useState({});
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [res, setRes] = useState(null);
  const [copied, setCopied] = useState(false);

  useEffect(() => { api.get("/documents/types").then((r) => setTypes(r.data.types)).catch(() => {}); }, []);
  const current = types.find((t) => t.id === docType);

  async function submit(e) {
    e.preventDefault();
    setBusy(true); setErr(""); setRes(null);
    try {
      const details = { ...d, ...extra };
      setRes((await api.post("/documents/draft", { situation, document_type: docType, language, user_details: details })).data);
    } catch (x) { setErr(errorMessage(x)); }
    setBusy(false);
  }
  return (
    <Layout title="Make a document" intro="Describe your problem. We pick the right document, draft it, and give you a PDF." wide>
      <form onSubmit={submit} className="space-y-4">
        <div><label className="label" htmlFor="t">Document</label>
          <select id="t" className="field" value={docType} onChange={(e) => { setDocType(e.target.value); setExtra({}); }}>
            <option value="auto">Choose for me</option>
            {types.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
          </select></div>
        <div><label className="label" htmlFor="s">What is the problem?</label>
          <textarea id="s" required minLength={10} rows={5} className="field" value={situation} onChange={(e) => setSituation(e.target.value)} /></div>
        <fieldset className="grid gap-3 sm:grid-cols-2">
          <legend className="label">Your details (printed on the document)</legend>
          {["name", "phone", "district", "state"].map((k) => (
            <input key={k} className="field" placeholder={human(k)} aria-label={human(k)} value={d[k]} onChange={(e) => setD({ ...d, [k]: e.target.value })} />
          ))}
          <input className="field sm:col-span-2" placeholder="Address" aria-label="Address" value={d.address} onChange={(e) => setD({ ...d, address: e.target.value })} />
        </fieldset>
        {current && current.fields.length > 0 && (
          <fieldset className="grid gap-3 sm:grid-cols-2">
            <legend className="label">Details for a {current.name} (leave blank if unknown)</legend>
            {current.fields.map((k) => (
              <input key={k} className="field" placeholder={human(k)} aria-label={human(k)} value={extra[k] || ""} onChange={(e) => setExtra({ ...extra, [k]: e.target.value })} />
            ))}
          </fieldset>
        )}
        <LanguageSelect value={language} onChange={setLanguage} label="Document language" />
        <button className="btn" disabled={busy}>{busy ? "Drafting..." : "Draft my document"}</button>
      </form>
      {busy && <Spinner text="Drafting. This takes about 20 seconds." />}
      <ErrorBox message={err} />

      {res && (
        <div className="mt-8 space-y-4">
          <h2 className="text-2xl font-bold">{res.document_name}</h2>
          {res.auto_detected && !res.detection_confident && <Notice>We were not sure which document you need, so we made a legal notice. Pick a document type above and draft again if this is wrong.</Notice>}
          {!res.translation_ok && <Notice tone="red">Translation failed, so this is in English.</Notice>}
          {res.placeholders.length > 0 && <Notice>Fill in these before you use it: {res.placeholders.join(", ")}</Notice>}
          <pre className="whitespace-pre-wrap rounded-md border border-slate-300 bg-white p-4 font-body text-[16px]">{res.draft}</pre>
          <div className="flex flex-wrap gap-3">
            <PdfButton url={fileUrl(res.pdf_url)} />
            <button className="btn-alt" onClick={() => { copy(res.draft); setCopied(true); }}>{copied ? "Copied" : "Copy text"}</button>
          </div>
          <p className="text-sm text-muted">The PDF link works for 30 minutes. Have a lawyer or legal aid office check the document before you file it.</p>
        </div>
      )}
    </Layout>
  );
}
