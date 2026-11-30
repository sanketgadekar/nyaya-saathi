import difflib
import json
import logging
from functools import lru_cache

from app.config import get_settings
from app.core.llm import client as llm

log = logging.getLogger(__name__)
ALIASES = {"nasik": "nashik", "poona": "pune", "bombay": "mumbai", "bengaluru": "bangalore", "calcutta": "kolkata",
           "madras": "chennai", "gurugram": "gurgaon", "vizag": "visakhapatnam"}
KEYWORDS = {
    "bail": ["bail", "arrest", "jail", "custody", "fir", "undertrial", "jamanat", "girftar", "जमानत", "गिरफ्तार"],
    "domestic_violence": ["domestic", "husband", "wife", "abuse", "violence", "dowry", "498", "दहेज"],
    "consumer": ["consumer", "product", "defect", "refund", "company", "warranty"],
    "rti": ["rti", "information", "government record"],
    "women": ["woman", "wife", "divorce", "maintenance", "harassment", "महिला"],
    "criminal": ["arrest", "case", "fir", "police", "court", "crime", "theft", "cheating"],
    "civil": ["property", "land", "contract", "dispute", "tenant", "money"],
    "family": ["divorce", "custody", "child", "maintenance", "alimony"],
    "juvenile": ["minor", "juvenile", "under 18", "child arrested"],
    "cyber": ["cyber", "online fraud", "upi", "hacked", "phishing"],
}


@lru_cache
def directory() -> list[dict]:
    return json.loads((get_settings().data_dir / "legal_aid.json").read_text(encoding="utf-8"))


def detect_case_types(situation: str) -> list[str]:
    s = situation.lower()
    found = [k for k, words in KEYWORDS.items() if any(w in s for w in words)]
    return found or ["general"]


def _norm(x: str) -> str:
    x = (x or "").strip().lower()
    return ALIASES.get(x, x)


def find_aid(situation: str, district: str, state: str, language: str = "English") -> dict:
    types = detect_case_types(situation)
    d_in, s_in = _norm(district), _norm(state)
    known = {o["district"].lower() for o in directory() if o["scope"] != "national"}
    if d_in and d_in not in known:
        close = difflib.get_close_matches(d_in, list(known), n=1, cutoff=0.78)
        d_in = close[0] if close else d_in
    scored = []
    for o in directory():
        score = 0
        if d_in and d_in in o["district"].lower() and o["scope"] != "national":
            score += 6
        if s_in and s_in in o["state"].lower():
            score += 2
        if o["scope"] == "national":
            score += 1
        score += 2 * len(set(types) & set(o["specialisation"]))
        if score > 1:
            scored.append((score, o))
    scored.sort(key=lambda t: t[0], reverse=True)
    local = [o for _, o in scored if o["scope"] != "national"][:3]
    national = [o for _, o in scored if o["scope"] == "national"][:3]
    options = local + national
    guess = ("Every district has a District Legal Services Authority (DLSA) in the district court complex. "
             "Go there or call NALSA on 15100 to be connected." if not local else None)
    script = None
    try:
        script = llm.call_llm(f"Write a 2-sentence script, in {language}, in simple words, of what a person should say "
                              "when phoning a free legal aid helpline. Be specific to their situation.",
                              f"Situation: {situation}", temperature=0.3, max_tokens=200)
    except llm.LLMError as e:
        log.warning("Legal aid script skipped: %s", e)
    return dict(status="success", case_types=types, district=district, state=state, options=options,
                note=guess, what_to_say=script, language=language)
