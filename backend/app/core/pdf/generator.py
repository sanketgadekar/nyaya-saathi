"""Court-style PDFs with proper shaping for Indian scripts (fpdf2 + HarfBuzz).
Fonts come from app/assets/fonts (python scripts/download_fonts.py). If fonts are missing
we fall back to the built-in Latin font and say so inside the PDF."""
import logging
import re
from pathlib import Path

from fpdf import FPDF

from app.config import get_settings

log = logging.getLogger(__name__)

SCRIPT_FONT = {
    "Hindi": "NotoSansDevanagari", "Marathi": "NotoSansDevanagari", "Tamil": "NotoSansTamil",
    "Telugu": "NotoSansTelugu", "Bengali": "NotoSansBengali", "Gujarati": "NotoSansGujarati",
    "Kannada": "NotoSansKannada", "Malayalam": "NotoSansMalayalam", "Punjabi": "NotoSansGurmukhi",
    "Odia": "NotoSansOriya",
}
INK, MUTED, BRICK, TEAL, AMBER = (27, 42, 92), (95, 99, 110), (180, 35, 24), (15, 118, 110), (180, 110, 0)


def clean_text(text: str) -> str:
    """Remove markdown that the AI sometimes adds."""
    text = re.sub(r"\*\*(.*?)\*\*", r"\1", text)
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.M)
    text = re.sub(r"^\s*[-*]\s+", "• ", text, flags=re.M)
    return text.replace("`", "").strip()


class LegalPDF(FPDF):
    def __init__(self, language: str):
        super().__init__(format="A4")
        self.language = language
        self.set_margins(18, 16, 18)
        self.set_auto_page_break(True, 18)
        fd = get_settings().font_dir
        self.unicode_ok = (fd / "NotoSans-Regular.ttf").exists()
        self.script_ok = False
        self.family = "Helvetica"
        if self.unicode_ok:
            self.add_font("Latin", "", str(fd / "NotoSans-Regular.ttf"))
            bold = fd / "NotoSans-Bold.ttf"
            self.add_font("Latin", "B", str(bold if bold.exists() else fd / "NotoSans-Regular.ttf"))
            self.family = "Latin"
        sf = SCRIPT_FONT.get(language)
        if sf and (fd / f"{sf}-Regular.ttf").exists() and self.unicode_ok:
            self.add_font("Script", "", str(fd / f"{sf}-Regular.ttf"))
            self.add_font("Script", "B", str(fd / f"{sf}-Regular.ttf"))
            self.script_ok = True
        self.set_text_shaping(True) if self.unicode_ok else None

    # ---- helpers ----
    def safe(self, text: str) -> str:
        if self.unicode_ok:
            return text
        return text.encode("latin-1", "replace").decode("latin-1")  # core font fallback

    def use(self, style="", size=10.5, native=False, color=(20, 20, 20)):
        fam = "Script" if (native and self.script_ok) else self.family
        self.set_font(fam, style, size)
        if native and self.script_ok:
            self.set_fallback_fonts(["Latin"], exact_match=False)
        else:
            self.set_fallback_fonts([])
        self.set_text_color(*color)

    def line_out(self, text, style="", size=10.5, native=False, color=(20, 20, 20), align="L", h=None, gap=1.5):
        self.use(style, size, native, color)
        self.multi_cell(0, h or size * 0.52, self.safe(text), align=align, new_x="LMARGIN", new_y="NEXT")
        self.ln(gap)

    def footer(self):
        self.set_y(-13)
        self.use("", 7.5, color=MUTED)
        self.cell(0, 5, "AI-assisted draft by Nyaya Saathi. Must be reviewed by an advocate before filing. "
                  f"Page {self.page_no()}/{{nb}}", align="C")


def _banner(pdf: LegalPDF, text: str, color):
    pdf.set_fill_color(*[int(c * 0.10 + 255 * 0.90) for c in color])
    pdf.use("B", 10.5, color=color)
    pdf.multi_cell(0, 6, pdf.safe(text), fill=True, border=0, new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)


