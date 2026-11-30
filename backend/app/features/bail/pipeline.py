"""The bail assistant as a LangGraph state machine.

START -> (ocr) -> law_router -> rag -> calculator -> draft_{479|bailable|standard}
      -> guard -> translator -> pdf -> END        (any failure goes to `failed`)

If the user already reviewed the FIR fields, the OCR node is skipped.
"""
import logging
from typing import Callable, TypedDict

from langgraph.graph import END, START, StateGraph

from app.core.legal.citations import unsupported_citations
from app.core.legal.law_router import detect_applicable_law
from app.core.legal.sections import parse_sections
from app.core.llm import client as llm
from app.core.ocr.fir_vision import check_confidence, extract_fir_data
from app.core.pdf.generator import generate_bail_pdf
from app.core.rag import retriever
from app.core.translation.translator import safe_translate
from app.core.utils.files import new_output_path
from app.features.bail import prompts
from app.features.bail.calculator import compute_eligibility

log = logging.getLogger(__name__)

# What the UI shows. Several graph nodes can map to one visible step.
STEPS = [("ocr", "Reading the FIR"), ("law", "Choosing IPC or BNS"), ("rag", "Finding the law and precedents"),
         ("calc", "Checking bail eligibility"), ("draft", "Drafting the application"),
         ("guard", "Checking every citation"), ("translate", "Translating"), ("pdf", "Building the PDF")]
NODE_TO_STEP = {"ocr": "ocr", "law_router": "law", "rag": "rag", "calculator": "calc", "draft_479": "draft",
                "draft_bailable": "draft", "draft_standard": "draft", "guard": "guard",
                "translator": "translate", "pdf": "pdf"}


class BailState(TypedDict, total=False):
    image_path: str
    fir_data: dict
    user_reviewed: bool
    months_in_custody: float
    is_first_offender: bool
    other_pending_cases: bool
    language: str
    law_override: str
    ocr_confidence: float
    law_info: dict
    sections: list
    ancillary: list
    docs: list
    bail_eligibility: dict
    bail_type: str
    court_name: str
    draft: str
    flagged: list
    confidence: float
    translated: str
    translated_ok: bool
    pdf_id: str
    warnings: list
    error: str


def safe(fn: Callable) -> Callable:
    def wrapper(state: BailState) -> dict:
        try:
            return fn(state)
        except llm.LLMError as e:
            return {"error": str(e)}
        except Exception as e:  # keep the pipeline from crashing the server
            log.exception("Bail pipeline node %s failed", fn.__name__)
            return {"error": f"Something went wrong while processing ({fn.__name__}): {e}"}
    wrapper.__name__ = fn.__name__
    return wrapper


@safe
def ocr(state):
    fir = extract_fir_data(state["image_path"])
    return {"fir_data": fir, "ocr_confidence": check_confidence(fir)}


def low_confidence(state):
    return {"error": "The FIR photo is not clear enough. Please upload a sharper photo, or type the details "
                     "yourself. Make sure the FIR number, police station, accused name, date and sections are visible."}


@safe
def law_router(state):
    fir = state["fir_data"]
    info = detect_applicable_law(fir.get("date_of_offence"), fir.get("date_of_fir"), state.get("law_override"))
    sections, anc = parse_sections(fir.get("sections_charged") or [], info["law"])
    out = {"law_info": info, "sections": sections, "ancillary": anc, "warnings": list(state.get("warnings", []))}
    if info["assumed"]:
        out["warnings"].append("No FIR or offence date was found, so the new law (BNS/BNSS) was assumed. Please confirm.")
    if not sections:
        out["error"] = "No charged sections were found. Please add the sections (for example BNS 303(2)) and try again."
    return out


@safe
def rag(state):
    docs = retriever.bail_context(state["sections"], state["law_info"]["law"], (state["fir_data"].get("brief_facts") or "")[:200])
    return {"docs": docs}


@safe
def calculator(state):
    law = state["law_info"]["law"]
    el = compute_eligibility(state["sections"], law, float(state["months_in_custody"]),
                             bool(state["is_first_offender"]), bool(state.get("other_pending_cases")))
    from app.core.rag.knowledge import get_kb
    serious = any(e and (e["life"] or e["death"]) for e in (get_kb().find_offence(law, s)[0] for s in state["sections"]))
    court = "Court of Sessions" if serious else "Court of the Judicial Magistrate First Class"
    warn = list(state.get("warnings", []))
    if el["unresolved"]:
        warn.append("Some sections are not in our legal data: " + ", ".join(el["unresolved"]))
    return {"bail_eligibility": el, "bail_type": el["bail_type"], "court_name": court, "warnings": warn}


def _draft(state, kind: str) -> dict:
    fir, el, info = state["fir_data"], state["bail_eligibility"], state["law_info"]
    ctx = "\n".join(f"- {d.text}" for d in state["docs"])
    user = prompts.COMMON.format(
        court_name=state["court_name"], fir_number=fir.get("fir_number") or "[FIR number]",
        police_station=fir.get("police_station") or "[police station]", district=fir.get("district") or "[district]",
        state=fir.get("state") or "[state]", date_of_fir=fir.get("date_of_fir") or "[date]", law=info["law"],
        law_basis="assumed" if info["assumed"] else "from " + info["basis"].replace("_", " "),
        accused_name=fir.get("accused_name") or "the Applicant", sections=", ".join(fir.get("sections_charged") or []),
        months=f"{state['months_in_custody']:g}", first="Yes" if state["is_first_offender"] else "No",
        facts=fir.get("brief_facts") or "[not available]", reason=el["reason"], section=el["section"],
        strategy=prompts.STRATEGY[kind], context=ctx)
    return {"draft": llm.call_llm(prompts.SYSTEM, user, temperature=0.2, max_tokens=2500)}


