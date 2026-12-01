import Head from "next/head";
import Link from "next/link";
import { useRouter } from "next/router";
import { useEffect, useState } from "react";
import { SOS, TOOLS } from "../lib/constants";
import { Icon } from "./icons";

function Logo() {
  return (
    <Link href="/" className="flex items-center gap-3 text-white no-underline">
      <span className="grid h-10 w-10 place-items-center rounded-md bg-marigold text-ink-900"><Icon name="scale" className="h-6 w-6" strokeWidth={2} /></span>
      <span className="font-head text-xl font-bold leading-none">Nyaya Saathi
        <span className="mt-1 block font-body text-[13px] font-normal text-white/70">Free legal help</span>
      </span>
    </Link>
  );
}

function NavList({ path, onNavigate }) {
  return (
    <nav aria-label="Tools" className="space-y-0.5">
      {TOOLS.map((t) => {
        const on = path === t.href;
        return (
          <Link key={t.href} href={t.href} onClick={onNavigate} aria-current={on ? "page" : undefined}
            className={`flex items-center gap-3 rounded-md px-3 py-2.5 text-[16px] no-underline transition-colors ${on ? "bg-white/15 font-semibold text-white" : "text-white/80 hover:bg-white/10 hover:text-white"}`}>
            <Icon name={t.icon} className={`h-5 w-5 ${on ? "text-marigold" : "text-white/60"}`} />{t.name}
          </Link>
        );
      })}
    </nav>
  );
}

function SosList({ dark, compact }) {
  if (compact) {
    return (
      <ul className="grid grid-cols-2 gap-1.5">
        {SOS.map((s) => (
          <li key={s.n}>
            <a href={`tel:${s.n}`} className="block rounded-md bg-white/10 px-2.5 py-1.5 no-underline hover:bg-white/15">
              <span className="block font-head text-lg font-bold leading-tight text-marigold">{s.n}</span>
              <span className="block truncate text-[13px] leading-tight text-white/80">{s.l.replace(" (NALSA)", "").replace(" emergency", "").replace(" helpline", "")}</span>
            </a>
          </li>
        ))}
      </ul>
    );
  }
  return (
    <ul className="space-y-2">
      {SOS.map((s) => (
        <li key={s.n}>
          <a href={`tel:${s.n}`} className={`flex items-center justify-between rounded-md px-3 py-2.5 no-underline ${dark ? "bg-white/10 text-white hover:bg-white/15" : "border border-ink-100 bg-white text-ink hover:bg-ink-50"}`}>
            <span className="text-[15px]">{s.l}</span>
            <span className={`flex items-center gap-1.5 font-head text-lg font-bold ${dark ? "text-marigold" : "text-brick"}`}><Icon name="phone" className="h-4 w-4" />{s.n}</span>
          </a>
        </li>
      ))}
    </ul>
  );
}

