"""High-level retrieval helpers used by the features."""
from app.core.legal.sections import ParsedSection
from app.core.rag.knowledge import Doc, get_kb

BAIL_CORE = ["prov:p478", "prov:p479", "prov:p480", "prov:p187"]


def search(query: str, kinds: list[str] | None = None, n: int = 5) -> list[Doc]:
    return get_kb().search(query, kinds, n)


def rights_for(situation: str, n: int = 6) -> list[Doc]:
    kb = get_kb()
    out = {d.id: d for d in kb.core_docs("right")}
    for d in kb.search(situation, ["right"], n):
        out.setdefault(d.id, d)
    return list(out.values())


def bail_context(sections: list[ParsedSection], law: str, extra_query: str = "") -> list[Doc]:
    """Everything the bail drafter may cite: each charged offence, the core bail
    provisions, and the most relevant Supreme Court precedents."""
    kb = get_kb()
    docs: dict[str, Doc] = {}
    for s in sections:
        entry, _ = kb.find_offence(law, s)
        if entry:
            d = kb.get(f"off:{entry['law']}:{entry['section']}")
            docs[d.id] = d
            eq = kb.get(f"off:{'BNS' if entry['law'] == 'IPC' else 'IPC'}:{entry['equivalent'].split(' ', 1)[1]}")
            if eq:
                docs[eq.id] = eq
    for did in BAIL_CORE:
        docs[did] = kb.get(did)
    for d in kb.search("bail undertrial detention speedy trial " + extra_query, ["precedent"], 4):
        docs[d.id] = d
    return list(docs.values())


def precedents_for(query: str, n: int = 3) -> list[Doc]:
    return get_kb().search(query, ["precedent"], n)
