import { useEffect, useState } from "react";
import { LANGUAGES } from "../lib/constants";
import { Icon } from "./icons";

export function Field({ label, hint, id, children }) {
  return (
    <div>
      <label className="label" htmlFor={id}>{label}</label>
      {children}
      {hint && <p className="mt-1.5 text-sm text-muted">{hint}</p>}
    </div>
  );
}

export function LanguageSelect({ value, onChange, label = "Language", id = "lang" }) {
  return (
    <Field label={label} id={id}>
      <select id={id} className="field" value={value} onChange={(e) => onChange(e.target.value)}>
        {LANGUAGES.map((l) => <option key={l}>{l}</option>)}
      </select>
    </Field>
  );
}

const TONES = {
  amber: ["border-marigold bg-marigold-50 text-marigold-700", "info"],
  teal: ["border-teal bg-teal-50 text-teal", "check"],
  red: ["border-brick bg-brick-50 text-brick", "alert"],
  ink: ["border-ink bg-ink-50 text-ink", "info"],
};

export function Notice({ tone = "amber", children }) {
  const [cls, icon] = TONES[tone];
  return (
    <div className={`note ${cls}`}>
      <Icon name={icon} className="mt-0.5 h-5 w-5 shrink-0" />
      <div className="min-w-0 flex-1 text-slate-800 [&_strong]:text-inherit">{children}</div>
    </div>
  );
}

export function ErrorBox({ message }) {
  if (!message) return null;
  return <div role="alert" className="mt-4"><Notice tone="red">{message}</Notice></div>;
}

export function Spinner({ text = "Working..." }) {
  return (
    <div className="mt-5 flex items-center gap-3 text-muted" role="status" aria-live="polite">
      <span className="spin h-5 w-5 rounded-full border-2 border-ink-200 border-t-ink" />
      <span>{text}</span>
    </div>
  );
}

export function FilePick({ file, onFile, label = "Upload a photo or PDF", hint }) {
  const [preview, setPreview] = useState(null);
  const [drag, setDrag] = useState(false);
  useEffect(() => {
    if (!file || !file.type.startsWith("image/")) return setPreview(null);
    const u = URL.createObjectURL(file);
    setPreview(u);
    return () => URL.revokeObjectURL(u);
  }, [file]);
  return (
    <div>
      <span className="label">{label}</span>
      <label htmlFor="file" onDragOver={(e) => { e.preventDefault(); setDrag(true); }} onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); onFile(e.dataTransfer.files?.[0] || null); }}
        className={`flex cursor-pointer flex-col items-center justify-center gap-2 rounded-lg border-2 border-dashed px-4 py-8 text-center transition-colors ${drag ? "border-marigold bg-marigold-50" : "border-ink-200 bg-mist hover:border-ink hover:bg-ink-50"}`}>
        {preview ? <img src={preview} alt="Selected file preview" className="max-h-52 rounded border border-ink-100 object-contain" />
          : <span className="grid h-12 w-12 place-items-center rounded-full bg-ink text-marigold"><Icon name="upload" className="h-6 w-6" /></span>}
        <span className="font-semibold text-ink">{file ? file.name : "Tap to choose a photo or PDF"}</span>
        <span className="text-sm text-muted">{file ? `${Math.round(file.size / 1024)} KB. Tap to change` : "or drag and drop it here. JPG, PNG, WEBP or PDF, up to 8 MB"}</span>
        <input id="file" type="file" accept="image/*,application/pdf" className="sr-only" onChange={(e) => onFile(e.target.files?.[0] || null)} />
      </label>
      {hint && <p className="mt-1.5 text-sm text-muted">{hint}</p>}
    </div>
  );
}

export function PdfButton({ url, children = "Download PDF" }) {
  return <a className="btn-gold" href={url} target="_blank" rel="noreferrer"><Icon name="download" />{children}</a>;
}

export function CopyButton({ text, label = "Copy text" }) {
  const [done, setDone] = useState(false);
  return (
    <button type="button" className="btn-alt" onClick={() => { navigator.clipboard?.writeText(text); setDone(true); setTimeout(() => setDone(false), 2000); }}>
      <Icon name={done ? "check" : "copy"} />{done ? "Copied" : label}
    </button>
  );
}

/** Side-panel box shown next to forms on laptops (below the form on phones). */
export function Tip({ title, tone = "gold", children }) {
  const c = tone === "gold" ? "border-marigold bg-marigold-50" : "border-ink bg-ink-50";
  return (
    <section className={`rounded-lg border-l-4 p-4 ${c}`}>
      <h2 className="font-head text-lg font-bold">{title}</h2>
      <div className="mt-1.5 space-y-2 text-[15.5px] leading-relaxed text-slate-800">{children}</div>
    </section>
  );
}

export function Steps({ steps }) {
  return (
    <ol className="space-y-1" aria-live="polite">
      {steps.map((s) => (
        <li key={s.id} className="flex items-center gap-3 py-1.5">
          <span className={`grid h-7 w-7 shrink-0 place-items-center rounded-full border-2 ${s.state === "done" ? "border-teal bg-teal text-white" : s.state === "running" ? "border-ink" : "border-ink-200"}`}>
            {s.state === "done" ? <Icon name="check" className="h-4 w-4" strokeWidth={3} />
              : s.state === "running" ? <span className="spin h-3.5 w-3.5 rounded-full border-2 border-ink-200 border-t-ink" />
              : s.state === "skipped" ? <span className="h-0.5 w-3 bg-ink-200" /> : null}
          </span>
          <span className={s.state === "running" ? "font-semibold text-ink" : s.state === "done" ? "text-slate-800" : "text-slate-400"}>
            {s.label}{s.state === "skipped" ? " (not needed)" : ""}
          </span>
        </li>
      ))}
    </ol>
  );
}