export default function Layout({ title, intro, icon, children, aside, bare, wide }) {
  const { pathname, asPath } = useRouter();
  const [drawer, setDrawer] = useState(false);
  const [sos, setSos] = useState(false);
  useEffect(() => { setDrawer(false); setSos(false); }, [asPath]);
  useEffect(() => {
    document.body.style.overflow = drawer || sos ? "hidden" : "";
    return () => { document.body.style.overflow = ""; };
  }, [drawer, sos]);
  const tab = (href, label, ic) => (
    <Link href={href} aria-current={pathname === href ? "page" : undefined}
      className={`flex flex-col items-center gap-0.5 py-2 text-[12.5px] no-underline ${pathname === href ? "font-semibold text-marigold" : "text-white/75"}`}>
      <Icon name={ic} className="h-6 w-6" />{label}
    </Link>
  );

  return (
    <>
      <Head>
        <title>{title ? `${title} | Nyaya Saathi` : "Nyaya Saathi: free legal help in your language"}</title>
        <meta name="description" content="Free legal help in 11 Indian languages: bail eligibility, FIR explainer, your rights, documents and free legal aid." />
        <meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover" />
      </Head>

      {/* Laptop: fixed sidebar */}
      <aside className="fixed inset-y-0 left-0 z-30 hidden w-72 flex-col bg-ink-900 px-4 py-6 lg:flex">
        <div className="px-2"><Logo /></div>
        <div className="mt-6 flex-1 overflow-y-auto"><NavList path={pathname} /></div>
        <div className="mt-3 rounded-lg border border-marigold/40 p-2.5">
          <p className="mb-2 flex items-center gap-2 font-head text-base font-bold text-marigold"><Icon name="phone" className="h-4 w-4" />In trouble right now?</p>
          <SosList dark compact />
        </div>
      </aside>

      {/* Phone: top bar */}
      <header className="sticky top-0 z-30 flex items-center justify-between bg-ink-900 px-4 py-2.5 lg:hidden">
        <Logo />
        <button onClick={() => setSos(true)} className="flex min-h-[44px] items-center gap-1.5 rounded-md bg-brick px-3.5 font-semibold text-white">
          <Icon name="phone" className="h-4 w-4" />Emergency
        </button>
      </header>

      <div className="lg:pl-72">
        {bare ? <div className="pb-24 lg:pb-0">{children}</div> : (
          <main className={`mx-auto px-4 pb-28 pt-6 sm:px-6 lg:px-10 lg:pb-14 lg:pt-10 ${wide ? "max-w-6xl" : "max-w-5xl"}`}>
            {title && (
              <header className="mb-6 flex items-start gap-4 lg:mb-8">
                {icon && <span className="hidden h-12 w-12 shrink-0 place-items-center rounded-md bg-ink text-marigold sm:grid"><Icon name={icon} className="h-6 w-6" /></span>}
                <div>
                  <h1 className="text-[1.9rem] font-bold sm:text-4xl">{title}</h1>
                  {intro && <p className="mt-2 max-w-2xl text-lg text-muted">{intro}</p>}
                </div>
              </header>
            )}
            <div className={aside ? "grid items-start gap-8 lg:grid-cols-[minmax(0,1fr)_310px]" : ""}>
              <div className="sheet min-w-0">{children}</div>
              {aside && <aside className="space-y-4 lg:sticky lg:top-8">{aside}</aside>}
            </div>
          </main>
        )}
        <footer className="mx-auto max-w-5xl px-4 pb-28 text-sm text-muted sm:px-6 lg:px-10 lg:pb-10">
          <p className="border-t border-ink-100 pt-4">
            Nyaya Saathi gives legal information, not legal advice. AI can make mistakes, so have a lawyer check anything you file. Free legal aid: call <a className="font-semibold text-ink" href="tel:15100">15100</a>.
          </p>
        </footer>
      </div>

      {/* Phone: bottom tabs */}
      <nav aria-label="Main" className="pb-safe fixed inset-x-0 bottom-0 z-30 border-t-2 border-marigold bg-ink-900 lg:hidden">
        <div className="mx-auto grid max-w-lg grid-cols-5">
          {tab("/", "Home", "home")}{tab("/bail-help", "Bail", "scale")}{tab("/my-rights", "Rights", "shield")}{tab("/legal-help", "Ask", "chat")}
          <button onClick={() => setDrawer(true)} className="flex flex-col items-center gap-0.5 py-2 text-[12.5px] text-white/75"><Icon name="dots" className="h-6 w-6" />More</button>
        </div>
      </nav>

      {drawer && (
        <div className="fixed inset-0 z-50 lg:hidden" role="dialog" aria-modal="true" aria-label="All tools">
          <div className="absolute inset-0 bg-black/50" onClick={() => setDrawer(false)} />
          <div className="absolute inset-y-0 left-0 w-80 max-w-[85%] overflow-y-auto bg-ink-900 p-4">
            <div className="mb-6 flex items-center justify-between"><Logo />
              <button onClick={() => setDrawer(false)} aria-label="Close menu" className="grid h-10 w-10 place-items-center rounded-md text-white hover:bg-white/10"><Icon name="x" /></button></div>
            <NavList path={pathname} onNavigate={() => setDrawer(false)} />
          </div>
        </div>
      )}
      {sos && (
        <div className="fixed inset-0 z-50 lg:hidden" role="dialog" aria-modal="true" aria-label="Emergency numbers">
          <div className="absolute inset-0 bg-black/50" onClick={() => setSos(false)} />
          <div className="pb-safe absolute inset-x-0 bottom-0 rounded-t-xl bg-white p-4">
            <div className="mb-3 flex items-center justify-between">
              <h2 className="font-head text-xl font-bold">Call for help now</h2>
              <button onClick={() => setSos(false)} aria-label="Close" className="grid h-10 w-10 place-items-center rounded-md hover:bg-ink-50"><Icon name="x" /></button>
            </div>
            <SosList />
          </div>
        </div>
      )}
    </>
  );
}
