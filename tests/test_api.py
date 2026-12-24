"""Puriyum AI standalone tests. Run: python -m pytest tests -q"""
import os
import sys
import tempfile
from pathlib import Path

os.environ["DATABASE_URL"] = "sqlite:///" + tempfile.mktemp(suffix=".db")
os.environ.pop("GEMINI_API_KEY", None)
os.environ.pop("OPENAI_API_KEY", None)
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from fastapi.testclient import TestClient  # noqa: E402

from app.main import app  # noqa: E402
from app.services.bkt import bkt_update  # noqa: E402
from app.services.interpreter import line_feedback, run_code  # noqa: E402

client = TestClient(app)


def setup_module():
    from app.database import init_db
    init_db()


def _make_learner(name="Test Learner"):
    res = client.post("/api/learners", json={
        "name": name, "language": "tanglish", "goal": "job",
        "interest": "shop", "daily_minutes": 60})
    assert res.status_code == 201
    return res.json()


def test_health_and_honest_status():
    assert client.get("/api/health").json()["status"] == "ok"
    status = client.get("/api/system/status").json()
    assert status["llm"]["active_engine"] == "offline_tutor"  # key illa
    assert len(status["outline_lessons"]) == 12
    assert status["roadmap_not_yet"]


def test_pwa_manifest_and_service_worker_served():
    manifest = client.get("/manifest.json")
    assert manifest.status_code == 200
    data = manifest.json()
    assert data["short_name"] == "Friendly Python" and data["display"] == "standalone"
    assert any(i["sizes"] == "512x512" for i in data["icons"])
    sw = client.get("/sw.js")
    assert sw.status_code == 200 and "friendly-python" in sw.text
    home = client.get("/")
    assert home.status_code == 200 and "Friendly Python" in home.text
    assert client.get("/static/icons/icon-192.png").status_code == 200


def test_curriculum_30_lessons_8_playable():
    lessons = client.get("/api/lessons").json()["lessons"]
    assert len(lessons) == 30
    assert sum(1 for l in lessons if l["status"] == "playable") == 18
    outline = client.get("/api/lessons/web-html").json()
    assert outline["status"] == "outline" and outline["exercise"] is None
    # Expected output leak aaga koodadhu
    playable = client.get("/api/lessons/python-numbers").json()
    assert "expected_output" not in playable["exercise"]


def test_onboarding_diagnostic_dashboard():
    learner = _make_learner()
    assert len(learner["id"]) == 36  # UUID public id, password illa
    result = client.post(f"/api/learners/{learner['id']}/diagnostic",
                         json={"answers": {"d1": 0, "d2": -1, "d3": 1, "d4": -1, "d5": -1}}).json()
    assert result["score"] == 2 and result["level"] == "beginner"
    dash = client.get(f"/api/learners/{learner['id']}/dashboard").json()
    assert dash["learner"]["name"] == "Test Learner"
    assert len(dash["mastery"]) == 5
    assert dash["learner"]["streak_days"] >= 1
    assert "revision_queue" in dash


def test_learner_isolation():
    a = _make_learner("Learner A")
    b = _make_learner("Learner B")
    client.post("/api/exercises/check", json={
        "lesson_slug": "python-numbers", "learner_id": a["id"],
        "code": "price = 20\nquantity = 4\ntotal = price * quantity\nprint(total)"})
    dash_a = client.get(f"/api/learners/{a['id']}/dashboard").json()
    dash_b = client.get(f"/api/learners/{b['id']}/dashboard").json()
    assert dash_a["learner"]["xp"] == 10 and dash_a["attempts_total"] == 1
    assert dash_b["learner"]["xp"] == 0 and dash_b["attempts_total"] == 0
    assert dash_b["mastery"] == []
    activity_b = client.get(f"/api/learners/{b['id']}/activity").json()["activity"]
    assert all("python-numbers" not in row["detail"] for row in activity_b)
    assert client.get("/api/learners/not-a-real-id/dashboard").status_code == 404


def test_exercise_check_and_error_doctor():
    ok = client.post("/api/exercises/check", json={
        "lesson_slug": "python-loops", "code": "for i in range(1, 4):\n    print(i)"}).json()
    assert ok["correct"] is True and ok["output"] == "1\n2\n3"
    bad = client.post("/api/exercises/check", json={
        "lesson_slug": "python-print", "code": "Print(\"Vanakkam\")"}).json()
    assert bad["correct"] is False and bad["error_type"] == "capitalisation"
    assert bad["error_line"] == 1
    outline = client.post("/api/exercises/check", json={
        "lesson_slug": "web-html", "code": "print(1)"})
    assert outline.status_code == 400


def test_interpreter_safety_and_features():
    assert run_code("import os\nprint(os.getcwd())")["ok"] is False
    assert run_code("x = open('secret.txt')")["ok"] is False
    assert run_code("while True:\n    print(1)")["ok"] is False  # loop limit
    result = run_code("def double(n):\n    return n * 2\nprint(double(10))")
    assert result["ok"] and result["output"] == "20"
    result = run_code("items = ['tea', 'coffee']\nitems.append('juice')\nprint(len(items))")
    assert result["ok"] and result["output"] == "3"


def test_line_feedback_red_green():
    bad = client.post("/api/code/feedback", json={"code": "Print(\"Hi\")"}).json()
    assert bad["syntax_ok"] is False
    assert bad["lines"][0]["status"] == "error"
    good = line_feedback("price = 20\nprint(price)")
    assert good["syntax_ok"] is True
    assert all(l["status"] in ("ok", "empty") for l in good["lines"])


def test_puriyala_rotates_9_styles():
    styles = set()
    explanations = set()
    for attempt in range(9):
        r = client.post("/api/puriyala", json={
            "lesson_slug": "python-variables", "attempt": attempt, "interest": "bike"}).json()
        styles.add(r["style"])
        explanations.add(r["explanation_tanglish"])
    assert len(styles) == 9 and len(explanations) == 9


def test_mastery_update_and_bkt():
    learner = _make_learner("Mastery Learner")
    info = client.post("/api/mastery/update", json={
        "learner_id": learner["id"], "concept": "loops", "correct": True}).json()
    assert info["p_known"] > info["p_known_before"]
    assert bkt_update(0.80, False) < 0.80
    assert bkt_update(0.10, True, hints_used=2) < bkt_update(0.10, True, hints_used=0)


def test_ai_teacher_offline_fallback_labelled():
    answer = client.post("/api/tutor/chat", json={
        "message": "Loop na enna?", "interest": "shop"}).json()
    assert answer["engine"] == "offline_tutor"
    assert "Offline" in answer["label_tanglish"]
    unknown = client.post("/api/tutor/chat", json={
        "message": "Quantum physics pathi sollunga"}).json()
    assert unknown["engine"] == "offline_tutor"
    assert "variable" in unknown["answer"]  # guides to topics, never bare "I don't know"
    hi = client.post("/api/tutor/chat", json={"message": "hi"}).json()
    assert "Vanakkam" in hi["answer"]


def test_projects_interview_agents():
    assert len(client.get("/api/projects").json()["projects"]) == 5
    assert len(client.get("/api/interview").json()["questions"]) >= 8
    assert len(client.get("/api/agents").json()["agents"]) == 12


def test_input_validation():
    assert client.post("/api/learners", json={"name": ""}).status_code == 422
    assert client.post("/api/learners", json={
        "name": "X", "language": "klingon"}).status_code == 422
    assert client.post("/api/tutor/chat", json={"message": ""}).status_code == 422
