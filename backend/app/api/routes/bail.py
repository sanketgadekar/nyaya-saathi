import json
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile

from app import schemas
from app.core.legal.law_router import detect_applicable_law
from app.core.legal.sections import parse_sections
from app.core.ocr.fir_vision import check_confidence, empty_fir, extract_fir_data
from app.core.rag.knowledge import get_kb
from app.core.utils.files import save_upload
from app.deps import rate_limit
from app.features.bail import jobs
from app.features.bail.calculator import compute_eligibility
from app.features.bail.pipeline import run_bail_pipeline

router = APIRouter(prefix="/bail", dependencies=[Depends(rate_limit)])


def _preview_sections(fir: dict, law_override=None) -> dict:
    info = detect_applicable_law(fir.get("date_of_offence"), fir.get("date_of_fir"), law_override)
    secs, anc = parse_sections(fir.get("sections_charged") or [], info["law"])
    kb = get_kb()
    out = []
    for s in secs:
        e, note = kb.find_offence(info["law"], s)
        out.append({"label": s.label(info["law"]), "found": bool(e), "title": e["title"] if e else None, "note": note})
    return {"law": info, "sections": out, "ancillary": anc}


@router.post("/extract")
def extract(file: UploadFile = File(...)):
    """Step 1: read the FIR so the user can correct mistakes before anything is drafted."""
    path = save_upload(file)
    try:
        fir = extract_fir_data(str(path))
    finally:
        Path(path).unlink(missing_ok=True)
    return {"status": "success", "fir_data": fir, "confidence": check_confidence(fir), **_preview_sections(fir)}


@router.post("/preview")
def preview(fir_data: dict):
    return {"status": "success", **_preview_sections({**empty_fir(), **fir_data})}


@router.post("/eligibility")
def eligibility(req: schemas.EligibilityRequest):
    """Quick check with no photo: just type the sections."""
    info = detect_applicable_law(req.date_of_offence, req.date_of_fir, req.law_override)
    secs, anc = parse_sections(req.sections, info["law"])
    if not secs:
        raise HTTPException(422, "Could not read any section number. Example: BNS 303(2) or IPC 420.")
    res = compute_eligibility(secs, info["law"], req.months_in_custody, req.is_first_offender, req.other_pending_cases)
    return {"status": "success", "law": info, "eligibility": res, "ancillary": anc}


def _params(file, fir_data, months, first, pending, language, law_override) -> dict:
    p = dict(months_in_custody=months, is_first_offender=first, other_pending_cases=pending, language=language,
             law_override=law_override or None, user_reviewed=False)
    if fir_data:
        try:
            p["fir_data"] = {**empty_fir(), **json.loads(fir_data)}
            p["user_reviewed"] = True
        except json.JSONDecodeError:
            raise HTTPException(422, "fir_data must be valid JSON.")
    elif file is not None:
        p["image_path"] = str(save_upload(file))
    else:
        raise HTTPException(422, "Upload an FIR photo or send the reviewed FIR details.")
    return p


@router.post("/jobs")
def create_job(file: UploadFile | None = File(None), fir_data: str | None = Form(None),
               months_in_custody: float = Form(..., ge=0, le=600), is_first_offender: bool = Form(True),
               other_pending_cases: bool = Form(False), language: str = Form("English"),
               law_override: str | None = Form(None)):
    """Start drafting in the background; poll GET /bail/jobs/{id} for live progress."""
    p = _params(file, fir_data, months_in_custody, is_first_offender, other_pending_cases, language, law_override)
    return {"status": "queued", "job_id": jobs.submit(p)}


@router.get("/jobs/{job_id}")
def job_status(job_id: str):
    j = jobs.get(job_id)
    if not j:
        raise HTTPException(404, "Job not found or expired.")
    return j


@router.post("/application")
def application_sync(file: UploadFile | None = File(None), fir_data: str | None = Form(None),
                     months_in_custody: float = Form(..., ge=0, le=600), is_first_offender: bool = Form(True),
                     other_pending_cases: bool = Form(False), language: str = Form("English"),
                     law_override: str | None = Form(None)):
    """Simple blocking version of /jobs (handy for scripts and testing)."""
    p = _params(file, fir_data, months_in_custody, is_first_offender, other_pending_cases, language, law_override)
    try:
        return run_bail_pipeline(p)
    finally:
        if p.get("image_path"):
            Path(p["image_path"]).unlink(missing_ok=True)
