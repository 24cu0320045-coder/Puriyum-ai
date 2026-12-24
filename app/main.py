"""Puriyum AI standalone — oru service: API + PWA frontend.

Local run:  uvicorn app.main:app --reload --port 8000
Production: Render/Railway la render.yaml / Dockerfile use pannum.
API docs:   /docs
"""
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db, init_db
from .models import AgentActivity, Attempt, ConceptMastery, Learner
from .schemas import (CodeFeedback, DiagnosticSubmit, ExerciseCheck, LearnerCreate,
                      MasteryUpdate, PuriyalaRequest, TutorChat)
from .services import agents as agent_svc
from .services.bkt import P_PRIOR, bkt_update, difficulty_for, revision_due
from .services.curriculum import (ANALOGIES, DIAGNOSTIC, INTERVIEW_QUESTIONS, LESSONS,
                                  PROJECTS, ROADMAP, puriyala_explanation)
from .services.interpreter import line_feedback, run_code
from .services.llm_teacher import provider_status, tutor_answer

STATIC_DIR = Path(__file__).resolve().parents[1] / "static"


@asynccontextmanager
async def lifespan(_app):
    init_db()
    yield


app = FastAPI(title=settings.app_name, version=settings.version, lifespan=lifespan,
              description="Adaptive multilingual AI coding tutor — standalone PWA + API")


def _learner_or_404(db: Session, public_id: str) -> Learner:
    learner = db.query(Learner).filter_by(public_id=public_id).first()
    if not learner:
        raise HTTPException(404, "Learner illa. First onboarding pannunga.")
    return learner


def _touch_streak(db: Session, learner: Learner):
    today = date.today()
    if learner.last_active_date == today:
        return
    if learner.last_active_date == today - timedelta(days=1):
        learner.streak_days = (learner.streak_days or 0) + 1
    else:
        learner.streak_days = 1
    learner.last_active_date = today
    db.commit()


def _learner_public(learner: Learner) -> dict:
    return {"id": learner.public_id, "name": learner.name, "language": learner.language,
            "goal": learner.goal, "interest": learner.interest,
            "daily_minutes": learner.daily_minutes, "level": learner.level,
            "xp": learner.xp, "streak_days": learner.streak_days}


# ---------------- PWA static ----------------
@app.get("/", include_in_schema=False)
def home():
    return FileResponse(STATIC_DIR / "index.html")


@app.get("/manifest.json", include_in_schema=False)
def manifest():
    return FileResponse(STATIC_DIR / "manifest.json", media_type="application/manifest+json")


@app.get("/sw.js", include_in_schema=False)
def service_worker():
    return FileResponse(STATIC_DIR / "sw.js", media_type="application/javascript",
                        headers={"Service-Worker-Allowed": "/"})


app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


# ---------------- System ----------------
@app.get("/api/health")
def health():
    return {"status": "ok", "app": settings.app_name, "version": settings.version}


@app.get("/api/system/status")
def system_status():
    playable = [l["slug"] for l in LESSONS if l["status"] == "playable"]
    outline = [l["slug"] for l in LESSONS if l["status"] == "outline"]
    return {
        "implemented": [
            "Onboarding + diagnostic + personalised roadmap (30 lessons)",
            f"{len(playable)} Python basics lessons fully playable (exercise + hints)",
            "Puriyala explain-until-understood (9 styles rotate)",
            "Safe AST code practice + Error Doctor + live red/green line feedback",
            "BKT mastery + spaced repetition revision queue + adaptive difficulty",
            "Dashboard XP/streak, Learner Digital Twin (profile+mastery+mistakes)",
            "12 agents with decision log", "Projects ladder + mock interview questions",
            "AI Teacher: Gemini/OpenAI-compatible via env key, honest offline fallback",
            "Installable PWA (manifest + service worker), per-learner isolation",
            "Voice read-aloud (browser TTS, honest fallback)",
        ],
        "outline_lessons": outline,
        "roadmap_not_yet": [
            "Outline lessons ku full exercises", "Docker sandbox full Python",
            "RAG notes, screenshot doctor, Neo4j knowledge graph (space version la irukku)",
            "Login/accounts (ippo anonymous learner id)", "Payments",
        ],
        "llm": provider_status(),
    }


