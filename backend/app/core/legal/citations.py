"""Anti-hallucination guard: find statute citations in AI text and check each one
exists in the retrieved legal context."""
import re

_LONG = {
    "BHARATIYA NAGARIK SURAKSHA SANHITA": "BNSS", "BHARATIYA NYAYA SANHITA": "BNS",
    "INDIAN PENAL CODE": "IPC", "CODE OF CRIMINAL PROCEDURE": "CRPC",
}
_SHORT = r"(BNSS|BNS|IPC|CrPC)"
_P1 = re.compile(_SHORT + r"\s*(?:Sections?|Sec\.?|S\.|§)?\s*(\d{1,3}[A-Z]?)", re.I)
_P2 = re.compile(r"Sections?\s+(\d{1,3}[A-Z]?)(?:\(\d+\))?\s+(?:of\s+(?:the\s+)?)?(" + "|".join(_LONG) + "|" + _SHORT + ")", re.I)
_ART = re.compile(r"Article\s+(\d{1,3}[A-Z]?)", re.I)


def _norm_law(x: str) -> str:
    x = x.upper()
    return _LONG.get(x, x)


def find_citations(text: str) -> set[str]:
    found = set()
    for law, num in _P1.findall(text or ""):
        found.add(f"{_norm_law(law)} {num.upper()}")
    for num, law, *_ in _P2.findall(text or ""):
        found.add(f"{_norm_law(law)} {num.upper()}")
    for num in _ART.findall(text or ""):
        found.add(f"ARTICLE {num.upper()}")
    return found


def normalise_cite(c: str) -> str:
    c = re.sub(r"\(.*?\)", "", c.upper())
    c = re.sub(r"\b(SECTIONS?|SEC\.?)\b", "", c)
    return re.sub(r"\s+", " ", c).strip()


def unsupported_citations(text: str, allowed: set[str]) -> list[str]:
    allowed_n = {normalise_cite(a) for a in allowed}
    return sorted(c for c in find_citations(text) if normalise_cite(c) not in allowed_n)