def _body(pdf: LegalPDF, text: str, native: bool):
    for line in clean_text(text).split("\n"):
        line = line.rstrip()
        if not line.strip():
            pdf.ln(2.5)
            continue
        heading = (line.isupper() and len(line) < 70) or (re.match(r"^[A-Za-z .,'&/()-]{3,45}:$", line) is not None)
        pdf.line_out(line, "B" if heading else "", 10.5, native, h=5.6, gap=0.8)


def _notice_if_font_missing(pdf: LegalPDF):
    if pdf.language in SCRIPT_FONT and not pdf.script_ok:
        _banner(pdf, "Fonts for this language are not installed on the server, so the text below may not display "
                     "correctly. Run: python scripts/download_fonts.py", BRICK)


def generate_bail_pdf(*, application_text: str, english_text: str | None, fir_data: dict, eligibility: dict,
                      law_info: dict, court_name: str, confidence: float, flagged: list[str],
                      language: str, output_path: Path) -> Path:
    pdf = LegalPDF(language)
    pdf.alias_nb_pages()
    pdf.add_page()
    native = language != "English"
    _notice_if_font_missing(pdf)
    pdf.line_out(f"IN THE {court_name.upper()}", "B", 13, color=INK, align="C")
    pdf.line_out(f"{fir_data.get('district') or '[District]'}, {fir_data.get('state') or '[State]'}", "", 10.5,
                 color=MUTED, align="C", gap=4)

    rows = [("FIR number", fir_data.get("fir_number")), ("Police station", fir_data.get("police_station")),
            ("Date of FIR", fir_data.get("date_of_fir")), ("Accused / Applicant", fir_data.get("accused_name")),
            ("Sections", ", ".join(fir_data.get("sections_charged") or [])),
            ("Law applied", f"{law_info.get('law')} ({'assumed' if law_info.get('assumed') else 'from ' + law_info.get('basis', '').replace('_', ' ')})")]
    for k, v in rows:
        pdf.use("B", 9.5, color=MUTED)
        pdf.cell(42, 5.5, pdf.safe(k))
        pdf.use("", 9.5)
        pdf.multi_cell(0, 5.5, pdf.safe(str(v or "-")), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)

    ok = eligibility.get("eligible")
    colour = TEAL if ok else (AMBER if ok is None else INK)
    _banner(pdf, f"{eligibility.get('section', '')}: {eligibility.get('reason', '')}", colour)
    _body(pdf, application_text, native)

    if flagged or confidence < 0.9:
        pdf.add_page()
        pdf.line_out("Lawyer review checklist", "B", 12, color=INK)
        pdf.line_out(f"Drafting confidence: {int(confidence * 100)}%. Please verify these points before filing:", "", 10)
        for f in flagged or ["No automatic flags, but every citation and fact must still be verified."]:
            pdf.line_out("• " + f, "", 9.5, color=BRICK, h=5)
        for c in eligibility.get("caveats", []):
            pdf.line_out("• " + c, "", 9.5, h=5)
    if english_text and native:
        pdf.add_page()
        pdf.line_out("Annexure: English version", "B", 12, color=INK)
        _body(pdf, english_text, False)
    pdf.output(str(output_path))
    return output_path


def generate_document_pdf(*, title: str, text: str, language: str, output_path: Path, notes: list[str] | None = None) -> Path:
    pdf = LegalPDF(language)
    pdf.alias_nb_pages()
    pdf.add_page()
    _notice_if_font_missing(pdf)
    pdf.line_out(title, "B", 13, color=INK, align="C", gap=4)
    _body(pdf, text, language != "English")
    if notes:
        pdf.ln(3)
        _banner(pdf, "Fill in before use: " + "; ".join(notes), AMBER)
    pdf.output(str(output_path))
    return output_path
