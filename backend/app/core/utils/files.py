"""Safe upload handling and short-lived generated files (PDFs)."""
import re
import threading
import time
import uuid
from pathlib import Path

from fastapi import HTTPException, UploadFile

from app.config import get_settings

_MAGIC = [(b"\xff\xd8\xff", "jpg"), (b"\x89PNG\r\n\x1a\n", "png"), (b"%PDF", "pdf")]
_ID = re.compile(r"^[a-f0-9]{32}$")


def sniff_type(data: bytes) -> str | None:
    for magic, ext in _MAGIC:
        if data.startswith(magic):
            return ext
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return None


def save_upload(file: UploadFile) -> Path:
    """Validate (size + real file type, not the filename) and store in a temp file.
    The caller must delete the returned path when done."""
    s = get_settings()
    limit = s.max_upload_mb * 1024 * 1024
    data = file.file.read(limit + 1)
    if not data:
        raise HTTPException(422, "The uploaded file is empty.")
    if len(data) > limit:
        raise HTTPException(413, f"File too large. Maximum size is {s.max_upload_mb} MB.")
    ext = sniff_type(data)
    if not ext:
        raise HTTPException(415, "Unsupported file. Upload a JPG, PNG, WEBP image or a PDF.")
    path = s.upload_dir / f"{uuid.uuid4().hex}.{ext}"
    path.write_bytes(data)
    return path


def new_output_path() -> tuple[str, Path]:
    file_id = uuid.uuid4().hex
    return file_id, get_settings().output_dir / f"{file_id}.pdf"


def resolve_output(file_id: str) -> Path | None:
    if not _ID.match(file_id or ""):
        return None
    p = get_settings().output_dir / f"{file_id}.pdf"
    ttl = get_settings().pdf_ttl_minutes * 60
    if p.exists() and time.time() - p.stat().st_mtime <= ttl:
        return p
    return None


def cleanup_once() -> int:
    s = get_settings()
    removed = 0
    for folder, ttl in ((s.output_dir, s.pdf_ttl_minutes * 60), (s.upload_dir, 3600)):
        for p in folder.glob("*"):
            try:
                if p.is_file() and time.time() - p.stat().st_mtime > ttl:
                    p.unlink()
                    removed += 1
            except OSError:
                pass
    return removed


def start_cleanup_thread(interval: int = 300) -> None:
    def loop():
        while True:
            time.sleep(interval)
            cleanup_once()

    threading.Thread(target=loop, daemon=True, name="file-cleanup").start()
