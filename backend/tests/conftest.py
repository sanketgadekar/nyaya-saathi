import os
import tempfile

_tmp = tempfile.mkdtemp()
os.environ.update(RAG_BACKEND="lexical", SCHEDULER_ENABLED="false", SQLITE_PATH=os.path.join(_tmp, "t.db"),
                  GROQ_API_KEY="test", SUPABASE_URL="", SUPABASE_KEY="", RATE_LIMIT_PER_MINUTE="1000",
                  ADMIN_TOKEN="secret")
import pytest  # noqa: E402
from fastapi.testclient import TestClient  # noqa: E402

from app.core.llm import client as llm  # noqa: E402


@pytest.fixture
def client():
    from app.main import app
    with TestClient(app) as c:
        yield c


@pytest.fixture
def fake_llm(monkeypatch):
    """Replace the AI with canned answers. Returns a dict you can edit per test."""
    box = {"text": "Plain answer.\n\nBNSS Section 479 applies. [VERIFY - lawyer to confirm]", "json": {}}
    monkeypatch.setattr(llm, "call_llm", lambda *a, **k: box["text"])
    monkeypatch.setattr(llm, "call_llm_json", lambda *a, **k: box["json"])
    return box
