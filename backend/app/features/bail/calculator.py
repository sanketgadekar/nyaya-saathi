"""Bail eligibility calculator (pure Python, no AI).

Rules implemented (BNSS 2023):
* S.478  - bailable offence: bail is a right.
* S.479  - undertrial detained for 1/2 of the maximum sentence (1/3 for a first-time offender
           who was never convicted) must be released on bail. Not for offences punishable with
           death/life, and not where other cases are pending. The Supreme Court (Aug 2024) applied
           it to cases pending on 1 July 2024 irrespective of the offence date.
* otherwise - standard bail under S.480.
If any charged section is missing from our data the result is "indeterminate". We never guess.
"""
import math

from app.core.legal.sections import ParsedSection
from app.core.rag.knowledge import get_kb

SECTION_REF = {"479": "BNSS Section 479", "478": "BNSS Section 478", "480": "BNSS Section 480"}


def _result(**kw) -> dict:
    base = dict(eligible=None, bail_type="indeterminate", section="", reason="", caveats=[],
                max_years=None, months_served=None, threshold_pct=None, served_pct=None,
                months_remaining=None, resolved=[], unresolved=[])
    base.update(kw)
    return base


def compute_eligibility(sections: list[ParsedSection], law: str, months_in_custody: float,
                        is_first_offender: bool, other_pending_cases: bool = False) -> dict:
    kb = get_kb()
    resolved, unresolved, caveats = [], [], []
    for s in sections:
        entry, note = kb.find_offence(law, s)
        if entry is None:
            unresolved.append(s.label(law))
            continue
        resolved.append(entry)
        if note:
            caveats.append(note)
        if entry.get("note"):
            caveats.append(f"{entry['law']} {entry['section']}: {entry['note']}")

    info = [f"{e['law']} {e['section']} - {e['title']}" for e in resolved]
    if unresolved or not resolved:
        names = ", ".join(unresolved) or "the charged sections"
        return _result(
            section=SECTION_REF["480"], resolved=info, unresolved=unresolved, months_served=months_in_custody,
            reason=(f"We could not look up {names} in our legal data, so eligibility cannot be calculated "
                    "reliably. Please ask a legal aid lawyer to check Section 479 BNSS for you."),
            caveats=caveats)

    if all(e["bailable"] for e in resolved):
        return _result(eligible=True, bail_type="bailable_right", section=SECTION_REF["478"], resolved=info,
                       months_served=months_in_custody, caveats=caveats,
                       reason="All the charged offences are bailable. Bail is a right under BNSS Section 478.")

    if any(e["life"] or e["death"] for e in resolved):
        return _result(eligible=False, bail_type="not_applicable", section=SECTION_REF["480"], resolved=info,
                       months_served=months_in_custody, caveats=caveats,
                       reason=("At least one offence is punishable with death or life imprisonment, so Section 479 "
                               "does not apply. Ordinary bail arguments under BNSS Section 480 apply."))

    if other_pending_cases:
        return _result(eligible=False, bail_type="standard", section=SECTION_REF["480"], resolved=info,
                       months_served=months_in_custody, caveats=caveats,
                       reason=("Section 479 is not available when investigation or trial in more than one case is "
                               "pending. Ordinary bail arguments under BNSS Section 480 apply."))

    max_years = max(e["max_years"] for e in resolved)
    if len(resolved) > 1:
        caveats.append("Several offences are charged. The longest maximum sentence was used; courts may read "
                       "Section 479 differently, so confirm with a lawyer.")
    caveats.append("Time lost because of delay caused by the accused is excluded, and the court may refuse "
                   "release for reasons recorded in writing.")
    max_months = max_years * 12
    frac = 1 / 3 if is_first_offender else 1 / 2
    threshold = max_months * frac
    served_pct = round(months_in_custody / max_months * 100, 1)
    pct = 33.3 if is_first_offender else 50
    who = "a first-time offender" if is_first_offender else "an accused with a previous conviction"
    common = dict(max_years=max_years, months_served=months_in_custody, threshold_pct=pct,
                  served_pct=served_pct, resolved=info, caveats=caveats)
    if months_in_custody >= threshold:
        return _result(eligible=True, bail_type="section_479", section=SECTION_REF["479"], **common,
                       reason=(f"The accused has been in custody {months_in_custody:g} months, which is {served_pct}% "
                               f"of the {max_years:g}-year maximum. For {who} the threshold is {pct}%, so release on "
                               "bail is available as of right under BNSS Section 479."))
    remaining = math.ceil(threshold - months_in_custody)
    return _result(eligible=False, bail_type="standard", section=SECTION_REF["480"], months_remaining=remaining,
                   **common,
                   reason=(f"The accused has served {served_pct}% of the {max_years:g}-year maximum. For {who} "
                           f"{pct}% is needed under Section 479, about {remaining} more month(s). Ordinary bail "
                           "arguments under BNSS Section 480 apply until then."))
