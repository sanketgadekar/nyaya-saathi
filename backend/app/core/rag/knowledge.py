"""Loads the legal JSON data and offers hybrid search:
exact section lookup + keyword (TF-IDF style) search + optional vector search (ChromaDB)."""
import hashlib
import json
import logging
import math
import re
from collections import Counter
from dataclasses import dataclass, field
from functools import lru_cache

from app.config import get_settings
from app.core.legal.sections import ParsedSection

log = logging.getLogger(__name__)
_STOP = set("a an the of to in on and or is are was were be for with by at from my me i you your it this that as not no do does did have has had can will shall which who what when how".split())


@dataclass
class Doc:
    id: str
    kind: str  # offence | right | provision | precedent
    text: str
    meta: dict = field(default_factory=dict)
    cites: list[str] = field(default_factory=list)
    score: float = 0.0


def _tok(t: str) -> list[str]:
    return [w for w in re.findall(r"[a-z0-9]+", t.lower()) if w not in _STOP and len(w) > 1]


def _severity(e: dict) -> float:
    return 1000 if (e["life"] or e["death"]) else float(e["max_years"] or 0)


class KnowledgeBase:
    def __init__(self):
        d = get_settings().data_dir
        load = lambda n: json.loads((d / n).read_text(encoding="utf-8"))
        self.offences = load("offences.json")
        self.rights = load("rights.json")
        self.provisions = load("provisions.json")
        self.precedents = load("precedents.json")
        self.docs: list[Doc] = []
        self._index: dict[tuple, dict] = {}
        self._by_number: dict[tuple, list[dict]] = {}
        for e in self.offences:
            self._index[(e["law"], e["section"].upper())] = e
            num = re.match(r"\d+[A-Z]?", e["section"].upper()).group(0)
            self._by_number.setdefault((e["law"], num), []).append(e)
            self.docs.append(Doc(f"off:{e['law']}:{e['section']}", "offence", e["summary"], e,
                                 [f"{e['law']} {num}"]))
        for r in self.rights:
            self.docs.append(Doc(f"right:{r['id']}", "right", f"{r['title']} - {r['ref']}: {r['text']}", r, r["cites"]))
        for p in self.provisions:
            self.docs.append(Doc(f"prov:{p['id']}", "provision", f"{p['ref']} - {p['title']}: {p['text']}", p, p["cites"]))
        for c in self.precedents:
            self.docs.append(Doc(f"prec:{c['id']}", "precedent", f"{c['name']} {c['citation']}: {c['principle']}", c, c["cites"]))
        self._by_id = {x.id: x for x in self.docs}
        # keyword index
        self._tf = [Counter(_tok(x.text + " " + x.meta.get("title", ""))) for x in self.docs]
        df = Counter(w for tf in self._tf for w in tf)
        n = len(self.docs)
        self._idf = {w: math.log(1 + n / c) for w, c in df.items()}
        self.vector = None
        self._init_vector()

    # ---------- vector (optional) ----------
    def _init_vector(self):
        mode = get_settings().rag_backend
        if mode == "lexical":
            return
        try:
            from app.core.rag.vector import ChromaIndex

            h = hashlib.sha256("".join(x.text for x in self.docs).encode()).hexdigest()[:16]
            self.vector = ChromaIndex(get_settings().chroma_dir, self.docs, h)
        except Exception as e:  # not installed, model download blocked, low memory ...
            self.vector = None
            if mode == "chroma":
                log.error("RAG_BACKEND=chroma but ChromaDB failed: %s", e)
            else:
                log.warning("Vector search unavailable, using keyword search only (%s)", e)

    @property
    def backend_name(self) -> str:
        return "hybrid (chroma + keyword)" if self.vector else "keyword"

    # ---------- exact lookup ----------
    def find_offence(self, law: str, sec: ParsedSection) -> tuple[dict | None, str | None]:
        """Return (entry, note). If a section has several sub-clauses and none was given,
        the most severe one is returned (conservative) with a note."""
        law = sec.law or law
        e = self._index.get((law, sec.key.upper()))
        if e:
            return e, None
        cands = self._by_number.get((law, sec.number.upper()), [])
        if not cands:
            return None, None
        best = max(cands, key=_severity)
        if len(cands) > 1 or sec.sub:
            return best, f"{law} {sec.number} has several clauses; the most serious ({best['section']}) was assumed."
        return best, None

    # ---------- search ----------
    def _keyword(self, query: str, allowed: set[str] | None, n: int) -> list[tuple[Doc, float]]:
        q = Counter(_tok(query))
        nums = set(re.findall(r"\b\d{1,3}[a-z]?\b", query.lower()))
        scored = []
        for doc, tf in zip(self.docs, self._tf):
            if allowed and doc.kind not in allowed:
                continue
            total = sum(len(tf) for _ in [0]) or 1
            s = sum(self._idf.get(w, 0) * (1 + math.log(tf[w])) for w in q if w in tf) / math.sqrt(total)
            if nums and any(re.search(rf"\b{re.escape(x)}\b", doc.text.lower()) for x in nums):
                s += 0.8
            if s > 0:
                scored.append((doc, s))
        scored.sort(key=lambda t: t[1], reverse=True)
        return scored[:n]

    def search(self, query: str, kinds: list[str] | None = None, n: int = 5) -> list[Doc]:
        allowed = set(kinds) if kinds else None
        ranks: dict[str, float] = {}
        for rank, (d, _) in enumerate(self._keyword(query, allowed, n * 3)):
            ranks[d.id] = ranks.get(d.id, 0) + 1 / (60 + rank)
        if self.vector:
            try:
                for rank, did in enumerate(self.vector.search(query, n * 3, kinds)):
                    ranks[did] = ranks.get(did, 0) + 1 / (60 + rank)
            except Exception as e:
                log.warning("Vector search failed, continuing with keyword results: %s", e)
        top = sorted(ranks.items(), key=lambda t: t[1], reverse=True)[:n]
        out = []
        for did, sc in top:
            d = self._by_id[did]
            out.append(Doc(d.id, d.kind, d.text, d.meta, d.cites, sc))
        return out

    def get(self, doc_id: str) -> Doc | None:
        return self._by_id.get(doc_id)

    def core_docs(self, kind: str) -> list[Doc]:
        return [d for d in self.docs if d.kind == kind and d.meta.get("core")]


@lru_cache
def get_kb() -> KnowledgeBase:
    return KnowledgeBase()
