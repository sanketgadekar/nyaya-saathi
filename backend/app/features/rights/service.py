"""Rights awareness. Core rights are always included; the AI only chooses order and
explains them in the user's language. If the AI is down we return the stored rights."""
import logging

from app.core.llm import client as llm
from app.core.rag import retriever

log = logging.getLogger(__name__)


def get_rights(situation: str, language: str = "English") -> dict:
    docs = retriever.rights_for(situation, n=6)
    ctx = "\n".join(f"[{d.meta['id']}] {d.meta['title']} | {d.meta['ref']} | {d.meta['text']} | Action: {d.meta['action']}" for d in docs)
    by_id = {d.meta["id"]: d for d in docs}
    system = (f"You are a rights advisor for Indian citizens. Write in {language}, very simple words. Use ONLY the "
              "rights in the CONTEXT; do not invent any. Pick the rights that apply to the person's situation "
              "(always keep the free legal aid right). Return JSON: {\"rights\": [{\"id\": \"r001\", "
              "\"title\": \"...\", \"meaning\": \"one sentence\", \"action\": \"what to do right now, one sentence\"}]}. "
              "Order by urgency. Do not change ids or section references.")
    try:
        data = llm.call_llm_json(system, f"Situation: {situation}\n\nCONTEXT:\n{ctx}", temperature=0.2)
        items = []
        for r in data.get("rights", []):
            d = by_id.get(r.get("id"))
            if d:
                items.append(dict(id=d.meta["id"], title=r.get("title") or d.meta["title"], section=d.meta["ref"],
                                  meaning=r.get("meaning") or d.meta["text"], action=r.get("action") or d.meta["action"]))
        if items:
            return dict(status="success", rights=items, language=language, ai_available=True)
    except llm.LLMError as e:
        log.warning("Rights fell back to stored text: %s", e)
    items = [dict(id=d.meta["id"], title=d.meta["title"], section=d.meta["ref"], meaning=d.meta["text"],
                  action=d.meta["action"]) for d in docs]
    return dict(status="success", rights=items, language="English", ai_available=False)
