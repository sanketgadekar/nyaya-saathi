import { useState } from "react";
import Layout from "../components/Layout";
import { ErrorBox, Field, LanguageSelect, Notice, Tip } from "../components/ui";
import { api, errorMessage } from "../lib/api";

export default function Reminders() {
  const [f, setF] = useState({ cnr_number: "", phone: "", name: "", next_hearing_date: "" });
  const [language, setLanguage] = useState("English");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [ok, setOk] = useState(null);
  const [cancel, setCancel] = useState({ id: "", phone: "" });
  const [cancelMsg, setCancelMsg] = useState("");
  const set = (k) => (e) => setF({ ...f, [k]: e.target.value });

  async function submit(e) {
    e.preventDefault();
    setBusy(true); setErr(""); setOk(null);
    try { setOk((await api.post("/reminders", { ...f, next_hearing_date: f.next_hearing_date || null, language })).data); }
    catch (x) { setErr(errorMessage(x)); }
    setBusy(false);
  }
  async function doCancel(e) {
    e.preventDefault(); setCancelMsg("");
    try { await api.delete(`/reminders/${cancel.id.trim()}`, { params: { phone: cancel.phone } }); setCancelMsg("Reminder cancelled."); }
    catch (x) { setCancelMsg(errorMessage(x)); }
  }

  const aside = (
    <>
      <Tip title="Where to find your CNR"><p>The CNR is a 16-character code (4 letters then 12 digits) printed on your court notice or order. You can also search for your case on ecourts.gov.in.</p></Tip>
      <Tip title="When we message you" tone="ink"><p>On WhatsApp, 7 days, 3 days and 1 day before the hearing.</p></Tip>
    </>
  );

  return (
    <Layout title="Court date reminders" icon="bell" aside={aside} intro="Never miss a hearing. We send a WhatsApp reminder before each date.">
      <form onSubmit={submit} className="space-y-5">
        <div className="grid gap-4 sm:grid-cols-2">
          <Field label="CNR number" id="c"><input id="c" required className="field uppercase" maxLength={16} value={f.cnr_number} onChange={set("cnr_number")} placeholder="MHNS010123452024" /></Field>
          <Field label="Next hearing date" id="h"><input id="h" type="date" required className="field" value={f.next_hearing_date} onChange={set("next_hearing_date")} /></Field>
          <Field label="Your name" id="n"><input id="n" required className="field" value={f.name} onChange={set("name")} /></Field>
          <Field label="WhatsApp number" id="p"><input id="p" required inputMode="tel" className="field" value={f.phone} onChange={set("phone")} placeholder="98765 43210" /></Field>
        </div>
        <LanguageSelect value={language} onChange={setLanguage} label="Message language" />
        <button className="btn w-full sm:w-auto" disabled={busy}>{busy ? "Saving..." : "Set reminders"}</button>
      </form>
      <ErrorBox message={err} />
      {ok && (
        <div className="mt-6 space-y-2">
          <Notice tone="teal">{ok.message}</Notice>
          <p className="text-sm text-muted">Keep this ID if you want to cancel later: <code className="rounded bg-mist px-1.5 py-0.5">{ok.reminder.id}</code></p>
        </div>
      )}
      <details className="mt-10 border-t border-ink-100 pt-5">
        <summary className="cursor-pointer text-lg font-semibold text-ink">Cancel a reminder</summary>
        <form onSubmit={doCancel} className="mt-4 grid gap-3 sm:grid-cols-2">
          <input required className="field" placeholder="Reminder ID" aria-label="Reminder ID" value={cancel.id} onChange={(e) => setCancel({ ...cancel, id: e.target.value })} />
          <input required className="field" placeholder="Phone number used" aria-label="Phone number used" value={cancel.phone} onChange={(e) => setCancel({ ...cancel, phone: e.target.value })} />
          <div className="sm:col-span-2"><button className="btn-alt">Cancel reminder</button>{cancelMsg && <p className="mt-2 text-sm">{cancelMsg}</p>}</div>
        </form>
      </details>
    </Layout>
  );
}
