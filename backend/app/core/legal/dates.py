import re
from datetime import date, datetime

_FORMATS = ("%d/%m/%Y", "%d-%m-%Y", "%d.%m.%Y", "%Y-%m-%d", "%d/%m/%y", "%d-%m-%y", "%d %b %Y", "%d %B %Y")


def parse_date(value) -> date | None:
    if not value:
        return None
    if isinstance(value, date):
        return value
    s = re.sub(r"\s+", " ", str(value).strip())
    for fmt in _FORMATS:
        try:
            return datetime.strptime(s, fmt).date()
        except ValueError:
            continue
    return None
