"""Background jobs so the browser can show *real* progress instead of a fake timer.
Jobs live in memory, so run a single server process (see README)."""
import threading
import time
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from app.features.bail.pipeline import STEPS, run_bail_pipeline

_pool = ThreadPoolExecutor(max_workers=2, thread_name_prefix="bail")
_jobs: dict[str, dict] = {}
_lock = threading.Lock()
_TTL = 3600


def _new_steps(skip_ocr: bool) -> list[dict]:
    return [{"id": i, "label": l, "state": "skipped" if (i == "ocr" and skip_ocr) else "pending"} for i, l in STEPS]


def _mark(job: dict, done_id: str):
    ids = [s["id"] for s in job["steps"]]
    for s in job["steps"][: ids.index(done_id) + 1]:
        if s["state"] != "skipped":
            s["state"] = "done"
    for s in job["steps"]:
        if s["state"] == "pending":
            s["state"] = "running"
            break


def submit(params: dict) -> str:
    job_id = uuid.uuid4().hex
    job = {"id": job_id, "status": "queued", "steps": _new_steps(bool(params.get("fir_data"))),
           "result": None, "error": None, "created": time.time()}
    with _lock:
        for k in [k for k, v in _jobs.items() if time.time() - v["created"] > _TTL]:
            _jobs.pop(k, None)
        _jobs[job_id] = job

    def work():
        job["status"] = "running"
        first = next((s for s in job["steps"] if s["state"] == "pending"), None)
        if first:
            first["state"] = "running"
        try:
            res = run_bail_pipeline(params, on_step=lambda sid: _mark(job, sid))
            job["result"] = res
            job["status"] = "done" if res.get("status") == "success" else "error"
            job["error"] = None if job["status"] == "done" else res.get("message")
        except Exception as e:
            job["status"], job["error"] = "error", str(e)
        finally:
            p = params.get("image_path")
            if p:
                Path(p).unlink(missing_ok=True)

    _pool.submit(work)
    return job_id


def get(job_id: str) -> dict | None:
    j = _jobs.get(job_id)
    return None if not j else {k: j[k] for k in ("id", "status", "steps", "result", "error")}
