"""Turn an uploaded image or PDF into small JPEGs that fit the vision model limits."""
import base64
import io
from pathlib import Path

from PIL import Image, ImageOps

MAX_SIDE = 1600
MAX_PAGES = 2


def _to_jpeg_b64(img: Image.Image) -> str:
    img = ImageOps.exif_transpose(img).convert("RGB")
    img.thumbnail((MAX_SIDE, MAX_SIDE))
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode()


def load_pages_b64(path: str | Path) -> list[str]:
    """Return base64 JPEG strings: one per image, or the first pages of a PDF."""
    path = Path(path)
    if path.suffix.lower() == ".pdf":
        import pypdfium2 as pdfium

        pdf = pdfium.PdfDocument(str(path))
        out = []
        for i in range(min(len(pdf), MAX_PAGES)):
            out.append(_to_jpeg_b64(pdf[i].render(scale=2).to_pil()))
        if not out:
            raise ValueError("The PDF has no pages.")
        return out
    with Image.open(path) as img:
        return [_to_jpeg_b64(img)]
