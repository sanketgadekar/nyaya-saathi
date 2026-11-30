import hmac

from fastapi import APIRouter, Depends, Header, HTTPException

from app import schemas
from app.config import get_settings
from app.deps import rate_limit
from app.features.reminders import service

router = APIRouter(prefix="/reminders", dependencies=[Depends(rate_limit)])


@router.post("")
def register(req: schemas.ReminderRequest):
    rec = service.register(req.cnr_number, req.phone, req.name, req.language, req.next_hearing_date)
    return {"status": "success", "reminder": {k: rec[k] for k in ("id", "cnr", "next_hearing", "days_until", "reminder_days")},
            "message": f"Reminders set for {rec['name']}. You will get WhatsApp messages 7, 3 and 1 day before the hearing."}


@router.delete("/{reminder_id}")
def cancel(reminder_id: str, phone: str):
    if not service.cancel(reminder_id, phone):
        raise HTTPException(404, "No active reminder found for that id and phone number.")
    return {"status": "success", "message": "Reminder cancelled."}


@router.post("/run")
def run_now(x_admin_token: str = Header(default="")):
    """Manually trigger the daily job (admin only). Needs ADMIN_TOKEN in .env."""
    tok = get_settings().admin_token
    if not tok or not hmac.compare_digest(tok, x_admin_token):
        raise HTTPException(403, "Forbidden.")
    return service.run_due_reminders()
