import { LANGUAGES } from "../lib/constants";

export function LanguageSelect({ value, onChange, label = "Language" }) {
  return (
    <div>
      <label className="label" htmlFor="lang">{label}</label>
      <select id="lang" className="field" value={value} onChange={(e) => onChange(e.target.value)}>
        {LANGUAGES.map((l) => <option key={l}>{l}</option>)}
      </select>
    </div>
  );
}

export function ErrorBox({ message }) {
  if (!message) return null;
  return <div role="alert" className="note mt-4 border-brick bg-red-50 text-brick">{message}</div>;
}

export function Notice({ tone = "amber", children }) {
  const c = { amber: "border-marigold bg-amber-50 text-amber-900", teal: "border-teal bg-teal-50 text-teal", red: "border-brick bg-red-50 text-brick", ink: "border-ink bg-indigo-50 text-ink" }[tone];
  return <div className={`note ${c}`}>{children}</div>;
}

export function Spinner({ text = "Working..." }) {
  return <p className="mt-4 text-muted" role="status" aria-live="polite">{text}</p>;
}

export function FilePick({ file, onFile, label = "Upload a photo or PDF", hint }) {
  return (
    <div>
      <label className="label" htmlFor="file">{label}</label>
      <input id="file" type="file" accept="image/*,application/pdf" capture={undefined}
        onChange={(e) => onFile(e.target.files?.[0] || null)}
        className="block w-full rounded-md border-2 border-dashed border-slate-400 bg-white p-4 text-sm file:mr-3 file:rounded file:border-0 file:bg-ink file:px-3 file:py-2 file:text-white" />
      {file && <p className="mt-1 text-sm text-muted">{file.name} ({Math.round(file.size / 1024)} KB)</p>}
      {hint && <p className="mt-1 text-sm text-muted">{hint}</p>}
    </div>
  );
}

export function PdfButton({ url, children = "Download PDF" }) {
  return <a className="btn" href={url} target="_blank" rel="noreferrer">{children}</a>;
}

export const copy = (text) => navigator.clipboard?.writeText(text);
