import Link from "next/link";
import Layout from "../components/Layout";
import { TOOLS } from "../lib/constants";

const TRIAGE = [
  { href: "/my-rights", t: "Someone was arrested", s: "See their rights and what to do in the first hours" },
  { href: "/fir-explainer", t: "I received an FIR", s: "Upload it and understand every charge" },
  { href: "/documents", t: "I need a document", s: "Complaint, RTI, notice, affidavit" },
];

export default function Home() {
  return (
    <Layout>
      <section className="pt-2">
        <h1 className="max-w-xl text-4xl font-bold leading-tight sm:text-5xl">The law, explained in your own language.</h1>
        <p className="mt-4 max-w-xl text-lg text-muted">Free help for people who cannot afford a lawyer. Works in 11 Indian languages, on any phone.</p>
      </section>

      <section className="mt-8" aria-label="Start here">
        <h2 className="mb-3 text-xl font-semibold">What happened?</h2>
        <div className="grid gap-3 sm:grid-cols-3">
          {TRIAGE.map((x) => (
            <Link key={x.href} href={x.href} className="rounded-md border-2 border-ink bg-white p-4 hover:bg-indigo-50">
              <span className="block font-head text-lg font-bold text-ink">{x.t}</span>
              <span className="mt-1 block text-[15px] text-muted">{x.s}</span>
            </Link>
          ))}
        </div>
      </section>

      <section className="mt-10" aria-label="All tools">
        <h2 className="mb-2 text-xl font-semibold">All tools</h2>
        <ul className="rule">
          {TOOLS.map((t) => (
            <li key={t.href} className="rule">
              <Link href={t.href} className="flex items-baseline justify-between gap-4 py-3 hover:bg-white">
                <span className="font-head text-lg font-bold text-ink">{t.name}</span>
                <span className="max-w-[60%] text-right text-[15px] text-muted">{t.text}</span>
              </Link>
            </li>
          ))}
        </ul>
      </section>
    </Layout>
  );
}
