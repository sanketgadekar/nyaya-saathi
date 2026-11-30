import logging

from apscheduler.schedulers.background import BackgroundScheduler

from app.config import get_settings
from app.features.reminders.service import run_due_reminders

log = logging.getLogger(__name__)
_sched: BackgroundScheduler | None = None


def start_scheduler() -> bool:
    global _sched
    s = get_settings()
    if not s.scheduler_enabled or _sched:
        return False
    _sched = BackgroundScheduler(timezone=s.timezone)
    _sched.add_job(run_due_reminders, "cron", hour=s.reminder_hour, minute=0, id="daily-reminders",
                   misfire_grace_time=3600, coalesce=True)
    _sched.start()
    log.info("Reminder scheduler started (daily at %02d:00 %s)", s.reminder_hour, s.timezone)
    return True


def stop_scheduler():
    global _sched
    if _sched:
        _sched.shutdown(wait=False)
        _sched = None


def running() -> bool:
    return bool(_sched and _sched.running)
