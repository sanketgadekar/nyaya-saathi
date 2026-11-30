from pathlib import Path

from app.core.pdf.generator import generate_document_pdf


def test_pdf_english_and_hindi(tmp_path):
    for lang, text in (("English", "TO\nThe Court\n1. Hello"), ("Hindi", "आवेदक को गिरफ्तार किया गया। BNSS 479")):
        out = generate_document_pdf(title="Test", text=text, language=lang, output_path=Path(tmp_path / f"{lang}.pdf"))
        assert out.read_bytes().startswith(b"%PDF")