# ---------------- Curriculum ----------------
@app.get("/api/roadmap")
def roadmap():
    return {"stages": ROADMAP, "total_lessons": len(LESSONS)}


@app.get("/api/lessons")
def lessons():
    return {"lessons": [{"slug": l["slug"], "stage": l["stage"], "concept": l["concept"],
                         "title": l["title"], "status": l["status"]} for l in LESSONS]}


@app.get("/api/lessons/{slug}")
def lesson(slug: str, interest: str = "shop"):
    for item in LESSONS:
        if item["slug"] == slug:
            result = dict(item)
            result["analogy"] = ANALOGIES.get(item["concept"], {}).get(interest, "")
            if result.get("exercise"):
                result["exercise"] = {k: v for k, v in result["exercise"].items()
                                      if k not in ("expected_output", "simulated_input")}
            return result
    raise HTTPException(404, "Lesson illa. /api/lessons la list paarunga.")


@app.get("/api/projects")
def projects():
    return {"projects": PROJECTS}


@app.get("/api/interview")
def interview():
    return {"questions": INTERVIEW_QUESTIONS}


@app.get("/api/agents")
def agents():
    return {"agents": agent_svc.AGENTS}


# ---------------- Learner ----------------
@app.post("/api/learners", status_code=201)
def create_learner(payload: LearnerCreate, db: Session = Depends(get_db)):
    learner = Learner(**payload.model_dump(), last_active_date=date.today(), streak_days=1)
    db.add(learner)
    db.commit()
    db.refresh(learner)
    agent_svc.log_activity(db, learner.id, "Planner Agent", "onboarding",
                           f"{learner.name}, interest={learner.interest}, daily={learner.daily_minutes}min")
    return _learner_public(learner)


@app.get("/api/learners/{learner_id}")
def get_learner(learner_id: str, db: Session = Depends(get_db)):
    return _learner_public(_learner_or_404(db, learner_id))


@app.get("/api/diagnostic")
def diagnostic_questions():
    return {"questions": [{k: v for k, v in q.items() if k != "answer"} for q in DIAGNOSTIC],
            "note_tanglish": "Theriyaadhu na 'Theriyaadhu' select pannunga. Idhu starting point "
                             "kandupidikka dhaan, mark illa."}


def _get_or_create_mastery(db: Session, learner_id: int, concept: str) -> ConceptMastery:
    row = db.query(ConceptMastery).filter_by(learner_id=learner_id, concept=concept).first()
    if not row:
        row = ConceptMastery(learner_id=learner_id, concept=concept, p_known=P_PRIOR)
        db.add(row)
        db.flush()
    return row


def _apply_mastery(db: Session, learner_id: int, concept: str, correct: bool,
                   hints_used: int) -> dict:
    row = _get_or_create_mastery(db, learner_id, concept)
    before = row.p_known
    row.p_known = bkt_update(row.p_known, correct, hints_used)
    row.attempts += 1
    row.correct += int(correct)
    row.last_practised_at = datetime.now(timezone.utc)
    row.next_revision_at = revision_due(row.p_known)
    db.commit()
    return {"concept": concept, "p_known_before": before, "p_known": row.p_known,
            "mastery_percent": round(row.p_known * 100),
            "next_difficulty": difficulty_for(row.p_known),
            "next_revision_at": row.next_revision_at.isoformat()}


