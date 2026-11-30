"""FIR explainer. Facts (punishment, bailable or not, urgency) come from our legal data.
The AI only writes the plain-language explanation in the user's language."""
import logging

from app.core.legal.law_router import detect_applicable_law
from app.core.legal.sections import parse_sections
from app.core.llm import client as llm
from app.core.ocr.fir_vision import check_confidence, extract_fir_data
from app.core.rag.knowledge import get_kb

log = logging.getLogger(__name__)
_RANK = {"LOW": 0, "MEDIUM": 1, "HIGH": 2}


def charge_facts(sections, law: str) -> list[dict]:
    kb = get_kb()
    out = []
    for s in sections:
        e, note = kb.find_offence(law, s)
        label = s.label(law)
        if not e:
            out.append(dict(label=label, found=False, title=None, punishment=None, bailable=None, cognizable=None,
                            equivalent=None, urgency="MEDIUM", plain=None,
                            note="This section is not in our database. Ask a legal aid lawyer to explain it."))
            continue
        if e["life"] or e["death"] or ((e["max_years"] or 0) >= 7 and not e["bailable"]):
            urgency = "HIGH"
        elif not e["bailable"]:
            urgency = "MEDIUM"
        else:
            urgency = "LOW"
        out.append(dict(label=f"{e['law']} {e['section']}", found=True, title=e["title"], punishment=e["punishment"],
                        bailable=e["bailable"], cognizable=e["cognizable"], equivalent=e["equivalent"],
                        urgency=urgency, plain=e["plain"], note=" ".join(x for x in (note, e.get("note")) if x) or None))
    return out


_BASE_STEPS = [
    "Ask for a free copy of the FIR (BNSS 173(2)).",
    "Call NALSA free legal aid on 15100 or ask the court for a legal aid lawyer.",
    "Do not sign any blank or unread paper.",
    "Keep every paper related to the case in one safe place.",
]


def explain_charges(fir: dict, language: str = "English", law_override: str | None = None) -> dict:
    info = detect_applicable_law(fir.get("date_of_offence"), fir.get("date_of_fir"), law_override)
    sections, ancillary = parse_sections(fir.get("sections_charged") or [], info["law"])
    charges = charge_facts(sections, info["law"])
    urgency = max((c["urgency"] for c in charges), key=_RANK.get, default="MEDIUM")
    summary, steps, ai_ok = None, list(_BASE_STEPS), True
    if charges:
        facts = "\n".join(f"- {c['label']}: {c['title']}; punishment {c['punishment']}; "
                          f"{'bailable' if c['bailable'] else 'non-bailable'}" if c["found"] else f"- {c['label']}: unknown"
                          for c in charges)
        system = (f"You help ordinary Indian citizens understand an FIR. Write in {language}, very simple words, "
                  "short sentences (Class 8 level). Use ONLY the facts provided. Return JSON with keys: "
                  '"summary" (3-4 sentences about what the person is charged with and how serious it is), '
                  '"explanations" (object mapping each charge label to 1-2 sentences), '
                  '"next_steps" (4 short action sentences, include free legal aid 15100).')
        try:
            data = llm.call_llm_json(system, f"Law: {info['law']}\nCharges:\n{facts}\nBrief facts: {fir.get('brief_facts') or 'n/a'}",
                                     temperature=0.3)
            summary = data.get("summary")
            steps = data.get("next_steps") or steps
            for c in charges:
                if data.get("explanations", {}).get(c["label"]):
                    c["plain"] = data["explanations"][c["label"]]
        except llm.LLMError as e:
            ai_ok = False
            log.warning("Explainer fell back to stored text: %s", e)
    return dict(status="success", fir_data=fir, law=info, charges=charges, urgency=urgency, summary=summary,
                next_steps=steps, ancillary=ancillary, language=language, ai_available=ai_ok)


def explain_fir(image_path: str, language: str = "English", law_override: str | None = None) -> dict:
    fir = extract_fir_data(image_path)
    conf = check_confidence(fir)
    if conf < 0.4:
        return dict(status="low_confidence", confidence=conf, fir_data=fir,
                    message="The photo is not clear enough. Upload a sharper photo with all four corners visible.")
    out = explain_charges(fir, language, law_override)
    out["confidence"] = conf
    return out
