"""LLM based translation that keeps section numbers untouched."""
import logging
import re

from app.core.llm import client as llm

log = logging.getLogger(__name__)

SUPPORTED_LANGUAGES = {
    "English": "en", "Hindi": "hi", "Marathi": "mr", "Tamil": "ta", "Telugu": "te",
    "Bengali": "bn", "Gujarati": "gu", "Kannada": "kn", "Malayalam": "ml", "Punjabi": "pa", "Odia": "or",
}
_CHUNK = 2800


def _chunks(text: str) -> list[str]:
    parts, cur = [], ""
    for para in re.split(r"\n{2,}", text):
        if len(cur) + len(para) > _CHUNK and cur:
            parts.append(cur)
            cur = ""
        cur += para + "\n\n"
    if cur.strip():
        parts.append(cur)
    return parts


def translate_text(text: str, target_language: str) -> str:
    if target_language == "English" or target_language not in SUPPORTED_LANGUAGES or not text.strip():
        return text
    system = (f"You are a professional legal translator. Translate into {target_language}. "
              "Keep section numbers (e.g. BNS 303, BNSS 479), article numbers, case names, names of people, "
              "dates, numbers and placeholders such as [____] exactly as they are. Keep the line breaks and "
              "numbering. Return only the translation.")
    out = [llm.call_llm(system, c, temperature=0.1, max_tokens=3500).strip() for c in _chunks(text)]
    return "\n\n".join(out)


def safe_translate(text: str, target_language: str) -> tuple[str, bool]:
    """Returns (text, ok). Falls back to the original text if the AI is unavailable."""
    try:
        return translate_text(text, target_language), True
    except llm.LLMError as e:
        log.warning("Translation failed: %s", e)
        return text, False