@app.post("/api/learners/{learner_id}/diagnostic")
def submit_diagnostic(learner_id: str, payload: DiagnosticSubmit, db: Session = Depends(get_db)):
    learner = _learner_or_404(db, learner_id)
    correct, concept_results = 0, {}
    for q in DIAGNOSTIC:
        is_correct = payload.answers.get(q["id"], -1) == q["answer"]
        correct += int(is_correct)
        concept_results[q["concept"]] = is_correct
        mastery = _get_or_create_mastery(db, learner.id, q["concept"])
        mastery.p_known = bkt_update(mastery.p_known, is_correct)
        mastery.attempts += 1
        mastery.correct += int(is_correct)
        mastery.next_revision_at = revision_due(mastery.p_known)
    learner.level = "zero" if correct <= 1 else "beginner" if correct <= 3 else "intermediate"
    db.commit()
    _touch_streak(db, learner)
    agent_svc.log_activity(db, learner.id, "Diagnostic Agent", "diagnostic",
                           f"score {correct}/{len(DIAGNOSTIC)}, level={learner.level}")
    start = LESSONS[0]["slug"] if learner.level == "zero" else LESSONS[1]["slug"]
    return {"score": correct, "total": len(DIAGNOSTIC), "level": learner.level,
            "concept_results": concept_results, "start_lesson": start,
            "message_tanglish": f"Unga level: {learner.level}. Bayapada venaam, step by step polam."}


@app.get("/api/learners/{learner_id}/dashboard")
def dashboard(learner_id: str, db: Session = Depends(get_db)):
    learner = _learner_or_404(db, learner_id)
    _touch_streak(db, learner)
    mastery = db.query(ConceptMastery).filter_by(learner_id=learner.id).all()
    mistakes = (db.query(Attempt).filter_by(learner_id=learner.id, correct=False)
                .order_by(Attempt.id.desc()).limit(50).all())
    error_counts: dict[str, int] = {}
    for m in mistakes:
        if m.error_type:
            error_counts[m.error_type] = error_counts.get(m.error_type, 0) + 1
    now = datetime.now(timezone.utc)
    revision_queue = []
    for m in mastery:
        due = m.next_revision_at
        if due is not None and due.tzinfo is None:
            due = due.replace(tzinfo=timezone.utc)
        if due is not None and due <= now + timedelta(days=1):
            lesson_slug = next((l["slug"] for l in LESSONS if l["concept"] == m.concept), None)
            revision_queue.append({"concept": m.concept, "lesson_slug": lesson_slug,
                                   "mastery_percent": round(m.p_known * 100),
                                   "due_at": due.isoformat()})
    attempts_total = db.query(Attempt).filter_by(learner_id=learner.id).count()
    correct_total = db.query(Attempt).filter_by(learner_id=learner.id, correct=True).count()
    return {
        "learner": _learner_public(learner),
        "mastery": [{"concept": m.concept, "mastery_percent": round(m.p_known * 100),
                     "attempts": m.attempts, "correct": m.correct,
                     "next_difficulty": difficulty_for(m.p_known),
                     "next_revision_at": m.next_revision_at.isoformat() if m.next_revision_at else None}
                    for m in mastery],
        "revision_queue": revision_queue,
        "frequent_mistakes": error_counts,
        "attempts_total": attempts_total, "correct_total": correct_total,
        "today_plan_tanglish": (f"Innaiku {learner.daily_minutes} minutes: 1 lesson + "
                                f"{len(revision_queue)} revision + 1 chinna exercise."),
        "digital_twin_note": "Twin = profile + mastery + mistakes + streak. Full twin roadmap.",
    }


@app.get("/api/learners/{learner_id}/activity")
def learner_activity(learner_id: str, limit: int = 50, db: Session = Depends(get_db)):
    learner = _learner_or_404(db, learner_id)
    rows = (db.query(AgentActivity).filter_by(learner_id=learner.id)
            .order_by(AgentActivity.id.desc()).limit(min(limit, 200)).all())
    return {"activity": [{"agent": r.agent, "action": r.action, "detail": r.detail,
                          "created_at": r.created_at.isoformat() if r.created_at else None}
                         for r in rows]}


