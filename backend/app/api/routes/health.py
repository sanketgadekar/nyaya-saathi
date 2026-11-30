import httpx
from fastapi import APIRouter

from app.config import get_settings
from app.core.notify.whatsapp import mode
from app.core.rag.knowledge import get_kb
from app.core.storage.reminders_store import get_store
from app.core.translation.translator import SUPPORTED_LANGUAGES
from app.features.reminders.scheduler import running

router = APIRouter()


@router.get("/health")
def health():
    s, kb = get_settings(), get_kb()
    return {"status": "ok", "ai_configured": bool(s.groq_api_key), "knowledge_docs": len(kb.docs),
            "search_backend": kb.backend_name, "reminder_storage": get_store().name,
            "whatsapp": mode(), "scheduler_running": running(),
            "fonts_installed": (s.font_dir / "NotoSans-Regular.ttf").exists()}


@router.get("/languages")
def languages():
    return {"languages": list(SUPPORTED_LANGUAGES)}


@router.get("/health/ai")
def health_ai():
    """Asks Groq which models your key can use and checks the configured ones. Open this in a browser when AI fails."""
    s = get_settings()
    if not s.groq_api_key:
        return {"key_valid": False, "problem": "GROQ_API_KEY is empty. Add it to backend/.env and restart."}
    try:
        r = httpx.get("https://api.groq.com/openai/v1/models", headers={"Authorization": f"Bearer {s.groq_api_key}"}, timeout=20)
    except Exception as e:
        return {"key_valid": None, "problem": f"Could not reach Groq: {e}"}
    if r.status_code == 401:
        return {"key_valid": False, "problem": "Groq says the key is invalid. Create a new key at console.groq.com, paste it "
                "into backend/.env as GROQ_API_KEY=gsk_... (no quotes or spaces), and restart the server."}
    if r.status_code != 200:
        return {"key_valid": None, "problem": f"Groq returned {r.status_code}: {r.text[:200]}"}
    ids = sorted(m["id"] for m in r.json().get("data", []))
    vision = [m.strip() for m in s.groq_vision_model.split(",") if m.strip()]
    return {"key_valid": True, "text_model": s.groq_text_model, "text_model_available": s.groq_text_model in ids,
            "vision_models": {m: (m in ids) for m in vision}, "available_models": ids,
            "tip": "Set GROQ_VISION_MODEL to a model from available_models that accepts images (see console.groq.com/docs/vision). "
                   "You can list several separated by commas; they are tried in order."}
