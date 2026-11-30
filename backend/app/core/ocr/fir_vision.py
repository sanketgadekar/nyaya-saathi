"""Read an FIR photo/PDF with a vision model and return structured fields."""
import logging

from app.config import get_settings
from app.core.legal.sections import parse_sections
from app.core.llm import client as llm
from app.core.utils.images import load_pages_b64

log = logging.getLogger(__name__)

PROMPT = """You are reading an Indian FIR (First Information Report), possibly in Hindi, Marathi or English.
Extract the fields below and return ONLY one valid JSON object, no commentary.
Rules: copy text exactly as printed; if a field is unreadable or absent use null; NEVER guess or invent;
dates as DD/MM/YYYY; list sections exactly as printed including the Act name if shown (for example "379 IPC", "BNS 303(2)").
{
 "fir_number": null, "police_station": null, "district": null, "state": null,
 "date_of_fir": null, "date_of_offence": null, "accused_name": null, "accused_address": null,
 "sections_charged": [], "complainant_name": null, "brief_facts": null
}"""

FIELDS = ["fir_number", "police_station", "district", "state", "date_of_fir", "date_of_offence",
          "accused_name", "accused_address", "sections_charged", "complainant_name", "brief_facts"]


def empty_fir() -> dict:
    return {k: ([] if k == "sections_charged" else None) for k in FIELDS}


def extract_fir_data(path: str) -> dict:
    s = get_settings()
    pages = load_pages_b64(path)
    content = [{"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{b}"}} for b in pages]
    content.append({"type": "text", "text": PROMPT})
    client = llm._get_client()
    models = [m.strip() for m in s.groq_vision_model.split(",") if m.strip()]  # several allowed, tried in order
    last, missing = None, []
    for model in models:
        for attempt in range(2):
            try:
                r = client.chat.completions.create(model=model, temperature=0.0, max_tokens=1500,
                                                   messages=[{"role": "user", "content": content}])
                data = llm.extract_json(r.choices[0].message.content or "")
                if isinstance(data, dict):
                    out = empty_fir()
                    out.update({k: data.get(k) for k in FIELDS if k in data})
                    secs = out.get("sections_charged") or []
                    out["sections_charged"] = [str(x) for x in secs] if isinstance(secs, list) else [str(secs)]
                    return out
                last = "unreadable model output"
            except Exception as e:
                cfg = llm.classify_error(e, model)
                if cfg and "not available" in str(cfg):
                    log.warning("Vision model %s is not available, trying the next one", model)
                    missing.append(model)
                    break  # next model
                if cfg:
                    raise cfg
                last = e
                log.warning("Vision call failed: %s", e)
    if models and len(missing) == len(models):
        raise llm.classify_error(Exception("model_not_found"), ", ".join(missing))
    raise llm.LLMError(f"Could not read the FIR image: {last}")


def check_confidence(fir: dict) -> float:
    """Share of the five key fields that were found (sections must actually parse)."""
    secs, _ = parse_sections(fir.get("sections_charged") or [])
    checks = [bool(fir.get("fir_number")), bool(fir.get("accused_name")), bool(secs),
              bool(fir.get("date_of_fir") or fir.get("date_of_offence")), bool(fir.get("police_station"))]
    return round(sum(checks) / len(checks), 2)
