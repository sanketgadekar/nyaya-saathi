"""Thin wrapper around Groq. All AI calls in the project go through here so that
models, retries and JSON parsing live in one place."""
import json
import logging
import re
import time

from app.config import get_settings

log = logging.getLogger(__name__)


class LLMError(RuntimeError):
    """Raised when the AI service is not configured or keeps failing."""


class LLMConfigError(LLMError):
    """A setup problem the owner must fix (bad key, wrong model). The message is safe to show."""


def classify_error(e: Exception, model: str = "") -> LLMConfigError | None:
    """Turn Groq 401 / model-not-found errors into clear instructions. None = temporary error."""
    msg = str(e)
    if "invalid_api_key" in msg or "Error code: 401" in msg:
        return LLMConfigError("Groq rejected the API key. Check GROQ_API_KEY in backend/.env (no quotes, no spaces, "
                              "no extra text), then fully restart the server.")
    if "model_not_found" in msg or "decommissioned" in msg or "Error code: 404" in msg:
        return LLMConfigError(f"The AI model '{model}' is not available for your Groq account. Open "
                              "http://localhost:8000/api/health/ai to see the models you can use, then set "
                              "GROQ_TEXT_MODEL / GROQ_VISION_MODEL in backend/.env and restart.")
    return None


_client = None


def _get_client():
    global _client
    s = get_settings()
    if not s.groq_api_key:
        raise LLMConfigError("GROQ_API_KEY is not set. Add it to backend/.env and restart the server.")
    if _client is None:
        from groq import Groq

        _client = Groq(api_key=s.groq_api_key, timeout=60)
    return _client


def _strip_thinking(text: str) -> str:
    return re.sub(r"<think>.*?</think>", "", text, flags=re.S).strip()


def call_llm(system: str, user: str, temperature: float = 0.2, max_tokens: int = 2000,
             json_mode: bool = False, model: str | None = None) -> str:
    s = get_settings()
    client = _get_client()
    kwargs = dict(
        model=model or s.groq_text_model,
        messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
        temperature=temperature,
        max_tokens=max_tokens,
    )
    if json_mode:
        kwargs["response_format"] = {"type": "json_object"}
    last: Exception | None = None
    for attempt in range(3):
        try:
            r = client.chat.completions.create(**kwargs)
            return _strip_thinking(r.choices[0].message.content or "")
        except Exception as e:  # network, rate limit, bad model name ...
            cfg = classify_error(e, kwargs["model"])
            if cfg:
                raise cfg  # no point retrying a wrong key or model
            last = e
            log.warning("LLM call failed (attempt %s): %s", attempt + 1, e)
            time.sleep(1.5 * (attempt + 1))
    raise LLMError(f"AI service error: {last}")


def extract_json(text: str):
    """Parse JSON from a model reply, tolerating code fences and extra prose."""
    if not text:
        return None
    t = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    try:
        return json.loads(t)
    except Exception:
        pass
    for pat in (r"\{.*\}", r"\[.*\]"):
        m = re.search(pat, t, flags=re.S)
        if m:
            try:
                return json.loads(m.group(0))
            except Exception:
                continue
    return None


def call_llm_json(system: str, user: str, **kw):
    """Like call_llm but returns parsed JSON (the word JSON must appear in the prompt)."""
    data = extract_json(call_llm(system, user, json_mode=True, **kw))
    if data is None:
        raise LLMError("The AI returned an unreadable answer. Please try again.")
    return data
