from app.core.legal.citations import unsupported_citations
from app.core.legal.law_router import detect_applicable_law
from app.core.legal.sections import parse_sections
from app.features.bail.calculator import compute_eligibility
from app.features.chat.language import detect_language, looks_like_emergency


def test_parse_sections_variants():
    s, anc = parse_sections(["Sec 379/34 IPC", "BNS 303(2), 318"])
    assert [(x.law, x.key) for x in s] == [("IPC", "379"), ("BNS", "303(2)"), ("BNS", "318")]
    assert anc == ["IPC 34"]


def test_law_router():
    assert detect_applicable_law("30/06/2024")["law"] == "IPC"
    assert detect_applicable_law("01/07/2024")["law"] == "BNS"
    assert detect_applicable_law("01/01/2024", "01/08/2024")["basis"] == "offence_date"  # offence date wins
    r = detect_applicable_law(None, None)
    assert r["assumed"] and r["law"] == "BNS"
    assert detect_applicable_law("01/01/2020", override="BNS")["law"] == "BNS"


def _calc(secs, m, first=True, pending=False, law="BNS"):
    s, _ = parse_sections(secs, law)
    return compute_eligibility(s, law, m, first, pending)


def test_479_first_offender_one_third():
    assert _calc(["BNS 303(2)"], 12)["eligible"] is True        # 1/3 of 36 months
    r = _calc(["BNS 303(2)"], 10)
    assert r["eligible"] is False and r["months_remaining"] == 2


def test_479_repeat_offender_half():
    assert _calc(["BNS 303(2)"], 17, first=False)["eligible"] is False
    assert _calc(["BNS 303(2)"], 18, first=False)["eligible"] is True


def test_life_offence_and_pending_cases_excluded():
    assert _calc(["BNS 103"], 100)["bail_type"] == "not_applicable"
    assert _calc(["BNS 303(2)"], 30, pending=True)["eligible"] is False


def test_unknown_section_is_never_guessed():
    r = _calc(["BNS 999"], 20)
    assert r["bail_type"] == "indeterminate" and r["eligible"] is None and r["unresolved"]


def test_bailable_is_a_right_and_laws_do_not_mix():
    assert _calc(["BNS 281"], 1)["bail_type"] == "bailable_right"
    assert _calc(["IPC 406"], 1, law="IPC")["max_years"] == 3
    assert _calc(["BNS 316(2)"], 1)["max_years"] == 5


def test_citation_guard():
    text = "Under BNSS Section 479 and Section 999 of the BNS and Article 21."
    assert unsupported_citations(text, {"BNSS 479", "ARTICLE 21"}) == ["BNS 999"]


def test_language_detection():
    assert detect_language("मुझे जमानत कैसे मिलेगी")["language"] == "Hindi"
    assert detect_language("मला जामीन कसा मिळेल आहे काय")["language"] == "Marathi"
    d = detect_language("mujhe jamanat kaise milegi")
    assert d == {"language": "Hindi", "script": "roman"}
    assert detect_language("How do I get bail?")["language"] == "English"
    assert looks_like_emergency("they are beating me in the lockup")
