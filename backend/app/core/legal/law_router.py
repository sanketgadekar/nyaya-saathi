"""Decide whether a case falls under the old (IPC/CrPC) or new (BNS/BNSS) criminal laws.
The new laws apply to offences committed on or after 1 July 2024."""
from datetime import date

from .dates import parse_date

BNS_START = date(2024, 7, 1)


def detect_applicable_law(offence_date=None, fir_date=None, override: str | None = None) -> dict:
    if override and override.upper() in ("IPC", "BNS"):
        return {"law": override.upper(), "assumed": False, "basis": "user_choice"}
    # The date of the *offence* decides, the FIR date is only a fallback.
    for basis, value in (("offence_date", offence_date), ("fir_date", fir_date)):
        d = parse_date(value)
        if d:
            return {"law": "BNS" if d >= BNS_START else "IPC", "assumed": False, "basis": basis}
    return {"law": "BNS", "assumed": True, "basis": "default"}
