"""Central configuration. Every setting can be overridden with an environment variable
or a line in backend/.env (see .env.example)."""
from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent  # .../backend


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=BASE_DIR / ".env", extra="ignore")

    app_env: str = "development"
    cors_origins: str = "http://localhost:3000"  # comma separated list

    # --- AI (Groq) ---
    groq_api_key: str = ""  # note: a GROQ_API_KEY set in the system environment overrides .env
    groq_text_model: str = "llama-3.3-70b-versatile"
    groq_vision_model: str = "qwen/qwen3.6-27b,meta-llama/llama-4-scout-17b-16e-instruct"

    # --- Limits ---
    max_upload_mb: int = 8
    rate_limit_per_minute: int = 30
    pdf_ttl_minutes: int = 30

    # --- Knowledge base: auto | chroma | lexical ---
    rag_backend: str = "auto"
    chroma_dir: str = str(BASE_DIR / "storage" / "chroma")

    # --- Storage for reminders: Supabase if both are set, otherwise local SQLite ---
    supabase_url: str = ""
    supabase_key: str = ""  # use the *service_role* key, backend only
    sqlite_path: str = str(BASE_DIR / "storage" / "nyaya.db")

    # --- WhatsApp (Twilio). Empty = dry-run (messages are only logged) ---
    twilio_account_sid: str = ""
    twilio_auth_token: str = ""
    twilio_whatsapp_from: str = ""  # e.g. +14155238886 (Twilio sandbox)

    # --- Reminders ---
    scheduler_enabled: bool = True
    reminder_hour: int = 9
    timezone: str = "Asia/Kolkata"
    case_status_api_url: str = ""  # optional third-party API, see README
    admin_token: str = ""  # protects POST /api/reminders/run

    @property
    def cors_list(self) -> list[str]:
        return [o.strip().rstrip("/") for o in self.cors_origins.split(",") if o.strip()]

    @property
    def upload_dir(self) -> Path:
        return BASE_DIR / "storage" / "uploads"

    @property
    def output_dir(self) -> Path:
        return BASE_DIR / "storage" / "output"

    @property
    def data_dir(self) -> Path:
        return BASE_DIR / "app" / "data"

    @property
    def font_dir(self) -> Path:
        return BASE_DIR / "app" / "assets" / "fonts"


@lru_cache
def get_settings() -> Settings:
    s = Settings()
    for d in (s.upload_dir, s.output_dir, Path(s.chroma_dir).parent):
        d.mkdir(parents=True, exist_ok=True)
    return s
