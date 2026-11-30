"""FIR explainer, rights, chat, documents, legal aid."""
from pathlib import Path

from fastapi import APIRouter, Depends, File, Form, UploadFile

from app.core.utils.files import save_upload
from app.deps import rate_limit
from app.features.chat.service import chat as run_chat
from app.features.documents.service import draft_document
from app.features.documents.types import DOC_TYPES
from app.features.fir_explainer.service import explain_fir
from app.features.legal_aid.service import find_aid
from app.features.rights.service import get_rights
from app import schemas

router = APIRouter(dependencies=[Depends(rate_limit)])


@router.post("/fir/explain")
def fir_explain(file: UploadFile = File(...), language: str = Form("English"), law_override: str | None = Form(None)):
    path = save_upload(file)
    try:
        return explain_fir(str(path), language, law_override)
    finally:
        Path(path).unlink(missing_ok=True)


@router.post("/rights")
def rights(req: schemas.RightsRequest):
    return get_rights(req.situation, req.language)


@router.post("/chat")
def chat(req: schemas.ChatRequest):
    return run_chat(req.message, [t.model_dump() for t in req.history], req.language)


@router.get("/documents/types")
def document_types():
    return {"types": [{"id": k, "name": v["name"], "fields": v["fields"]} for k, v in DOC_TYPES.items()]}


@router.post("/documents/draft")
def documents(req: schemas.DocumentRequest):
    return draft_document(req.situation, req.document_type, req.language, req.user_details)


@router.post("/legal-aid")
def legal_aid(req: schemas.LegalAidRequest):
    return find_aid(req.situation, req.district, req.state, req.language)
