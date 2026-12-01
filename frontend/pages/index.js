import Link from "next/link";
import Layout from "../components/Layout";
import { Icon } from "../components/icons";
import { SCRIPT_NAMES, SOS, TOOLS } from "../lib/constants";

const TRIAGE = [
  { href: "/my-rights", icon: "shield", t: "Someone was arrested", s: "Their rights and what to do in the first hours" },
  { href: "/fir-explainer", icon: "file", t: "I received an FIR", s: "Upload it and understand every charge" },
  { href: "/documents", icon: "pen", t: "I need a document", s: "Complaint, RTI, notice, affidavit" },
];

const HOW = [
  { t: "Tell us what happened", s: "Type, speak or upload a photo of your FIR. Use any of 11 languages." },
  { t: "We check the law", s: "Every section is looked up in a legal database. Nothing is guessed." },
  { t: "You get a clear answer", s: "Plain words, next steps, and a PDF you can take to court or a legal aid office." },
];

const PROMISES = [
  { icon: "lock", t: "Your photo is deleted", s: "FIR photos are removed right after they are read. PDFs expire in 30 minutes." },
  { icon: "check", t: "We never guess a section", s: "If a section is not in our data, we say so instead of inventing an answer." },
  { icon: "shield", t: "AI is double-checked", s: "Every law cited in a draft is checked against our database and flagged if it is missing." },
  { icon: "scale", t: "Free, always", s: "No sign-up and no payment. We point you to free legal aid." },
];

export default function Home() {
  return (
    <Layout bare>
      <section className="relative overflow-hidden bg-ink-900 text-white">
        <span aria-hidden="true" className="pointer-events-none absolute -bottom-16 -right-6 select-none font-head text-[17rem] font-bold leading-none text-white/[0.05] sm:text-[24rem]">न्याय</span>
        <div className="relative mx-auto grid max-w-6xl gap-10 px-4 py-10 sm:px-6 lg:grid-cols-[1.15fr_1fr] lg:items-center lg:gap-14 lg:px-10 lg:py-20">
          <div className="rise">
            <h1 className="font-head text-[2.5rem] font-bold leading-[1.1] text-white sm:text-6xl">The law, explained in your own language.</h1>
            <p className="mt-5 max-w-xl text-lg text-white/80 sm:text-xl">Free help for people who cannot afford a lawyer. Check bail, understand an FIR, know your rights, and get ready-to-use documents.</p>
            <div className="mt-7 flex flex-wrap gap-3">
              <Link href="/bail-help" className="btn-gold">Check bail eligibility</Link>
              <Link href="/legal-help" className="btn-ghost-light"><Icon name="chat" />Ask a question</Link>
            </div>
            <ul className="mt-8 flex flex-wrap gap-2" aria-label="Available languages">
              {SCRIPT_NAMES.map((l) => <li key={l} className="rounded-full border border-white/25 px-3 py-1 text-[15px] text-white/90">{l}</li>)}
            </ul>
          </div>

          <div className="rise rounded-lg bg-white p-5 text-slate-900 shadow-xl sm:p-6" style={{ animationDelay: "0.12s" }}>
            <h2 className="font-head text-2xl font-bold">What happened?</h2>
            <p className="mt-1 text-muted">Pick the closest one. We will guide you.</p>
            <ul className="divide-rows mt-3">
              {TRIAGE.map((x) => (
                <li key={x.href}>
                  <Link href={x.href} className="group flex items-center gap-4 py-3.5 no-underline">
                    <span className="grid h-12 w-12 shrink-0 place-items-center rounded-md bg-ink text-marigold"><Icon name={x.icon} className="h-6 w-6" /></span>
                    <span className="min-w-0 flex-1"><span className="block font-head text-lg font-bold text-ink">{x.t}</span><span className="block text-[15px] text-muted">{x.s}</span></span>
                    <Icon name="arrow" className="h-5 w-5 shrink-0 text-ink transition-transform group-hover:translate-x-1" />
                  </Link>
                </li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      <div className="mx-auto max-w-6xl space-y-16 px-4 py-12 sm:px-6 lg:space-y-20 lg:px-10 lg:py-16">
        <section aria-labelledby="tools">
          <h2 id="tools" className="text-3xl font-bold">Everything you can do here</h2>
          <ul className="mt-6 grid gap-x-10 md:grid-cols-2">
            {TOOLS.map((t) => (
              <li key={t.href} className="border-t border-ink-100">
                <Link href={t.href} className="group flex items-start gap-4 py-5 no-underline">
                  <span className="grid h-11 w-11 shrink-0 place-items-center rounded-md bg-ink-50 text-ink transition-colors group-hover:bg-ink group-hover:text-marigold"><Icon name={t.icon} className="h-5 w-5" /></span>
                  <span><span className="block font-head text-xl font-bold text-ink group-hover:underline">{t.name}</span><span className="mt-0.5 block text-muted">{t.text}</span></span>
                </Link>
              </li>
            ))}
          </ul>
        </section>

        <section aria-labelledby="how">
          <h2 id="how" className="text-3xl font-bold">How it works</h2>
          <ol className="mt-6 grid gap-6 md:grid-cols-3">
            {HOW.map((h, i) => (
              <li key={h.t} className="relative border-l-4 border-marigold pl-5">
                <span className="font-head text-4xl font-bold text-ink-200">{i + 1}</span>
                <h3 className="mt-1 text-xl font-bold">{h.t}</h3>
                <p className="mt-1 text-muted">{h.s}</p>
              </li>
            ))}
          </ol>
        </section>

        <section aria-labelledby="trust" className="rounded-lg bg-white p-6 sm:p-8">
          <h2 id="trust" className="text-3xl font-bold">Built to be safe</h2>
          <ul className="mt-6 grid gap-6 sm:grid-cols-2">
            {PROMISES.map((p) => (
              <li key={p.t} className="flex gap-4">
                <span className="grid h-10 w-10 shrink-0 place-items-center rounded-full bg-teal-50 text-teal"><Icon name={p.icon} /></span>
                <span><span className="block font-semibold text-ink">{p.t}</span><span className="text-muted">{p.s}</span></span>
              </li>
            ))}
          </ul>
        </section>

        <section aria-labelledby="sos" className="rounded-lg border-l-4 border-brick bg-brick-50 p-6 sm:p-8">
          <h2 id="sos" className="text-3xl font-bold text-brick">If you are in danger, call now</h2>
          <ul className="mt-5 grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
            {SOS.map((s) => (
              <li key={s.n}><a href={`tel:${s.n}`} className="block rounded-md bg-white p-3 no-underline shadow-sm hover:shadow">
                <span className="flex items-center gap-1.5 font-head text-2xl font-bold text-brick"><Icon name="phone" className="h-5 w-5" />{s.n}</span>
                <span className="text-[15px] text-muted">{s.l}</span></a></li>
            ))}
          </ul>
        </section>
      </div>
    </Layout>
  );
}
