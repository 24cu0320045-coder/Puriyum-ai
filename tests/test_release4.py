"""Release 4 + QA fixes + Play Store prep + phone OTP tests."""
import io
import zipfile

from fastapi.testclient import TestClient

from app.main import app
from app.services.llm_teacher import _offline_answer

client = TestClient(app)


def _learner(name="R4"):
    r = client.post("/api/learners", json={"name": name, "language": "tanglish",
                    "goal": "job", "interest": "shop", "daily_minutes": 60})
    assert r.status_code == 201
    return r.json()["id"]


def test_offline_dictionary_no_crash():
    # Regression: braces in template crashed .format() -> tutor 500 live.
    out = _offline_answer("dictionary na enna", "shop")
    assert "prices" in out["answer"] and out["engine"] == "offline_tutor"
    r = client.post("/api/tutor/chat", json={"message": "dictionary explain pannunga"})
    assert r.status_code == 200


def test_build_project_crud_isolation_export():
    lid, other = _learner("Owner"), _learner("Other")
    r = client.post("/api/build/projects", json={"learner_id": lid, "name": "Marks App"})
    assert r.status_code == 201
    pid = r.json()["id"]
    assert {f["path"] for f in r.json()["files"]} == {"main.py", "README.md"}
    # isolation
    assert client.get(f"/api/build/projects/{pid}?learner_id={other}").status_code == 403
    # file upsert + bad path
    r = client.put(f"/api/build/projects/{pid}/files",
                   json={"learner_id": lid, "path": "helper.py", "content": "x = 1\n"})
    assert r.status_code == 200 and r.json()["file_count"] == 3
    assert client.put(f"/api/build/projects/{pid}/files",
                      json={"learner_id": lid, "path": "../evil.py", "content": ""}).status_code == 422
    # rename + export zip contents
    assert client.put(f"/api/build/projects/{pid}",
                      json={"learner_id": lid, "name": "Marks App v2"}).status_code == 200
    r = client.get(f"/api/build/projects/{pid}/export?learner_id={lid}")
    assert r.status_code == 200
    names = zipfile.ZipFile(io.BytesIO(r.content)).namelist()
    assert "main.py" in names and "helper.py" in names and "README.md" in names
    # delete file + project
    assert client.delete(f"/api/build/projects/{pid}/files?learner_id={lid}&path=helper.py").status_code == 200
    assert client.delete(f"/api/build/projects/{pid}?learner_id={lid}").status_code == 200
    assert client.get(f"/api/build/projects/{pid}?learner_id={lid}").status_code == 404


def test_ai_build_offline_fallback_labelled():
    lid = _learner("Builder")
    r = client.post("/api/build/ai", json={"learner_id": lid,
                    "prompt": "student marks calculator app"})
    assert r.status_code == 201
    body = r.json()
    assert body["engine"] in ("gemini", "offline_template")
    assert body["files"] and body["label_tanglish"]


def test_privacy_terms_and_account_deletion():
    assert "Privacy Policy" in client.get("/privacy").text
    assert "Terms" in client.get("/terms").text
    lid = _learner("DeleteMe")
    r = client.post("/api/auth/register", json={"email": "del@test.com",
                    "password": "password123", "display_name": "D", "learner_id": lid})
    token = r.json()["token"]
    hdr = {"Authorization": f"Bearer {token}"}
    assert client.request("DELETE", "/api/me", json={"password": "wrong"},
                          headers=hdr).status_code == 401
    assert client.request("DELETE", "/api/me", json={"password": "password123"},
                          headers=hdr).status_code == 200
    assert client.get("/api/me", headers=hdr).status_code == 401
    assert client.get(f"/api/learners/{lid}").status_code == 404


def test_phone_otp_unconfigured_honest():
    cfg = client.get("/api/config").json()
    assert cfg["firebase"]["configured"] is False  # no env in tests
    assert "pending" in cfg["otp_note_tanglish"]
    r = client.post("/api/auth/phone", json={"id_token": "x" * 40})
    assert r.status_code == 503  # never fake OTP


def test_phone_otp_mocked_verify_creates_and_links(monkeypatch):
    import app.services.firebase_auth as fb
    monkeypatch.setattr(fb, "configured", lambda: True)
    monkeypatch.setattr(fb, "verify_id_token",
                        lambda token: {"phone_number": "+919876543210"})
    lid = _learner("PhoneUser")
    r = client.post("/api/auth/phone", json={"id_token": "t" * 40, "learner_id": lid})
    assert r.status_code == 200
    assert r.json()["user"]["phone"] == "+919876543210"
    assert r.json()["learner"]["id"] == lid
    # second login same phone -> same user
    r2 = client.post("/api/auth/phone", json={"id_token": "t" * 40})
    assert r2.json()["user"]["id"] == r.json()["user"]["id"]


def test_assessment_irt_theta():
    lid = _learner("IRT")
    q = client.post("/api/assessments/generate",
                    json={"learner_id": lid, "concept": "print"}).json()
    r = client.post("/api/assessments/submit", json={"learner_id": lid,
                    "question_id": q["question_id"], "selected": 0, "order": q["order"]})
    assert r.status_code == 200 and "ability_theta" in r.json()["irt"]
