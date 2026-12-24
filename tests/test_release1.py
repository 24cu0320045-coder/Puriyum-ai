"""Release 1 tests: auth, claim, chat history, provider fallback, headers."""
import os
import sys
import tempfile
import uuid
from pathlib import Path

os.environ.setdefault("DATABASE_URL", f"sqlite:///{tempfile.mkdtemp()}/puriyum-test.db")
os.environ.pop("GEMINI_API_KEY", None)
os.environ.pop("OPENAI_API_KEY", None)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.services import llm_teacher  # noqa: E402

client = TestClient(app)


def setup_module():
    from app.database import init_db
    init_db()


def _learner():
    r = client.post("/api/learners", json={"name": "R1", "language": "tanglish",
                    "goal": "job", "interest": "shop", "daily_minutes": 30})
    assert r.status_code == 201
    return r.json()


def _email():
    return f"test-{uuid.uuid4().hex[:10]}@example.com"


def test_register_claims_learner_and_me():
    learner = _learner()
    email = _email()
    r = client.post("/api/auth/register", json={
        "email": email, "password": "secret123", "learner_id": learner["id"]})
    assert r.status_code == 201
    data = r.json()
    assert data["learner"]["id"] == learner["id"]
    me = client.get("/api/me", headers={"Authorization": f"Bearer {data['token']}"})
    assert me.status_code == 200 and me.json()["user"]["email"] == email
    assert me.json()["learner"]["id"] == learner["id"]


def test_duplicate_wrong_password_and_login():
    email = _email()
    assert client.post("/api/auth/register", json={
        "email": email, "password": "secret123"}).status_code == 201
    assert client.post("/api/auth/register", json={
        "email": email, "password": "secret123"}).status_code == 409
    assert client.post("/api/auth/login", json={
        "email": email, "password": "wrong-pass"}).status_code == 401
    ok = client.post("/api/auth/login", json={"email": email, "password": "secret123"})
    assert ok.status_code == 200 and ok.json()["token"]
    assert client.get("/api/me").status_code == 401
    assert client.get("/api/me", headers={"Authorization": "Bearer junk"}).status_code == 401


def test_claim_isolation_other_user_cannot_steal():
    learner = _learner()
    first = client.post("/api/auth/register", json={
        "email": _email(), "password": "secret123", "learner_id": learner["id"]})
    assert first.status_code == 201
    second = client.post("/api/auth/register", json={
        "email": _email(), "password": "secret123", "learner_id": learner["id"]})
    assert second.status_code == 409


def test_chat_history_saved_and_scoped():
    learner = _learner()
    r = client.post("/api/tutor/chat", json={
        "message": "loop na enna?", "learner_id": learner["id"]})
    assert r.status_code == 200 and r.json()["conversation_id"]
    conv_id = r.json()["conversation_id"]
    lst = client.get(f"/api/conversations?learner_id={learner['id']}").json()
    assert any(c["id"] == conv_id for c in lst["conversations"])
    got = client.get(f"/api/conversations/{conv_id}?learner_id={learner['id']}").json()
    assert [m["role"] for m in got["messages"]] == ["user", "assistant"]
    other = _learner()
    assert client.get(
        f"/api/conversations/{conv_id}?learner_id={other['id']}").status_code == 403


def test_provider_failure_falls_back_to_offline(monkeypatch):
    class Broken:
        name, label = "gemini", "x"
        def available(self): return True
        def answer(self, *a): raise llm_teacher.ProviderError("boom")
    monkeypatch.setattr(llm_teacher, "provider_chain", lambda: [Broken()])
    result = llm_teacher.tutor_answer("loop na enna?", "shop", "tanglish", [])
    assert result["engine"] == "offline_tutor"
    assert "connect aagala" in result["label_tanglish"]


def test_security_headers_and_status():
    r = client.get("/api/health")
    assert r.headers["x-content-type-options"] == "nosniff"
    assert r.headers["x-frame-options"] == "DENY"
    status = client.get("/api/system/status").json()
    assert any("Release 1" in x for x in status["implemented"])
