import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.api.routes import ai_features, bail, files, health, reminders
from app.config import get_settings
from app.core.llm.client import LLMConfigError, LLMError
from app.core.rag.knowledge import get_kb
from app.core.utils.files import start_cleanup_thread
from app.features.reminders.scheduler import start_scheduler, stop_scheduler

logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
log = logging.getLogger("nyaya")


@asynccontextmanager
async def lifespan(app: FastAPI):
    s = get_settings()
    kb = get_kb()  # load legal data (and build the vector index if available) once at start
    log.info("Knowledge base ready: %s documents, search=%s", len(kb.docs), kb.backend_name)
    if not s.groq_api_key:
        log.warning("GROQ_API_KEY is not set: AI features will return an error until you add it to .env")
    start_cleanup_thread()
    start_scheduler()
    yield
    stop_scheduler()


app = FastAPI(title="Nyaya Saathi API", version="2.0.0", lifespan=lifespan,
              description="Free multilingual legal help for Indian citizens.")
app.add_middleware(CORSMiddleware, allow_origins=get_settings().cors_list, allow_credentials=False,
                   allow_methods=["GET", "POST", "DELETE"], allow_headers=["*"])


@app.exception_handler(LLMError)
async def llm_error_handler(_: Request, exc: LLMError):
    return JSONResponse(status_code=503, content={"detail": str(exc) if isinstance(exc, LLMConfigError) or "GROQ_API_KEY" in str(exc) else
                        "The AI service is busy or unavailable. Please try again in a minute."})


for r in (health.router, ai_features.router, bail.router, reminders.router, files.router):
    app.include_router(r, prefix="/api")


@app.get("/")
def root():
    return {"name": "Nyaya Saathi API", "version": "2.0.0", "docs": "/docs", "health": "/api/health"}
