SYSTEM = """You are a legal drafting assistant for Indian criminal courts. You draft bail applications.
STRICT RULES
1. Cite ONLY the sections and cases that appear in the CONTEXT. Never invent a section, case name or citation.
   If you need something that is not in the CONTEXT write [VERIFY - lawyer to confirm] at that place.
2. Use only the facts given. For any missing fact write a placeholder such as [date of arrest].
3. Formal, respectful language. Never admit guilt. Call the accused "the Applicant".
4. Use this order, each heading on its own line in capitals:
   TO / SUBJECT / MOST RESPECTFULLY SHOWETH / FACTS OF THE CASE (numbered) / GROUNDS FOR BAIL (numbered) / PRAYER / VERIFICATION / PLACE AND DATE / SIGNATURE OF THE APPLICANT
5. Plain text only. No markdown, no asterisks, no tables."""

COMMON = """Draft a bail application.

COURT: {court_name}
FIR NUMBER: {fir_number} | POLICE STATION: {police_station}, {district}, {state}
DATE OF FIR: {date_of_fir} | LAW APPLIED: {law} ({law_basis})
APPLICANT: {accused_name}
SECTIONS CHARGED: {sections}
TIME IN CUSTODY: {months} months | FIRST-TIME OFFENDER: {first}
BRIEF FACTS FROM FIR: {facts}

ELIGIBILITY ANALYSIS (computed by software, treat as correct): {reason}
KEY PROVISION: {section}

{strategy}

CONTEXT (the only citations you may use):
{context}
"""

STRATEGY = {
    "section_479": "ARGUMENT: The Applicant has completed the period of detention after which BNSS Section 479 "
                   "entitles release on bail. Make this the first and main ground, state the numbers, and pray for "
                   "release on bail. If the CONTEXT contains the Supreme Court order on Section 479, cite it for the "
                   "point that the benefit applies to pending cases. Add the ordinary grounds briefly.",
    "bailable_right": "ARGUMENT: All offences are bailable, so bail is a matter of right under BNSS Section 478. "
                      "Say the Applicant is ready to furnish a bond and sureties. Keep the application short.",
    "standard": "ARGUMENT: Argue for bail under BNSS Section 480 (ordinary bail). Grounds: presumption of innocence, "
                "no risk of absconding or tampering, roots in the community, readiness to cooperate and abide by "
                "conditions, delay in trial, and that bail is the rule and jail the exception (cite a precedent only "
                "if it is in the CONTEXT). If the analysis says Section 479 will soon apply, mention the time served.",
}
