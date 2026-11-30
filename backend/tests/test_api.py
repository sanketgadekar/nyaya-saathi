import io
import json
from pathlib import Path

from PIL import Image

from app.core.rag.knowledge import get_kb


def png_bytes():
    b = io.BytesIO()
    Image.new("RGB", (50, 50), "white").save(b, "PNG")
    return b.getvalue()


def test_health_and_kb(client):
    j = client.get("/api/health").json()
    assert j["status"] == "ok" and j["knowledge_docs"] > 50


def test_kb_hybrid_search():
    ids = [d.id for d in get_kb().search("undertrial served half of sentence bail", n=4)]
    assert "prov:p479" in ids or "right:r006" in ids


def test_eligibility_endpoint(client):
    r = client.post("/api/bail/eligibility", json={"sections": ["IPC 420"], "months_in_custody": 50,
                                                   "is_first_offender": False, "date_of_offence": "01/01/2023"})
    assert r.status_code == 200 and r.json()["law"]["law"] == "IPC" and r.json()["eligibility"]["eligible"] is True
    assert client.post("/api/bail/eligibility", json={"sections": ["abc"], "months_in_custody": 1}).status_code == 422


def test_upload_validation(client):
    r = client.post("/api/fir/explain", files={"file": ("x.jpg", b"not an image", "image/jpeg")})
    assert r.status_code == 415
    big = b"\xff\xd8\xff" + b"0" * (9 * 1024 * 1024)
    assert client.post("/api/fir/explain", files={"file": ("x.jpg", big, "image/jpeg")}).status_code == 413


def test_rights_with_ai(client, fake_llm):
    fake_llm["json"] = {"rights": [{"id": "r003", "title": "Meet a lawyer", "meaning": "m", "action": "a"},
                                   {"id": "bogus", "title": "x"}]}
    j = client.post("/api/rights", json={"situation": "I was arrested by the police"}).json()
    assert [r["id"] for r in j["rights"]] == ["r003"]  # unknown ids are dropped


def test_rights_fallback_when_ai_down(client, monkeypatch):
    from app.core.llm import client as llm

    def boom(*a, **k):
        raise llm.LLMError("down")
    monkeypatch.setattr(llm, "call_llm_json", boom)
    j = client.post("/api/rights", json={"situation": "police arrested my brother"}).json()
    assert j["ai_available"] is False and len(j["rights"]) >= 5


def test_chat_roman_hindi(client, fake_llm):
    j = client.post("/api/chat", json={"message": "mujhe jamanat kaise milegi", "history": []}).json()
    assert j["detected_language"] == "Hindi" and j["script"] == "roman" and j["sources"]


def test_fir_charge_facts_deterministic(client, fake_llm):
    from app.features.fir_explainer.service import explain_charges
    out = explain_charges({"sections_charged": ["BNS 103", "BNS 999"], "date_of_fir": "01/09/2024"})
    assert out["urgency"] == "HIGH" and out["charges"][1]["found"] is False


def test_document_draft_and_download(client, fake_llm):
    fake_llm["text"] = "TO\nThe PIO\n\nSUBJECT: RTI\n1. Please share [____ department] records."
    j = client.post("/api/documents/draft", json={"situation": "I want information about road repair work under RTI"}).json()
    assert j["document_type"] == "rti" and j["placeholders"]
    pdf = client.get(j["pdf_url"])
    assert pdf.status_code == 200 and pdf.content.startswith(b"%PDF")
    assert client.get("/api/download/../etc").status_code in (404, 422)
    assert client.get("/api/download/" + "0" * 32).status_code == 404


def test_legal_aid(client, fake_llm):
    j = client.post("/api/legal-aid", json={"situation": "arrested need bail", "district": "Nasik", "state": "Maharashtra"}).json()
    assert j["options"][0]["district"] == "Nashik" and any(o["phone"] == "15100" for o in j["options"])


