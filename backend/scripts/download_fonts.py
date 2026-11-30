"""Download Noto fonts used for PDFs in Indian languages (about 6 MB total).
Run once:  python scripts/download_fonts.py"""
import sys
import urllib.request
from pathlib import Path

DEST = Path(__file__).resolve().parent.parent / "app" / "assets" / "fonts"
BASE = "https://github.com/notofonts/notofonts.github.io/raw/main/fonts/{fam}/hinted/ttf/{fam}-{style}.ttf"
FILES = [("NotoSans", "Regular"), ("NotoSans", "Bold")] + [
    (f"NotoSans{s}", "Regular")
    for s in ("Devanagari", "Tamil", "Telugu", "Bengali", "Gujarati", "Kannada", "Malayalam", "Gurmukhi", "Oriya")
]


def main() -> int:
    DEST.mkdir(parents=True, exist_ok=True)
    failed = 0
    for fam, style in FILES:
        target = DEST / f"{fam}-{style}.ttf"
        if target.exists() and target.stat().st_size > 10_000:
            continue
        try:
            print("downloading", target.name)
            urllib.request.urlretrieve(BASE.format(fam=fam, style=style), target)
        except Exception as e:
            failed += 1
            print("  FAILED:", e)
    print("done" if not failed else f"{failed} font(s) failed - PDFs in that language will use a fallback")
    return 0


if __name__ == "__main__":
    sys.exit(main())
