import { useEffect, useState } from "react";
import Layout from "../components/Layout";
import { CopyButton, ErrorBox, Field, LanguageSelect, Notice, PdfButton, Spinner, Tip } from "../components/ui";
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

  useEffect(() => { api.get("/documents/types").then((r) => setTypes(r.data.types)).catch(() => {}); }, []);
  const current = types.find((t) => t.id === docType);

  async function submit(e) {
    e.preventDefault();
    setBusy(true); setErr(""); setRes(null);
    try { setRes((await api.post("/documents/draft", { situation, document_type: docType, language, user_details: { ...d, ...extra } })).data); }
    catch (x) { setErr(errorMessage(x)); }
    setBusy(false);
  }

  const aside = (
    <>
      <Tip title="Document types">
        <ul className="list-disc space-y-1 pl-5">{types.map((t) => <li key={t.id}>{t.name}</li>)}</ul>
      </Tip>
      <Tip title="Before you file" tone="ink"><p>Fill every [blank] in the draft, then show it to a legal aid lawyer. Call 15100 for free help.</p></Tip>
    </>
  );

  return (
    <Layout title="Make a document" icon="pen" aside={aside} intro="Describe your problem. We pick the right document, draft it, and give you a PDF.">
      <form onSubmit={submit} className="space-y-6">
        <Field label="Which document?" id="t">
          <select id="t" className="field" value={docType} onChange={(e) => { setDocType(e.target.value); setExtra({}); }}>
            <option value="auto">Choose for me</option>
            {types.map((t) => <option key={t.id} value={t.id}>{t.name}</option>)}
          </select>
        </Field>
        <Field label="What is the problem?" id="s" hint="The more facts you give (dates, names, amounts), the fewer blanks the document will have.">
          <textarea id="s" required minLength={10} rows={5} className="field" value={situation} onChange={(e) => setSituation(e.target.value)} />
        </Field>
        <fieldset className="grid gap-4 sm:grid-cols-2">
          <legend className="label mb-2">Your details (printed on the document)</legend>
          {["name", "phone", "district", "state"].map((k) => (
            <input key={k} className="field" placeholder={human(k)} aria-label={human(k)} value={d[k]} onChange={(e) => setD({ ...d, [k]: e.target.value })} />
          ))}
          <input className="field sm:col-span-2" placeholder="Address" aria-label="Address" value={d.address} onChange={(e) => setD({ ...d, address: e.target.value })} />
        </fieldset>
        {current && current.fields.length > 0 && (
          <fieldset className="grid gap-4 rounded-lg bg-mist p-4 sm:grid-cols-2">
            <legend className="label mb-2 px-1">Details for a {current.name} (leave blank if unknown)</legend>
            {current.fields.map((k) => (
              <input key={k} className="field" placeholder={human(k)} aria-label={human(k)} value={extra[k] || ""} onChange={(e) => setExtra({ ...extra, [k]: e.target.value })} />
            ))}
          </fieldset>
        )}
        <LanguageSelect value={language} onChange={setLanguage} label="Document language" />
        <button className="btn w-full sm:w-auto" disabled={busy}>{busy ? "Drafting..." : "Draft my document"}</button>
      </form>
      {busy && <Spinner text="Drafting. About 20 seconds." />}
      <ErrorBox message={err} />

      {res && (
        <div className="mt-8 space-y-4 border-t border-ink-100 pt-6">
          <h2 className="text-2xl font-bold">{res.document_name}</h2>
          {res.auto_detected && !res.detection_confident && <Notice>We were not sure which document you need, so we made a legal notice. Pick a document type above and draft again if this is wrong.</Notice>}
          {!res.translation_ok && <Notice tone="red">Translation failed, so this is in English.</Notice>}
          {res.placeholders.length > 0 && <Notice>Fill these in before you use it: {res.placeholders.join(", ")}</Notice>}
          <pre className="draft">{res.draft}</pre>
          <div className="flex flex-wrap gap-3"><PdfButton url={fileUrl(res.pdf_url)} /><CopyButton text={res.draft} /></div>
          <p className="text-sm text-muted">The PDF link works for 30 minutes.</p>
        </div>
      )}
    </Layout>
  );
}
