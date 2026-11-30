import { useState } from "react";
import Layout from "../components/Layout";
import { ErrorBox, LanguageSelect, Notice } from "../components/ui";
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
  return (
    <Layout title="Court date reminders" intro="We send a WhatsApp message 7, 3 and 1 day before your hearing so you never miss it.">
      <form onSubmit={submit} className="space-y-4">
        <div><label className="label" htmlFor="c">CNR number</label>
          <input id="c" required className="field uppercase" maxLength={16} value={f.cnr_number} onChange={set("cnr_number")} placeholder="MHNS010123452024" />
          <p className="mt-1 text-sm text-muted">16 characters printed on your court notice, or find it on ecourts.gov.in.</p></div>
        <div><label className="label" htmlFor="h">Next hearing date</label>
          <input id="h" type="date" required className="field" value={f.next_hearing_date} onChange={set("next_hearing_date")} /></div>
        <div className="grid gap-4 sm:grid-cols-2">
          <div><label className="label" htmlFor="n">Your name</label><input id="n" required className="field" value={f.name} onChange={set("name")} /></div>
          <div><label className="label" htmlFor="p">WhatsApp number</label><input id="p" required inputMode="tel" className="field" value={f.phone} onChange={set("phone")} placeholder="98765 43210" /></div>
        </div>
        <LanguageSelect value={language} onChange={setLanguage} label="Message language" />
        <button className="btn" disabled={busy}>{busy ? "Saving..." : "Set reminders"}</button>
      </form>
      <ErrorBox message={err} />
      {ok && (
        <div className="mt-6 space-y-2">
          <Notice tone="teal">{ok.message}</Notice>
          <p className="text-sm text-muted">Keep this ID if you want to cancel later: <code className="rounded bg-white px-1">{ok.reminder.id}</code></p>
        </div>
      )}
      <details className="mt-10">
        <summary className="cursor-pointer font-semibold text-ink">Cancel a reminder</summary>
        <form onSubmit={doCancel} className="mt-3 space-y-3">
          <input required className="field" placeholder="Reminder ID" value={cancel.id} onChange={(e) => setCancel({ ...cancel, id: e.target.value })} />
          <input required className="field" placeholder="Phone number used" value={cancel.phone} onChange={(e) => setCancel({ ...cancel, phone: e.target.value })} />
          <button className="btn-alt">Cancel reminder</button>
          {cancelMsg && <p className="text-sm">{cancelMsg}</p>}
        </form>
      </details>
    </Layout>
  );
}