@safe
def draft_479(state): return _draft(state, "section_479")
@safe
def draft_bailable(state): return _draft(state, "bailable_right")
@safe
def draft_standard(state): return _draft(state, "standard")


@safe
def guard(state):
    """Flag any citation that is not in the retrieved context, and any [VERIFY] markers."""
    allowed = {c for d in state["docs"] for c in d.cites}
    allowed |= {f"{s.law or state['law_info']['law']} {s.number}" for s in state["sections"]}
    bad = unsupported_citations(state["draft"], allowed)
    flagged = [ln.strip() for ln in state["draft"].split("\n") if "[VERIFY" in ln]
    flagged += [f"Citation not found in our legal data: {c}" for c in bad]
    conf = 1.0 - 0.1 * len(flagged)
    if state["law_info"]["assumed"]:
        conf -= 0.1
    if not state.get("user_reviewed") and state.get("ocr_confidence", 1) < 1:
        conf -= 0.1
    return {"flagged": flagged, "confidence": max(0.3, round(conf, 2))}


@safe
def translator(state):
    lang = state["language"]
    if lang == "English":
        return {"translated": state["draft"], "translated_ok": True}
    text, ok = safe_translate(state["draft"], lang)
    warn = list(state.get("warnings", []))
    if not ok:
        warn.append(f"Translation to {lang} failed, so the PDF is in English.")
    return {"translated": text, "translated_ok": ok, "warnings": warn}


@safe
def pdf(state):
    fid, path = new_output_path()
    lang = state["language"] if state.get("translated_ok") else "English"
    generate_bail_pdf(
        application_text=state["translated"], english_text=state["draft"] if lang != "English" else None,
        fir_data=state["fir_data"], eligibility=state["bail_eligibility"], law_info=state["law_info"],
        court_name=state["court_name"], confidence=state["confidence"], flagged=state["flagged"],
        language=lang, output_path=path)
    return {"pdf_id": fid}


def failed(state): return {}


def _route_start(s): return "law_router" if s.get("fir_data") else "ocr"
def _route_ocr(s): return "failed" if s.get("error") else ("low_confidence" if s.get("ocr_confidence", 0) < 0.5 else "law_router")
def _route_calc(s):
    if s.get("error"):
        return "failed"
    return {"section_479": "draft_479", "bailable_right": "draft_bailable"}.get(s["bail_type"], "draft_standard")
def _ok(nxt): return lambda s: "failed" if s.get("error") else nxt


def build_graph():
    g = StateGraph(BailState)
    for name, fn in [("ocr", ocr), ("low_confidence", low_confidence), ("law_router", law_router), ("rag", rag),
                     ("calculator", calculator), ("draft_479", draft_479), ("draft_bailable", draft_bailable),
                     ("draft_standard", draft_standard), ("guard", guard), ("translator", translator),
                     ("pdf", pdf), ("failed", failed)]:
        g.add_node(name, fn)
    g.add_conditional_edges(START, _route_start, {"ocr": "ocr", "law_router": "law_router"})
    g.add_conditional_edges("ocr", _route_ocr, {"failed": "failed", "low_confidence": "low_confidence", "law_router": "law_router"})
    g.add_edge("low_confidence", "failed")
    for a, b in [("law_router", "rag"), ("rag", "calculator"), ("draft_479", "guard"), ("draft_bailable", "guard"),
                 ("draft_standard", "guard"), ("guard", "translator"), ("translator", "pdf")]:
        g.add_conditional_edges(a, _ok(b), {"failed": "failed", b: b})
    g.add_conditional_edges("calculator", _route_calc, {"failed": "failed", "draft_479": "draft_479",
                                                       "draft_bailable": "draft_bailable", "draft_standard": "draft_standard"})
    g.add_edge("pdf", END)
    g.add_edge("failed", END)
    return g.compile()


_graph = None


def get_graph():
    global _graph
    if _graph is None:
        _graph = build_graph()
    return _graph


def run_bail_pipeline(params: dict, on_step: Callable[[str], None] | None = None) -> dict:
    """Blocking run. `on_step(step_id)` is called whenever a visible step finishes."""
    state: dict = dict(params)
    state.setdefault("warnings", [])
    for update in get_graph().stream(state, stream_mode="updates"):
        for node, delta in update.items():
            if delta:
                state.update(delta)
            if on_step and node in NODE_TO_STEP:
                on_step(NODE_TO_STEP[node])
    if state.get("error") or not state.get("pdf_id"):
        return {"status": "error", "message": state.get("error", "The application could not be created.")}
    fir = state["fir_data"]
    return {
        "status": "success", "pdf_url": f"/api/download/{state['pdf_id']}", "bail_type": state["bail_type"],
        "bail_eligibility": state["bail_eligibility"], "confidence_score": state["confidence"],
        "flagged_sections": state["flagged"], "fir_data": fir, "applicable_law": state["law_info"],
        "court_name": state["court_name"], "warnings": state["warnings"], "language": state["language"],
        "draft_text": state["translated"], "draft_english": state["draft"],
    }
