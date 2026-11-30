"""Parse section strings written by humans or OCR ("Sec 379/34 IPC", "BNS 303(2)", "420")."""
import re
from dataclasses import dataclass

_TAG = re.compile(r"\b(IPC|BNS|BNSS|CRPC)\b", re.I)
_NUM = re.compile(r"(\d{1,3}[A-Za-z]?)\s*(?:\(\s*(\d{1,2}[a-z]?)\s*\))?")
_ANCILLARY_IPC = {"34", "149", "120B", "109", "114"}  # common intention, rioting, abetment ...


@dataclass
class ParsedSection:
    raw: str
    law: str | None  # "IPC" | "BNS" | None (unknown, use the case-level law)
    number: str
    sub: str | None = None

    @property
    def key(self) -> str:
        return f"{self.number}({self.sub})" if self.sub else self.number

    def label(self, default_law: str | None = None) -> str:
        return f"{self.law or default_law or ''} {self.key}".strip()


def parse_sections(items, default_law: str | None = None) -> tuple[list[ParsedSection], list[str]]:
    """Return (sections, ancillary). `items` may be a list of strings or one string."""
    if isinstance(items, str):
        items = [items]
    out: list[ParsedSection] = []
    ancillary: list[str] = []
    seen: set[tuple] = set()
    for raw in items or []:
        raw = str(raw)
        tags = {t.upper() for t in _TAG.findall(raw)} & {"IPC", "BNS"}
        overall = tags.pop() if len(tags) == 1 else None
        for piece in re.split(r"[,;&/]|\band\b", raw, flags=re.I):
            tag_m = _TAG.search(piece)
            tag = tag_m.group(1).upper() if tag_m and tag_m.group(1).upper() in ("IPC", "BNS") else overall
            m = _NUM.search(_TAG.sub(" ", piece))
            if not m:
                continue
            number, sub = m.group(1).upper(), m.group(2)
            law = tag
            if (law or default_law) != "BNS" and number in _ANCILLARY_IPC and not sub:
                ancillary.append(f"IPC {number}" if (law or default_law) == "IPC" else number)
                continue
            key = (law, number, sub)
            if key not in seen:
                seen.add(key)
                out.append(ParsedSection(raw=piece.strip(), law=law, number=number, sub=sub))
    return out, ancillary
