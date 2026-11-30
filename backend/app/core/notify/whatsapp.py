"""Send WhatsApp messages with Twilio. Without credentials this is a dry run (logged only)."""
import logging

from app.config import get_settings

log = logging.getLogger(__name__)


def mode() -> str:
    s = get_settings()
    return "twilio" if (s.twilio_account_sid and s.twilio_auth_token and s.twilio_whatsapp_from) else "dry-run"


def send_whatsapp(phone: str, body: str) -> bool:
    s = get_settings()
    if mode() == "dry-run":
        log.info("[WhatsApp dry-run] to %s: %s", phone, body)
        return True
    try:
        from twilio.rest import Client

        Client(s.twilio_account_sid, s.twilio_auth_token).messages.create(
            from_=f"whatsapp:{s.twilio_whatsapp_from}", to=f"whatsapp:{phone}", body=body)
        return True
    except Exception as e:
        log.error("WhatsApp send failed for %s: %s", phone, e)
        return False
