import logging

from app.core.llm import client as llm
from app.core.rag import retriever
from app.features.chat.language import detect_language, looks_like_emergency

log = logging.getLogger(__name__)

SYSTEM = """You are Nyaya Saathi, a free legal information assistant for ordinary Indian citizens.
RULES
1. Answer only questions about Indian law and legal procedure. Politely refuse anything else.
2. Use the CONTEXT for section numbers and case names. Never invent a section or case. If the context does not
   cover the question, say so and suggest free legal aid (NALSA, call 15100).
3. Plain everyday words, short sentences, under 180 words. Give the practical next step first.
4. {lang_rule}
5. You give information, not personal legal advice. Never encourage violence, hiding evidence or fleeing.
6. Mention when something is free (legal aid)."""


# Fallback when the AI cannot translate the search query: common legal words -> English
TERM_MAP = {"jamanat": "bail", "जमानत": "bail", "जामीन": "bail", "girftar": "arrest", "गिरफ्तार": "arrest", "अटक": "arrest",
            "pulis": "police", "पुलिस": "police", "पोलीस": "police", "vakil": "lawyer", "वकील": "lawyer", "वकिल": "lawyer",
            "fir": "fir", "dahej": "dowry", "दहेज": "dowry", "talaq": "divorce", "तलाक": "divorce", "chori": "theft",
            "चोरी": "theft", "dhokha": "cheating", "धोखाधड़ी": "cheating", "adalat": "court", "अदालत": "court",
            "nyayalay": "court", "कोर्ट": "court", "kanoon": "law", "कानून": "law", "hak": "rights", "adhikar": "rights",
            "अधिकार": "rights", "हक्क": "rights", "sazaa": "sentence", "saza": "sentence", "सज़ा": "sentence", "शिक्षा": "sentence"}


def english_query(message: str, lang: str) -> str:
    """The legal data is in English, so search with an English version of the question."""
    if lang == "English":
        return message
    mapped = " ".join(TERM_MAP[w] for w in message.lower().replace("?", " ").split() if w in TERM_MAP)
    try:
        q = llm.call_llm("Translate this Indian legal question into a short English search query of key legal terms. "
                         "Return only the query.", message, temperature=0, max_tokens=60)
        return f"{q} {mapped}".strip()
    except llm.LLMError:
        return f"{mapped} {message}".strip()


def chat(message: str, history: list[dict], language: str = "auto") -> dict:
    if language and language != "auto":
        lang, script = language, "native"
    else:
        d = detect_language(message)
        lang, script = d["language"], d["script"]
    if lang == "English":
        rule = "Reply in simple English."
    elif script == "roman":
        rule = f"The user typed {lang} in English letters. Reply in simple {lang} written in English letters (romanised)."
    else:
        rule = f"Reply in {lang}, in its own script."
    docs = retriever.search(english_query(message, lang), None, 6)
    ctx = "\n".join(f"- {d.text}" for d in docs) or "No matching legal text found."
    hist = "\n".join(f"{'User' if t['role'] == 'user' else 'Assistant'}: {t['content'][:600]}" for t in history[-6:])
    answer = llm.call_llm(SYSTEM.format(lang_rule=rule),
                          f"Conversation so far:\n{hist or '(none)'}\n\nUser question: {message}\n\nCONTEXT:\n{ctx}",
                          temperature=0.3, max_tokens=900)
    sources = []
    for d in docs:
        label = d.meta.get("ref") or d.meta.get("name") or d.id
        if d.kind == "offence":
            label = f"{d.meta['law']} {d.meta['section']} - {d.meta['title']}"
        if label not in sources:
            sources.append(label)
    return dict(status="success", answer=answer, detected_language=lang, script=script,
                sources=sources[:5], emergency=looks_like_emergency(message))
