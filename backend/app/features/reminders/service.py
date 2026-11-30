import logging
import re
from datetime import date, datetime
from zoneinfo import ZoneInfo

import httpx
from fastapi import HTTPException

from app.config import get_settings
from app.core.legal.dates import parse_date
from app.core.notify.whatsapp import send_whatsapp
from app.core.storage.reminders_store import get_store
from app.core.translation.translator import safe_translate

log = logging.getLogger(__name__)
OFFSETS = (7, 3, 1)
CNR_RE = re.compile(r"^[A-Z]{4}\d{12}$")


def normalise_phone(p: str) -> str:
    d = re.sub(r"[^\d+]", "", p or "")
    if re.fullmatch(r"\d{10}", d):
        return "+91" + d
    if re.fullmatch(r"91\d{10}", d):
        return "+" + d
    if re.fullmatch(r"\+\d{11,14}", d):
        return d
    raise HTTPException(422, "Enter a valid 10-digit mobile number.")


def fetch_case_status(cnr: str) -> dict | None:
    """Optional: ask a third-party case-status API. The official eCourts site uses a captcha, so
    there is no free official API. Set CASE_STATUS_API_URL to a service that returns
    {"next_hearing_date": "YYYY-MM-DD", "case_title": "...", "court": "..."}."""
    url = get_settings().case_status_api_url
    if not url:
        return None
    try:
        r = httpx.get(url, params={"cnr": cnr}, timeout=15)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        log.warning("Case status lookup failed: %s", e)
        return None


def _today() -> date:
    return datetime.now(ZoneInfo(get_settings().timezone)).date()


def _message(rec: dict, days: int) -> str:
    when = "tomorrow" if days == 1 else f"in {days} days"
    text = (f"Nyaya Saathi reminder: your court hearing (case {rec['cnr']}"
            f"{', ' + rec['case_title'] if rec.get('case_title') else ''}) is {when}, on {rec['next_hearing']}. "
            "Keep your documents ready and reach court early. Free legal aid: call 15100.")
    return safe_translate(text, rec.get("language") or "English")[0]


def register(cnr: str, phone: str, name: str, language: str, next_hearing: str | None) -> dict:
    cnr = (cnr or "").strip().upper()
    if not CNR_RE.match(cnr):
        raise HTTPException(422, "A CNR has 16 characters: 4 letters then 12 digits, for example MHNS010123452024.")
    info = fetch_case_status(cnr) or {}
    hearing = parse_date(next_hearing) or parse_date(info.get("next_hearing_date"))
    if not hearing:
        raise HTTPException(422, "Enter the date of your next hearing (find it on ecourts.gov.in or your court notice).")
    if hearing < _today():
        raise HTTPException(422, "That hearing date has already passed.")
    rec = get_store().add(dict(cnr=cnr, name=name.strip(), phone=normalise_phone(phone), language=language,
                               case_title=info.get("case_title"), court=info.get("court"), next_hearing=hearing.isoformat()))
    days = (hearing - _today()).days
    send_whatsapp(rec["phone"], safe_translate(
        f"Hello {rec['name']}, you are registered with Nyaya Saathi. We will remind you on WhatsApp before your "
        f"hearing on {hearing.isoformat()}.", language)[0])
    return {**rec, "days_until": days, "reminder_days": [d for d in OFFSETS if d <= days]}


def cancel(rid: str, phone: str) -> bool:
    rec = get_store().get(rid)
    if not rec or rec["phone"] != normalise_phone(phone):
        return False
    get_store().deactivate(rid)
    return True


def run_due_reminders(today: date | None = None) -> dict:
    """Called once a day by the scheduler. Sends each reminder (7, 3 and 1 day before) only once."""
    store, today = get_store(), today or _today()
    sent = expired = 0
    for rec in store.list_active():
        hearing = parse_date(rec["next_hearing"])
        if not hearing or hearing < today:
            store.deactivate(rec["id"])
            expired += 1
            continue
        days = (hearing - today).days
        if days in OFFSETS and days not in rec["sent_offsets"]:
            if send_whatsapp(rec["phone"], _message(rec, days)):
                store.mark_sent(rec["id"], days)
                sent += 1
    log.info("Reminder run: %s sent, %s expired", sent, expired)
    return {"sent": sent, "expired": expired}
