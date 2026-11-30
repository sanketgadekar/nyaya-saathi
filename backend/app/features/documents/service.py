import re

from app.core.llm import client as llm
from app.core.pdf.generator import generate_document_pdf
from app.core.rag import retriever
from app.core.translation.translator import safe_translate
from app.core.utils.files import new_output_path
from app.features.documents.types import DOC_TYPES, LAW_NAMES


def detect_document_type(situation: str) -> tuple[str, bool]:
    """Returns (type, confident). Keyword scoring; longer phrases weigh more."""
    s = situation.lower()
    scores = {k: sum(len(w.split()) for w in v["keywords"] if w in s) for k, v in DOC_TYPES.items()}
    best = max(scores, key=scores.get)
    return (best, True) if scores[best] > 0 else ("legal_notice", False)


def draft_document(situation: str, doc_type: str = "auto", language: str = "English", details: dict | None = None) -> dict:
    details = {k: v for k, v in (details or {}).items() if v not in (None, "")}
    auto, confident = False, True
    if doc_type == "auto" or doc_type not in DOC_TYPES:
        doc_type, confident = detect_document_type(situation)
        auto = True
    cfg = DOC_TYPES[doc_type]
    missing = [f for f in cfg["fields"] if f not in details]
    docs = retriever.search(f"{cfg['name']} {situation}", None, 4)
    ctx = "\n".join(f"- {d.text}" for d in docs)
    name = details.get("name", "[Applicant name]")
    system = f"""You are a senior Indian legal drafter. Draft a {cfg['name']}.
{LAW_NAMES}
STRUCTURE (headings on their own line, capital letters): TO / SUBJECT / MOST RESPECTFULLY SHOWETH /
FACTS (numbered) / GROUNDS (numbered) / PRAYER / VERIFICATION / PLACE AND DATE / SIGNATURE.
Addressee: {cfg['to']}. Specific guidance: {cfg['hint']}
RULES: use only the section names above or in CONTEXT; use only the facts given; write [____ detail name] for every
missing detail (never invent names, dates, amounts or numbers); formal polite language; never admit guilt;
plain text only, no markdown."""
    user = (f"Applicant: {name}\nAddress: {details.get('address', '[address]')}\nPhone: {details.get('phone', '[phone]')}\n"
            f"District/State: {details.get('district', '[district]')}, {details.get('state', '[state]')}\n"
            f"Other details: { {k: v for k, v in details.items() if k not in ('name', 'address', 'phone', 'district', 'state')} }\n"
            f"Details still missing: {', '.join(missing) or 'none'}\n\nSituation in the user's words:\n{situation}\n\nCONTEXT:\n{ctx}")
    draft = llm.call_llm(system, user, temperature=0.15, max_tokens=2500)
    text, ok = safe_translate(draft, language)
    placeholders = sorted(set(re.findall(r"\[[^\]\n]{2,60}\]", draft)))
    flagged = [p for p in placeholders if "VERIFY" in p.upper()]
    fid, path = new_output_path()
    generate_document_pdf(title=cfg["name"], text=text, language=language if ok else "English", output_path=path,
                          notes=[p.strip("[]") for p in placeholders][:12])
    return dict(status="success", document_type=doc_type, document_name=cfg["name"], auto_detected=auto,
                detection_confident=confident, draft=text, draft_english=draft if language != "English" else None,
                placeholders=placeholders, missing_details=missing, flagged=flagged,
                confidence=round(max(0.6, 1 - 0.05 * len(placeholders) - 0.1 * len(flagged)), 2),
                language=language if ok else "English", translation_ok=ok, pdf_url=f"/api/download/{fid}")