# ---------------- Learning actions ----------------
@app.post("/api/puriyala")
def puriyala(payload: PuriyalaRequest, db: Session = Depends(get_db)):
    target = next((l for l in LESSONS if l["slug"] == payload.lesson_slug), None)
    if not target:
        raise HTTPException(404, "Lesson illa.")
    explanation, style, more = puriyala_explanation(target, payload.attempt, payload.interest)
    if payload.learner_id:
        learner = db.query(Learner).filter_by(public_id=payload.learner_id).first()
        if learner:
            agent_svc.log_activity(db, learner.id, "Teacher Agent", "puriyala",
                                   f"{payload.lesson_slug} style={style}")
    return {"lesson_slug": payload.lesson_slug, "attempt": payload.attempt, "style": style,
            "explanation_tanglish": explanation, "more_alternatives_available": more}


@app.post("/api/code/feedback")
def code_feedback(payload: CodeFeedback):
    return line_feedback(payload.code)


@app.post("/api/exercises/check")
def check_exercise(payload: ExerciseCheck, db: Session = Depends(get_db)):
    target = next((l for l in LESSONS if l["slug"] == payload.lesson_slug), None)
    if not target:
        raise HTTPException(404, "Lesson illa.")
    if not target.get("exercise"):
        raise HTTPException(400, "Indha lesson outline dhaan, exercise innum illa.")
    exercise = target["exercise"]
    result = run_code(payload.code, exercise.get("simulated_input"))
    if not result["ok"]:
        correct = False
    elif exercise.get("check") == "any_text_print":
        correct = bool(result["output"].strip())
    else:
        correct = result["output"].strip() == str(exercise.get("expected_output", "")).strip()

    learner = None
    if payload.learner_id:
        learner = db.query(Learner).filter_by(public_id=payload.learner_id).first()
    db.add(Attempt(learner_id=learner.id if learner else None, lesson_slug=payload.lesson_slug,
                   concept=target["concept"], code=payload.code, correct=correct,
                   hints_used=payload.hints_used, error_type=result["error_type"]))
    db.commit()

    mastery_info = None
    if learner:
        _touch_streak(db, learner)
        mastery_info = _apply_mastery(db, learner.id, target["concept"], correct, payload.hints_used)
        if correct:
            learner.xp += 10
            db.commit()
        agent_svc.log_activity(
            db, learner.id,
            "Error Doctor Agent" if not result["ok"] else "Practice Coach Agent",
            "exercise_check", f"{payload.lesson_slug} correct={correct}")
    return {"correct": correct, "output": result["output"],
            "error_type": result["error_type"], "error_line": result["error_line"],
            "error_tanglish": result["error_tanglish"],
            "feedback_tanglish": ("Super! Correct. +10 XP. Adutha lesson polam." if correct else
                                  result["error_tanglish"] or
                                  "Output expected maadhiri illa. Hint paathu marubadiyum try pannunga."),
            "hints": target["hints"], "mastery": mastery_info,
            "xp": learner.xp if learner else None}


@app.post("/api/mastery/update")
def mastery_update(payload: MasteryUpdate, db: Session = Depends(get_db)):
    learner = _learner_or_404(db, payload.learner_id)
    info = _apply_mastery(db, learner.id, payload.concept, payload.correct, payload.hints_used)
    agent_svc.log_activity(db, learner.id, "Practice Coach Agent", "bkt_update",
                           f"{payload.concept} p_known={info['p_known']}")
    return info


@app.post("/api/tutor/chat")
def tutor_chat(payload: TutorChat, db: Session = Depends(get_db)):
    learner_context = ""
    learner = None
    if payload.learner_id:
        learner = db.query(Learner).filter_by(public_id=payload.learner_id).first()
        if learner:
            weak = (db.query(ConceptMastery).filter_by(learner_id=learner.id)
                    .order_by(ConceptMastery.p_known).limit(3).all())
            learner_context = (f"name={learner.name}, level={learner.level}, "
                               f"daily_minutes={learner.daily_minutes}, weak concepts="
                               + ",".join(m.concept for m in weak))
    result = tutor_answer(payload.message, payload.interest, payload.language,
                          payload.history, learner_context)
    if learner:
        _touch_streak(db, learner)
        agent_svc.log_activity(db, learner.id, "Teacher Agent", "chat",
                               f"engine={result['engine']}")
    return result
