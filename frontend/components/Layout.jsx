import Head from "next/head";
import Link from "next/link";
import { TOOLS } from "../lib/constants";

export default function Layout({ title, intro, children, wide }) {
  return (
    <>
      <Head>
        <title>{title ? `${title} | Nyaya Saathi` : "Nyaya Saathi: free legal help"}</title>
        <meta name="description" content="Free legal help in your language for Indian citizens." />
      </Head>
      <header className="border-b border-slate-300 bg-white">
        <div className="mx-auto flex max-w-3xl items-center justify-between px-4 py-3">
          <Link href="/" className="font-head text-xl font-bold text-ink">Nyaya Saathi</Link>
          <details className="relative">
            <summary className="btn-alt cursor-pointer list-none !py-1.5 text-sm">Menu</summary>
            <nav className="absolute right-0 z-20 mt-2 w-64 rounded-md border border-slate-300 bg-white py-1 shadow-lg">
              {TOOLS.map((t) => (
                <Link key={t.href} href={t.href} className="block px-4 py-2 hover:bg-chalk">{t.name}</Link>
              ))}
            </nav>
          </details>
        </div>
      </header>
      <main className={`mx-auto px-4 py-6 ${wide ? "max-w-4xl" : "max-w-3xl"}`}>
        {title && (
          <div className="mb-6">
            <h1 className="text-3xl font-bold">{title}</h1>
            {intro && <p className="mt-2 text-muted">{intro}</p>}
          </div>
        )}
        {children}
        <p className="rule mt-10 pt-4 text-sm text-muted">
          Nyaya Saathi gives legal information, not legal advice. AI can make mistakes, so have a lawyer check
          anything you file. Free legal aid: call 15100.
        </p>
      </main>
      <div className="fixed inset-x-0 bottom-0 z-30 border-t-2 border-marigold bg-ink text-white">
        <div className="mx-auto flex max-w-3xl items-center justify-between gap-2 px-4 py-2 text-sm">
          <span className="hidden sm:inline text-white/80">In trouble now?</span>
          <a className="font-semibold underline-offset-2 hover:underline" href="tel:112">Police 112</a>
          <a className="font-semibold underline-offset-2 hover:underline" href="tel:15100">Free lawyer 15100</a>
          <a className="font-semibold underline-offset-2 hover:underline" href="tel:181">Women 181</a>
          <a className="font-semibold underline-offset-2 hover:underline" href="tel:1098">Child 1098</a>
        </div>
      </div>
    </>
  );
}
