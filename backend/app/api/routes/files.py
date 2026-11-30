from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from app.core.utils.files import resolve_output

router = APIRouter()


@router.get("/download/{file_id}")
def download(file_id: str):
    p = resolve_output(file_id)
    if not p:
        raise HTTPException(404, "This file has expired. Please generate it again.")
    return FileResponse(p, media_type="application/pdf", filename="nyaya-saathi-document.pdf",
                        headers={"Cache-Control": "no-store"})
