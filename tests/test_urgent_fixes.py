"""Urgent founder fixes: teacher greetings, real project templates,
photo OCR fallback contract, English UI, editor contrast."""
import pathlib

from fastapi.testclient import TestClient

from app.main import app
from app.services.llm_teacher import _offline_answer, ai_build_project

client = TestClient(app)
ROOT = pathlib.Path(__file__).resolve().parents[1]


def test_teacher_greetings_and_basics():
    for q in ["hi", "hello", "vanakkam", "who are you", "what is python",
              "variable na enna", "loop explain pannunga", "function na enna"]:
        r = _offline_answer(q, "shop")
        assert r["matched_concept"], q
        assert "theriyaadhu" not in r["answer"]
    unknown = _offline_answer("quantum entanglement", "shop")
    assert "variable" in unknown["answer"]  # guides, never bare don't-know


def test_project_templates_are_real_not_hello():
    cases = {"student management system": "Student", "shop billing app": "Billing",
             "todo app": "To-Do", "calculator app": "Calculator",
             "library management": "Library", "attendance tracker": "Attendance",
             "expense tracker": "Expense", "quiz game": "Quiz"}
    for prompt, word in cases.items():
        built = ai_build_project(prompt)
        assert word in built["name"], prompt
        assert len(built["files"]) >= 3
        main = next(f for f in built["files"] if f["path"] == "main.py")
        assert len(main["content"].splitlines()) >= 15
        assert "Hello" not in main["content"] or "input" in main["content"]
        for f in built["files"]:
            if f["path"].endswith(".py"):
                compile(f["content"], f["path"], "exec")


def test_understand_code_line_by_line():
    r = client.post("/api/understand/code", json={
        "code": "total = 0\nfor i in range(1, 4):\n    total += i\nprint(total)"}).json()
    assert r["ok"] and "Line 2" in r["answer"] and "loop" in r["answer"]
    bad = client.post("/api/understand/code", json={"code": "print('hi'"}).json()
    assert not bad["ok"] and "syntax error" in bad["answer"]


def test_photo_vision_unavailable_contract():
    r = client.post("/api/understand/image", json={
        "image_base64": "aGVsbG8=", "mime_type": "image/png"}).json()
    assert r["engine"] == "vision_unavailable"  # frontend then runs browser OCR


def test_ui_english_and_contrast():
    html = (ROOT / "static/index.html").read_text()
    js = (ROOT / "static/app.js").read_text()
    css = (ROOT / "static/styles.css").read_text()
    for tanglish_ui in ["pannunga", "kelunga", "Unga peru", "Pudhu project"]:
        assert tanglish_ui not in html
    assert "Tesseract" in js and "ocrPhotoInBrowser" in js
    assert "#pyodide-code" in css and "color:#eafffa !important" in css
    assert "prefers-color-scheme:dark" in css
