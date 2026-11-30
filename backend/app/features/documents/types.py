"""The 9 document types. `fields` are details we ask for; anything missing becomes a [____] placeholder."""
LAW_NAMES = """OFFICIAL NAMES - use exactly, never guess other section numbers:
- Bail as of right (bailable offence): BNSS 2023, Section 478
- Bail after detention for part of the maximum sentence: BNSS 2023, Section 479
- Bail in non-bailable offences: BNSS 2023, Section 480
- Anticipatory bail: BNSS 2023, Section 482
- FIR / complaint to police: BNSS 2023, Section 173 (if police refuse, write to the Superintendent of Police, Section 173(4))
- Maintenance: BNSS 2023, Section 144 (earlier CrPC 125)
- Domestic violence application: Protection of Women from Domestic Violence Act 2005, Section 12
- RTI request: Right to Information Act 2005, Section 6(1); reply due in 30 days, Section 7(1)
- Consumer complaint: Consumer Protection Act 2019, Section 35; limitation two years, Section 69
- Free legal aid: Article 39A of the Constitution; Legal Services Authorities Act 1987"""

DOC_TYPES = {
    "bail": dict(name="Bail Application", to="The Hon'ble Court of Sessions / Judicial Magistrate First Class",
        fields=["fir_number", "police_station", "sections", "date_of_arrest", "months_in_custody"],
        hint="Bail application under BNSS 478/479/480 as fits the facts. Mention time already in custody and readiness to follow conditions.",
        keywords=["bail", "arrested", "jail", "custody", "undertrial", "locked up", "detained", "jamanat", "जमानत"]),
    "anticipatory": dict(name="Anticipatory Bail Application", to="The Hon'ble Court of Sessions / High Court",
        fields=["fir_number", "police_station", "sections", "reason_for_apprehension"],
        hint="Application under BNSS 482 by a person who fears arrest. Stress cooperation with the investigation.",
        keywords=["anticipatory", "fear of arrest", "might be arrested", "pre-arrest", "afraid police"]),
    "rti": dict(name="RTI Application", to="The Public Information Officer",
        fields=["department", "information_sought", "period"],
        hint="Letter requesting information under RTI Act Section 6(1). List each question separately and numbered. Mention the Rs 10 fee (BPL applicants are exempt).",
        keywords=["rti", "right to information", "government record", "public record", "transparency"]),
    "consumer": dict(name="Consumer Complaint", to="The District Consumer Disputes Redressal Commission",
        fields=["opposite_party", "purchase_date", "amount_paid", "defect", "relief_sought"],
        hint="Complaint under Consumer Protection Act 2019 Section 35, with facts, deficiency, and relief such as refund and compensation.",
        keywords=["consumer", "defective", "refund", "warranty", "online shopping", "seller", "service complaint"]),
    "police_complaint": dict(name="Police Complaint", to="The Station House Officer",
        fields=["police_station", "date_of_incident", "place", "accused_details", "witnesses"],
        hint="Written complaint to the SHO requesting registration of an FIR under BNSS Section 173.",
        keywords=["lodge fir", "report crime", "police complaint", "register case", "complaint against"]),
    "dv_complaint": dict(name="Domestic Violence Complaint", to="The Hon'ble Magistrate",
        fields=["respondent_name", "relationship", "incidents", "relief_sought"],
        hint="Application under Section 12 PWDVA 2005 asking for protection, residence and monetary relief.",
        keywords=["domestic violence", "husband beating", "dowry", "498a", "cruelty by husband", "harassment at home"]),
    "maintenance": dict(name="Maintenance Application", to="The Hon'ble Family Court / Magistrate",
        fields=["respondent_name", "marriage_date", "monthly_income_of_respondent", "amount_claimed"],
        hint="Application under BNSS Section 144 for monthly maintenance.",
        keywords=["maintenance", "alimony", "child support", "monthly support", "nafqa"]),
    "legal_notice": dict(name="Legal Notice", to="The Opposite Party",
        fields=["opposite_party", "demand", "deadline_days"],
        hint="Formal legal notice with facts, a clear demand, and a deadline (usually 15 days) before legal action.",
        keywords=["legal notice", "demand money back", "send notice", "final warning", "warn someone"]),
    "affidavit": dict(name="General Affidavit", to="Before the Notary / Executive Magistrate",
        fields=["age", "occupation", "purpose", "statements"],
        hint="Affidavit in numbered paragraphs starting 'I, ..., do hereby solemnly affirm and state as under', with deponent verification.",
        keywords=["affidavit", "sworn statement", "self declaration", "notarized"]),
}