def test_reminders_flow(client, fake_llm):
    from datetime import date, timedelta
    from app.features.reminders import service
    d = (date.today() + timedelta(days=3)).isoformat()
    r = client.post("/api/reminders", json={"cnr_number": "MHNS010123452024", "phone": "98765 43210", "name": "Raju", "next_hearing_date": d})
    assert r.status_code == 200, r.text
    rid = r.json()["reminder"]["id"]
    assert client.post("/api/reminders", json={"cnr_number": "BAD", "phone": "9876543210", "name": "Raju"}).status_code == 422
    assert service.run_due_reminders()["sent"] == 1
    assert service.run_due_reminders()["sent"] == 0  # never sent twice
    assert client.delete(f"/api/reminders/{rid}", params={"phone": "1111111111"}).status_code == 404
    assert client.delete(f"/api/reminders/{rid}", params={"phone": "9876543210"}).status_code == 200
    assert client.post("/api/reminders/run").status_code == 403
    assert client.post("/api/reminders/run", headers={"x-admin-token": "secret"}).status_code == 200


def test_bail_pipeline_end_to_end(client, fake_llm, monkeypatch):
    fir = {"fir_number": "12/2024", "police_station": "Panchavati", "district": "Nashik", "state": "Maharashtra",
           "date_of_fir": "10/08/2024", "accused_name": "Raju", "sections_charged": ["BNS 303(2)"], "brief_facts": "Theft."}
    fake_llm["text"] = "TO\nThe Court\n\nGROUNDS\n1. BNSS Section 479 applies. Section 888 of BNS."
    r = client.post("/api/bail/application", data={"fir_data": json.dumps(fir), "months_in_custody": "14", "language": "English"})
    j = r.json()
    assert j["status"] == "success" and j["bail_type"] == "section_479"
    assert any("BNS 888" in f for f in j["flagged_sections"])      # hallucinated citation is caught
    assert j["confidence_score"] < 1 and client.get(j["pdf_url"]).status_code == 200


def test_bail_pipeline_stops_on_unreadable_image(client, fake_llm, monkeypatch):
    from app.features.bail import pipeline
    monkeypatch.setattr(pipeline, "extract_fir_data", lambda p: {"sections_charged": []})
    r = client.post("/api/bail/application", files={"file": ("f.png", png_bytes(), "image/png")}, data={"months_in_custody": "5"})
    assert r.json()["status"] == "error" and "not clear" in r.json()["message"]


def test_bail_job_progress(client, fake_llm):
    import time
    fir = {"police_station": "X", "accused_name": "A", "sections_charged": ["BNS 281"], "date_of_fir": "01/09/2024", "fir_number": "1/24"}
    jid = client.post("/api/bail/jobs", data={"fir_data": json.dumps(fir), "months_in_custody": "1"}).json()["job_id"]
    for _ in range(50):
        j = client.get(f"/api/bail/jobs/{jid}").json()
        if j["status"] in ("done", "error"):
            break
        time.sleep(0.1)
    assert j["status"] == "done" and j["result"]["bail_type"] == "bailable_right"
    assert j["steps"][0]["state"] == "skipped" and j["steps"][-1]["state"] == "done"


def test_bad_key_and_missing_model_give_clear_errors(client, monkeypatch):
    from app.core.llm import client as llm
    e401 = Exception("Error code: 401 - {'error': {'code': 'invalid_api_key'}}")
    assert "API key" in str(llm.classify_error(e401))
    e404 = Exception("Error code: 404 - {'error': {'code': 'model_not_found'}}")
    assert "not available" in str(llm.classify_error(e404, "x-model"))
    assert llm.classify_error(Exception("timeout")) is None

    class Boom:
        class chat:
            class completions:
                @staticmethod
                def create(**k):
                    raise e404
    monkeypatch.setattr(llm, "_get_client", lambda: Boom)
    r = client.post("/api/fir/explain", files={"file": ("a.png", png_bytes(), "image/png")})
    assert r.status_code == 503 and "not available" in r.json()["detail"]
