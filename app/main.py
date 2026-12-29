"""Puriyum AI standalone — oru service: API + PWA frontend.

Local run:  uvicorn app.main:app --reload --port 8000
Production: Render/Railway la render.yaml / Dockerfile use pannum.
API docs:   /docs
"""
from contextlib import asynccontextmanager
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db, init_db
from .models import (AgentActivity, Attempt, BuildFile, BuildProject, ConceptMastery,
                     Conversation, Learner, Message, QuestionExposure, User)
from .schemas import (AuthLogin, AuthRegister, CodeFeedback, DiagnosticSubmit, ExerciseCheck,
                      AssessmentGenerate, AssessmentSubmit, LearnerCreate, UnderstandCode, UnderstandImage, MasteryUpdate, PuriyalaRequest, TutorChat,
                      AccountDelete, AgentRun, AIBuild, CodeTrace, FileUpsert, LessonProjectEval, NotesSearch,
                      PhoneAuth, ProjectCreate, ProjectRename, SimulationSubmit)
from .services import agents as agent_svc
from .services.bkt import P_PRIOR, bkt_update, difficulty_for, revision_due
from .services.curriculum import (ANALOGIES, DIAGNOSTIC, INTERVIEW_QUESTIONS, LESSONS,
                                  PROJECTS, ROADMAP, puriyala_explanation)
from .services.interpreter import line_feedback, run_code
from .services.auth import create_token, decode_token, hash_password, verify_password
from .services.llm_teacher import ai_build_project, provider_status, tutor_answer, vision_answer
from .services.questions import QUESTIONS, pick_question

STATIC_DIR = Path(__file__).resolve().parents[1] / "static"


@asynccontextmanager
async def lifespan(_app):
    init_db()
    yield


if settings.sentry_dsn:  # optional; DSN illana no-op
    try:
        import sentry_sdk
        sentry_sdk.init(dsn=settings.sentry_dsn, traces_sample_rate=0.1)
    except ImportError:
        pass

from fastapi.middleware.gzip import GZipMiddleware
app = FastAPI(title=settings.app_name, version=settings.version, lifespan=lifespan,
              description="Adaptive multilingual AI coding tutor — standalone PWA + API")
app.add_middleware(GZipMiddleware, minimum_size=800)
# CORS: same-origin PWA mattum — CORSMiddleware add pannala, adhu dhaan locked default.


@app.middleware("http")
async def security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "same-origin"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(self), geolocation=()"
    if request.url.path.startswith("/static/"):
        response.headers["Cache-Control"] = "public, max-age=86400"
    elif request.url.path in ("/", "/sw.js", "/manifest.json"):
        response.headers["Cache-Control"] = "no-cache"
    if request.url.scheme == "https":
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response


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
            f"{len(playable)} lessons fully playable (exercise + hints)",
            "Puriyala explain-until-understood (9 styles rotate)",
            "Safe AST code practice + Error Doctor + live red/green line feedback",
            "BKT mastery + spaced repetition revision queue + adaptive difficulty",
            "Dashboard XP/streak, Learner Digital Twin (profile+mastery+mistakes)",
            "12 agents with decision log", "Projects ladder + mock interview questions",
            "AI Teacher: Gemini/OpenAI-compatible via env key, honest offline fallback",
            "Installable PWA (manifest + service worker), per-learner isolation",
            "Voice read-aloud (browser TTS, honest fallback)",
            "Release 1: email+password accounts (JWT), learner claim, chat history",
            "LLM provider abstraction (Gemini/OpenAI-compatible/offline fallback)",
            "Release 2: dynamic question engine (exposure tracking, adaptive difficulty)",
            "Release 2: voice-ask (browser STT, honest fallback) + Mermaid diagrams",
            "Release 3: photo/code understanding (Gemini Vision, free OCR alternative)",
            "Release 3: Pyodide in-browser real Python (free Docker-sandbox alternative)",
            "Renamed: Friendly Python (formerly Puriyum AI)",
            "Release 4: Build Studio (Monaco editor, projects/files, AI build, ZIP export)",
            "Release 5: agent orchestrator (planner/developer/tester/debugger/reviewer, budget/cancel)",
            "Release 6: lesson->project guided builder + evaluation",
            "Release 7: professional simulator (bug/client tasks, XP)",
            "Release 8: portfolio + resume bullets + skill gaps",
            "30/30 lessons playable (web/SQL/Git/Docker = labelled Python simulation practice)",
            "Visual code trace, notes search (keyword RAG), lesson search + progress",
            "Play Store prep: privacy/terms pages, account+data deletion",
        ],
        "outline_lessons": outline,
        "roadmap_not_yet": [
            "Docker sandbox full Python (Pyodide browser la irukku)",
            "RAG notes, screenshot doctor, Neo4j knowledge graph (space version la irukku)",
            "Payments", "Professional Mode simulator (blueprint roadmap)", "Play Store publish (Play Console account + closed testing pending)",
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
        conv = None
        if payload.conversation_id:
            conv = db.query(Conversation).filter_by(
                public_id=payload.conversation_id, learner_id=learner.id).first()
        if not conv:
            conv = Conversation(learner_id=learner.id, user_id=learner.user_id,
                                title=payload.message[:80])
            db.add(conv)
            db.flush()
        conv.updated_at = datetime.now(timezone.utc)
        if learner.user_id:
            conv.user_id = learner.user_id
        db.add(Message(conversation_id=conv.id, role="user", text=payload.message))
        db.add(Message(conversation_id=conv.id, role="assistant",
                       text=result["answer"], engine=result["engine"]))
        db.commit()
        result["conversation_id"] = conv.public_id
    return result


# ---------------- Release 1: Auth + chat history ----------------
import time as _time
_auth_attempts: dict[str, list[float]] = {}


def _rate_limit_auth(request: Request, email: str):
    key = f"{request.client.host if request.client else '?'}:{email.lower()}"
    now = _time.time()
    hits = [t for t in _auth_attempts.get(key, []) if now - t < 600]
    if len(hits) >= 10:
        raise HTTPException(429, "Romba attempts. 10 minutes kalichu try pannunga.")
    hits.append(now)
    _auth_attempts[key] = hits


def _current_user(db: Session, authorization: str | None) -> User | None:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    data = decode_token(authorization[7:].strip())
    if not data:
        return None
    return db.query(User).filter_by(id=int(data["sub"])).first()


def _claim_learner(db: Session, user: User, learner_public_id: str | None):
    """Anonymous progress account oda link. Vera user claim pannirundha 409."""
    if not learner_public_id:
        return db.query(Learner).filter_by(user_id=user.id).first()
    learner = db.query(Learner).filter_by(public_id=learner_public_id).first()
    if not learner:
        raise HTTPException(404, "Learner illa.")
    if learner.user_id and learner.user_id != user.id:
        raise HTTPException(409, "Indha progress vera account oda link aayirukku.")
    learner.user_id = user.id
    db.commit()
    return learner


def _auth_response(db: Session, user: User, learner) -> dict:
    return {"token": create_token(user.id, user.email),
            "user": {"id": user.id, "email": user.email, "display_name": user.display_name},
            "learner": _learner_public(learner) if learner else None}


@app.post("/api/auth/register", status_code=201)
def auth_register(payload: AuthRegister, request: Request, db: Session = Depends(get_db)):
    _rate_limit_auth(request, payload.email)
    email = payload.email.strip().lower()
    if db.query(User).filter_by(email=email).first():
        raise HTTPException(409, "Indha email already register aayirukku. Login pannunga.")
    user = User(email=email, password_hash=hash_password(payload.password),
                display_name=payload.display_name.strip())
    db.add(user)
    db.commit()
    db.refresh(user)
    learner = _claim_learner(db, user, payload.learner_id)
    return _auth_response(db, user, learner)


@app.post("/api/auth/login")
def auth_login(payload: AuthLogin, request: Request, db: Session = Depends(get_db)):
    _rate_limit_auth(request, payload.email)
    user = db.query(User).filter_by(email=payload.email.strip().lower()).first()
    if not user or not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Email illa password thappu.")
    user.last_login_at = datetime.now(timezone.utc)
    db.commit()
    learner = _claim_learner(db, user, payload.learner_id)
    return _auth_response(db, user, learner)


@app.get("/api/me")
def me(authorization: str | None = Header(default=None), db: Session = Depends(get_db)):
    user = _current_user(db, authorization)
    if not user:
        raise HTTPException(401, "Login pannunga.")
    learner = db.query(Learner).filter_by(user_id=user.id).first()
    return {"user": {"id": user.id, "email": user.email, "display_name": user.display_name},
            "learner": _learner_public(learner) if learner else None}


@app.post("/api/auth/logout")
def auth_logout():
    # JWT stateless: client token delete pannum. Server la session illa.
    return {"ok": True, "note_tanglish": "Logout aayiduchu. Token phone la irundhu delete aagum."}


@app.get("/api/conversations")
def list_conversations(learner_id: str | None = None,
                       authorization: str | None = Header(default=None),
                       db: Session = Depends(get_db)):
    user = _current_user(db, authorization)
    learner = db.query(Learner).filter_by(public_id=learner_id).first() if learner_id else None
    if not user and not learner:
        raise HTTPException(401, "Login illa learner id venum.")
    query = db.query(Conversation)
    if user:
        query = query.filter((Conversation.user_id == user.id) |
                             (Conversation.learner_id == (learner.id if learner else -1)))
    else:
        query = query.filter_by(learner_id=learner.id)
    rows = query.order_by(Conversation.updated_at.desc()).limit(50).all()
    return {"conversations": [{"id": r.public_id, "title": r.title,
                               "updated_at": r.updated_at.isoformat() if r.updated_at else None}
                              for r in rows]}


@app.get("/api/conversations/{conversation_id}")
def get_conversation(conversation_id: str, learner_id: str | None = None,
                     authorization: str | None = Header(default=None),
                     db: Session = Depends(get_db)):
    user = _current_user(db, authorization)
    learner = db.query(Learner).filter_by(public_id=learner_id).first() if learner_id else None
    conv = db.query(Conversation).filter_by(public_id=conversation_id).first()
    if not conv:
        raise HTTPException(404, "Conversation illa.")
    owns = (user and conv.user_id == user.id) or (learner and conv.learner_id == learner.id)
    if not owns:
        raise HTTPException(403, "Indha chat unga account ku illa.")
    msgs = db.query(Message).filter_by(conversation_id=conv.id).order_by(Message.id).all()
    return {"id": conv.public_id, "title": conv.title,
            "messages": [{"role": m.role, "text": m.text, "engine": m.engine} for m in msgs]}


# ---------------- Release 2: Dynamic questions ----------------
@app.post("/api/assessments/generate")
def assessment_generate(payload: AssessmentGenerate, db: Session = Depends(get_db)):
    learner = _learner_or_404(db, payload.learner_id)
    seen = {r.question_id for r in db.query(QuestionExposure)
            .filter_by(learner_id=learner.id).all()}
    mastery_row = db.query(ConceptMastery).filter_by(
        learner_id=learner.id, concept=payload.concept).first()
    mastery = mastery_row.p_known if mastery_row else P_PRIOR
    question, order = pick_question(payload.concept, mastery, seen,
                                    f"{learner.public_id}:{len(seen)}")
    db.add(QuestionExposure(learner_id=learner.id, question_id=question["id"],
                            concept=question["concept"]))
    db.commit()
    return {"question_id": question["id"], "concept": question["concept"],
            "difficulty": question["difficulty"], "question": question["question"],
            "options": [question["options"][i] for i in order], "order": order}


@app.post("/api/assessments/submit")
def assessment_submit(payload: AssessmentSubmit, db: Session = Depends(get_db)):
    learner = _learner_or_404(db, payload.learner_id)
    question = next((q for q in QUESTIONS if q["id"] == payload.question_id), None)
    if not question or payload.selected >= len(payload.order):
        raise HTTPException(404, "Question illa.")
    correct = payload.order[payload.selected] == question["answer"]
    row = (db.query(QuestionExposure)
           .filter_by(learner_id=learner.id, question_id=question["id"])
           .order_by(QuestionExposure.id.desc()).first())
    if row:
        row.correct = correct
        db.commit()
    mastery = _apply_mastery(db, learner.id, question["concept"], correct, 0)
    if correct:
        learner.xp += 5
        db.commit()
    import math as _math
    p = min(max(mastery["p_known"], 0.02), 0.98)
    theta = round(_math.log(p / (1 - p)), 2)  # IRT ability estimate (logit)
    return {"correct": correct, "explain_tanglish": question["explain_tanglish"],
            "mastery": mastery, "xp": learner.xp,
            "irt": {"ability_theta": theta, "difficulty": question["difficulty"],
                    "note": "Theta adhigam na ability adhigam; difficulty mastery vachu adapt aagum."}}


# ---------------- Release 3: Visual understanding ----------------
@app.post("/api/understand/image")
def understand_image(payload: UnderstandImage):
    import base64 as _b64
    try:
        raw = _b64.b64decode(payload.image_base64, validate=True)
    except Exception:
        raise HTTPException(422, "That image could not be read. Please upload it again.")
    if len(raw) > 4_500_000:
        raise HTTPException(413, "Photo is too large (keep it under 4.5 MB).")
    return vision_answer(payload.image_base64, payload.mime_type,
                         payload.question, payload.language)


@app.post("/api/understand/code")
def understand_code(payload: UnderstandCode, db: Session = Depends(get_db)):
    """Explain code line by line. Deterministic AST explanation in Tanglish
    (works offline / after OCR); Gemini answer is used when it connects."""
    import ast as _ast
    code = payload.code.strip()
    # OCR cleanup: smart quotes / stray characters from photo reading.
    code = (code.replace("\u201c", '"').replace("\u201d", '"')
                .replace("\u2018", "'").replace("\u2019", "'"))
    try:
        tree = _ast.parse(code)
    except SyntaxError as e:
        return {"ok": False, "structure": [], "code": code,
                "answer": (f"Line {e.lineno} la syntax error: {e.msg}.\n"
                           "Photo la irundhu padichirundha, andha line la oru character "
                           "thappa padichirukalam — code-a check panni confirm pannunga. "
                           "Spelling, quotes, brackets, indentation paakunga."),
                "engine": "ast", "label_tanglish": "Code check (offline)."}
    structure, explanations = [], []
    lines = code.splitlines()
    def describe(node):
        if isinstance(node, _ast.FunctionDef):
            return f"function {node.name}() define pannudhu — koopta dhaan run aagum"
        if isinstance(node, _ast.ClassDef):
            return f"class {node.name} — oru blueprint create pannudhu"
        if isinstance(node, _ast.For):
            return "for loop — ovvoru value kum ulla code repeat aagum"
        if isinstance(node, _ast.While):
            return "while loop — condition true irukkura varaikkum repeat aagum"
        if isinstance(node, _ast.If):
            return "if condition — true na ulla code, illana else code"
        if isinstance(node, _ast.Assign):
            names = ", ".join(t.id for t in node.targets if isinstance(t, _ast.Name))
            return f"{names or 'variable'} box la value save pannudhu"
        if isinstance(node, _ast.AugAssign):
            return "irukkura value oda add/change panni marubadiyum save pannudhu"
        if isinstance(node, _ast.Return):
            return "function la irundhu answer veliya anuppudhu"
        if isinstance(node, _ast.Import) or isinstance(node, _ast.ImportFrom):
            return "vera library/module oda velaya kondu varudhu"
        if isinstance(node, _ast.Expr) and isinstance(node.value, _ast.Call):
            func = node.value.func
            name = func.id if isinstance(func, _ast.Name) else getattr(func, "attr", "function")
            if name == "print":
                return "print() — screen la output kaattudhu"
            return f"{name}() function call pannudhu"
        if isinstance(node, _ast.Try):
            return "try block — error vandhaalum crash aagaama handle pannum"
        return None
    for node in _ast.walk(tree):
        text = describe(node)
        if text and hasattr(node, "lineno"):
            structure.append(f"line {node.lineno}: {text}")
    for i, line in enumerate(lines, 1):
        if not line.strip():
            continue
        match = next((x for x in structure if x.startswith(f"line {i}:")), None)
        explanations.append(f"Line {i}: {line.strip()}"
                            + (f"\n  → {match.split(': ', 1)[1]}" if match else ""))
    answer = ("Code line by line:\n" + "\n".join(explanations)
              + "\n\nPractice: oru value maathi run panni paarunga, output eppadi maarudhu nu check pannunga.")
    result = {"ok": True, "structure": structure, "code": code, "answer": answer,
              "engine": "ast", "label_tanglish": "Line-by-line code explanation (offline, verified from the code structure)."}
    return result


# ---------------- Release 4: Build Studio ----------------
def _project_owned(db: Session, project_id: str, learner_id: str) -> BuildProject:
    learner = _learner_or_404(db, learner_id)
    project = db.query(BuildProject).filter_by(public_id=project_id).first()
    if not project:
        raise HTTPException(404, "Project illa.")
    if project.learner_id != learner.id:
        raise HTTPException(403, "Indha project unga account ku illa.")
    return project


def _project_public(db: Session, project: BuildProject, with_files=False) -> dict:
    files = db.query(BuildFile).filter_by(project_id=project.id).order_by(BuildFile.path).all()
    data = {"id": project.public_id, "name": project.name, "description": project.description,
            "file_count": len(files),
            "updated_at": project.updated_at.isoformat() if project.updated_at else None}
    if with_files:
        data["files"] = [{"path": f.path, "content": f.content} for f in files]
    return data


@app.get("/api/build/projects")
def build_list(learner_id: str, db: Session = Depends(get_db)):
    learner = _learner_or_404(db, learner_id)
    rows = (db.query(BuildProject).filter_by(learner_id=learner.id)
            .order_by(BuildProject.updated_at.desc()).all())
    return {"projects": [_project_public(db, r) for r in rows]}


@app.post("/api/build/projects", status_code=201)
def build_create(payload: ProjectCreate, db: Session = Depends(get_db)):
    learner = _learner_or_404(db, payload.learner_id)
    project = BuildProject(learner_id=learner.id, name=payload.name.strip(),
                           description=payload.description.strip())
    db.add(project); db.flush()
    db.add(BuildFile(project_id=project.id, path="main.py",
                     content='# Unga project inga start pannunga\nprint("Vanakkam!")\n'))
    db.add(BuildFile(project_id=project.id, path="README.md",
                     content=f"# {payload.name.strip()}\n\nRun: `python main.py`\n"))
    db.commit(); db.refresh(project)
    agent_svc.log_activity(db, learner.id, "Developer Agent", "project_create", project.name)
    return _project_public(db, project, with_files=True)


@app.get("/api/build/projects/{project_id}")
def build_get(project_id: str, learner_id: str, db: Session = Depends(get_db)):
    return _project_public(db, _project_owned(db, project_id, learner_id), with_files=True)


@app.put("/api/build/projects/{project_id}")
def build_rename(project_id: str, payload: ProjectRename, db: Session = Depends(get_db)):
    project = _project_owned(db, project_id, payload.learner_id)
    project.name = payload.name.strip(); project.description = payload.description.strip()
    project.updated_at = datetime.now(timezone.utc); db.commit()
    return _project_public(db, project, with_files=True)


@app.delete("/api/build/projects/{project_id}")
def build_delete(project_id: str, learner_id: str, db: Session = Depends(get_db)):
    project = _project_owned(db, project_id, learner_id)
    db.query(BuildFile).filter_by(project_id=project.id).delete()
    db.delete(project); db.commit()
    return {"ok": True, "note_tanglish": "Project delete aayiduchu."}


@app.put("/api/build/projects/{project_id}/files")
def build_file_upsert(project_id: str, payload: FileUpsert, db: Session = Depends(get_db)):
    project = _project_owned(db, project_id, payload.learner_id)
    path = payload.path.strip().lstrip("/")
    if ".." in path or not path.endswith((".py", ".md", ".txt", ".json", ".csv")):
        raise HTTPException(422, "File peru .py/.md/.txt/.json/.csv la mudiyanum, .. use pannaadhinga.")
    row = db.query(BuildFile).filter_by(project_id=project.id, path=path).first()
    if row:
        row.content = payload.content; row.updated_at = datetime.now(timezone.utc)
    else:
        if db.query(BuildFile).filter_by(project_id=project.id).count() >= 30:
            raise HTTPException(400, "Oru project la max 30 files.")
        db.add(BuildFile(project_id=project.id, path=path, content=payload.content))
    project.updated_at = datetime.now(timezone.utc); db.commit()
    return _project_public(db, project, with_files=True)


@app.delete("/api/build/projects/{project_id}/files")
def build_file_delete(project_id: str, learner_id: str, path: str, db: Session = Depends(get_db)):
    project = _project_owned(db, project_id, learner_id)
    row = db.query(BuildFile).filter_by(project_id=project.id, path=path).first()
    if not row:
        raise HTTPException(404, "File illa.")
    db.delete(row); db.commit()
    return _project_public(db, project, with_files=True)


@app.get("/api/build/projects/{project_id}/export")
def build_export(project_id: str, learner_id: str, db: Session = Depends(get_db)):
    import io as _io, zipfile as _zip
    from fastapi.responses import Response as _Response
    project = _project_owned(db, project_id, learner_id)
    files = db.query(BuildFile).filter_by(project_id=project.id).all()
    buf = _io.BytesIO()
    with _zip.ZipFile(buf, "w", _zip.ZIP_DEFLATED) as z:
        for f in files:
            z.writestr(f.path, f.content)
        if not any(f.path == "README.md" for f in files):
            z.writestr("README.md", f"# {project.name}\n\n{project.description}\n\nRun: `python main.py`\n")
    safe = "".join(c if c.isalnum() or c in "-_" else "-" for c in project.name)[:60] or "project"
    return _Response(buf.getvalue(), media_type="application/zip",
                     headers={"Content-Disposition": f'attachment; filename="{safe}.zip"'})


@app.post("/api/build/ai", status_code=201)
def build_ai(payload: AIBuild, db: Session = Depends(get_db)):
    learner = _learner_or_404(db, payload.learner_id)
    result = ai_build_project(payload.prompt, payload.language)
    project = BuildProject(learner_id=learner.id, name=result["name"],
                           description=result["description"])
    db.add(project); db.flush()
    for f in result["files"]:
        db.add(BuildFile(project_id=project.id, path=f["path"], content=f["content"]))
    if result.get("readme") and not any(f["path"] == "README.md" for f in result["files"]):
        db.add(BuildFile(project_id=project.id, path="README.md", content=result["readme"]))
    db.commit(); db.refresh(project)
    agent_svc.log_activity(db, learner.id, "Developer Agent", "ai_build",
                           f"{project.name} engine={result['engine']}")
    data = _project_public(db, project, with_files=True)
    data["engine"] = result["engine"]; data["label_tanglish"] = result["label_tanglish"]
    return data


# ---------------- Play Store prep: privacy / terms / deletion ----------------
_LEGAL = """<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{title} — Friendly Python</title>
<style>body{{font-family:system-ui,sans-serif;max-width:720px;margin:24px auto;padding:0 16px;line-height:1.6;color:#123}}</style>
</head><body><h1>{title}</h1><p><em>Friendly Python (formerly Puriyum AI) · Last updated: 25 December 2026</em></p>
{body}<p><a href="/">← Back to app</a></p></body></html>"""


@app.get("/privacy", include_in_schema=False)
def privacy():
    from fastapi.responses import HTMLResponse
    body = """<h2>What we collect</h2><ul>
<li><strong>Account (optional):</strong> email address and a securely hashed password (never stored in plain text).</li>
<li><strong>Learning data:</strong> name you enter, language/interest preferences, lesson progress, XP, mastery, exercise code you submit, chat messages with the AI Teacher, and projects/files you create in Build Studio.</li>
<li><strong>Photos:</strong> if you use Code Photo Explain, the image is sent to Google Gemini for analysis and is not stored by us.</li></ul>
<h2>How we use it</h2><p>Only to run the tutor: personalise lessons, save progress, answer questions, and improve reliability. We do not sell personal data and we show no ads.</p>
<h2>Third parties</h2><p>Google Gemini API processes AI Teacher/chat/photo requests. Hosting is on Render; the database is PostgreSQL. Their privacy policies also apply.</p>
<h2>Your choices</h2><p>You can use the app without an account. If you created an account, you can delete your account and all linked learning data anytime in the app: More → Account → Delete account. Deletion is permanent.</p>
<h2>Children</h2><p>The app is for learners of all ages; children should use it with a parent/guardian's guidance.</p>
<h2>Contact</h2><p>Developer: Mohamed Ismail P. Contact via the app developer email listed on the store page.</p>"""
    return HTMLResponse(_LEGAL.format(title="Privacy Policy", body=body))


@app.get("/terms", include_in_schema=False)
def terms():
    from fastapi.responses import HTMLResponse
    body = """<h2>Using Friendly Python</h2><p>Friendly Python is a learning tool. AI answers can be wrong — verify important code before using it in production. Lessons and generated projects are for your learning and personal projects.</p>
<h2>Your content</h2><p>Code and projects you create belong to you. Do not upload content you do not have rights to, or harmful/illegal content.</p>
<h2>Accounts</h2><p>Keep your password safe. You may delete your account anytime in the app.</p>
<h2>Availability</h2><p>The free service may pause or change features. We try to keep your progress safe but cannot guarantee uninterrupted service.</p>
<h2>Liability</h2><p>The app is provided "as is" for education, without warranties.</p>"""
    return HTMLResponse(_LEGAL.format(title="Terms of Service", body=body))


@app.delete("/api/me")
def delete_me(payload: AccountDelete, authorization: str | None = Header(default=None),
              db: Session = Depends(get_db)):
    """Play Store requirement: account + linked data permanent deletion."""
    user = _current_user(db, authorization)
    if not user:
        raise HTTPException(401, "Login pannunga.")
    if not verify_password(payload.password, user.password_hash):
        raise HTTPException(401, "Password thappu. Delete pannala.")
    learners = db.query(Learner).filter_by(user_id=user.id).all()
    for learner in learners:
        for project in db.query(BuildProject).filter_by(learner_id=learner.id).all():
            db.query(BuildFile).filter_by(project_id=project.id).delete()
            db.delete(project)
        for conv in db.query(Conversation).filter_by(learner_id=learner.id).all():
            db.query(Message).filter_by(conversation_id=conv.id).delete()
            db.delete(conv)
        db.query(ConceptMastery).filter_by(learner_id=learner.id).delete()
        db.query(Attempt).filter_by(learner_id=learner.id).delete()
        db.query(AgentActivity).filter_by(learner_id=learner.id).delete()
        db.query(QuestionExposure).filter_by(learner_id=learner.id).delete()
        db.delete(learner)
    for conv in db.query(Conversation).filter_by(user_id=user.id).all():
        db.query(Message).filter_by(conversation_id=conv.id).delete()
        db.delete(conv)
    db.delete(user); db.commit()
    return {"ok": True, "note_tanglish": "Account + ella data-vum permanent-aa delete aayiduchu."}


# ---------------- Mobile OTP (Firebase Phone Auth) ----------------
@app.get("/api/config")
def app_config():
    from .services.firebase_auth import public_config
    return {"firebase": public_config(),
            "otp_note_tanglish": ("Mobile OTP ready." if public_config()["configured"]
                                  else "Mobile OTP setup pending — email login use pannunga.")}


@app.post("/api/auth/phone")
def auth_phone(payload: PhoneAuth, request: Request, db: Session = Depends(get_db)):
    from .services.firebase_auth import configured, verify_id_token
    if not configured():
        raise HTTPException(503, "Mobile OTP setup innum mudiyala. Email login use pannunga.")
    _rate_limit_auth(request, "phone-otp")
    try:
        claims = verify_id_token(payload.id_token)
    except Exception:
        raise HTTPException(401, "OTP verify aagala. Marubadiyum try pannunga.")
    phone = claims["phone_number"]
    user = db.query(User).filter_by(phone=phone).first()
    if not user:
        # Phone-only account: email placeholder internal, password random unusable.
        import secrets as _secrets
        user = User(email=f"phone{phone.replace('+', '')}@phone.friendlypython.local",
                    password_hash=hash_password(_secrets.token_hex(32)),
                    display_name="", phone=phone)
        db.add(user); db.commit(); db.refresh(user)
    user.last_login_at = datetime.now(timezone.utc); db.commit()
    learner = _claim_learner(db, user, payload.learner_id)
    data = _auth_response(db, user, learner)
    data["user"]["phone"] = phone
    return data


@app.get("/.well-known/assetlinks.json", include_in_schema=False)
def assetlinks():
    return FileResponse(STATIC_DIR / ".well-known" / "assetlinks.json",
                        media_type="application/json")


# ---------------- Release 5-8: Agents / Projects / Simulator / Career ----------------
@app.post("/api/agent/run")
def agent_run_endpoint(payload: AgentRun, db: Session = Depends(get_db)):
    from .services.studio import agent_run
    learner = _learner_or_404(db, payload.learner_id)
    run = agent_run(payload.prompt, payload.language, payload.max_steps)
    agent_svc.log_activity(db, learner.id, "Orchestrator", "agent_run",
                           f"{run['status']} steps={run['budget']['used']}")
    # Project files save pannuvom (Build Studio la theriyum)
    if run.get("project"):
        project = BuildProject(learner_id=learner.id, name=run["project"]["name"],
                               description=run["project"]["description"])
        db.add(project); db.flush()
        for f in run["project"]["files"]:
            db.add(BuildFile(project_id=project.id, path=f["path"], content=f["content"]))
        db.commit()
        run["saved_project_id"] = project.public_id
    return run


@app.get("/api/agent/runs/{run_id}")
def agent_run_get(run_id: str):
    from .services.studio import agent_get
    run = agent_get(run_id)
    if not run:
        raise HTTPException(404, "Run illa.")
    return run


@app.post("/api/agent/runs/{run_id}/cancel")
def agent_run_cancel(run_id: str):
    from .services.studio import agent_cancel
    run = agent_cancel(run_id)
    if not run:
        raise HTTPException(404, "Run illa.")
    return run


@app.get("/api/lessons/{slug}/project")
def lesson_project(slug: str):
    from .services.studio import LESSON_PROJECTS
    target = next((l for l in LESSONS if l["slug"] == slug), None)
    if not target:
        raise HTTPException(404, "Lesson illa.")
    title, task, required = LESSON_PROJECTS.get(
        target["concept"], ("Mini Project", "Concept use panni chinna program.", []))
    return {"lesson_slug": slug, "concept": target["concept"], "project_title": title,
            "task_tanglish": task, "required": required,
            "levels": ["Guided: hints oda", "Independent: neengale", "Challenge: real problem"]}


@app.post("/api/lessons/{slug}/project/evaluate")
def lesson_project_evaluate(slug: str, payload: LessonProjectEval,
                            db: Session = Depends(get_db)):
    from .services.studio import evaluate_lesson_project
    target = next((l for l in LESSONS if l["slug"] == slug), None)
    if not target:
        raise HTTPException(404, "Lesson illa.")
    learner = _learner_or_404(db, payload.learner_id)
    result = evaluate_lesson_project(target["concept"], payload.code)
    if result["score"] == 100:
        learner.xp += 15; db.commit()
        result["xp_award"] = 15
    return result


@app.get("/api/simulations")
def simulations():
    from .services.studio import SIMULATIONS
    return {"simulations": [{k: v for k, v in s.items() if k != "expected_output"}
                            for s in SIMULATIONS]}


@app.post("/api/simulations/{sim_id}/submit")
def simulation_submit(sim_id: str, payload: SimulationSubmit, db: Session = Depends(get_db)):
    from .services.studio import evaluate_simulation
    learner = _learner_or_404(db, payload.learner_id)
    result = evaluate_simulation(sim_id, payload.code)
    if result is None:
        raise HTTPException(404, "Simulation illa.")
    if result["passed"]:
        learner.xp += result["xp_award"]; db.commit()
    result["xp"] = learner.xp
    return result


@app.get("/api/portfolio")
def portfolio(learner_id: str, db: Session = Depends(get_db)):
    learner = _learner_or_404(db, learner_id)
    projects = (db.query(BuildProject).filter_by(learner_id=learner.id)
                .order_by(BuildProject.updated_at.desc()).all())
    mastery = db.query(ConceptMastery).filter_by(learner_id=learner.id).all()
    strong = [m.concept for m in mastery if m.p_known >= 0.7]
    weak = [m.concept for m in mastery if m.p_known < 0.4]
    return {"learner": _learner_public(learner),
            "projects": [_project_public(db, p) for p in projects],
            "strong_concepts": strong, "skill_gaps": weak,
            "resume_bullets": [
                f"Built {len(projects)} Python project(s) in Friendly Python Build Studio",
                f"Mastered concepts: {', '.join(strong) if strong else 'in progress'}",
                f"{learner.xp} XP, {learner.streak_days}-day learning streak"],
            "next_steps_tanglish": ("Skill gap: " + ", ".join(weak) + " practice pannunga."
                                    if weak else "Adutha lesson/project polam!")}


@app.post("/api/notes/search")
def notes_search_endpoint(payload: NotesSearch):
    from .services.studio import notes_search
    return notes_search(payload.notes_text, payload.question)


@app.post("/api/code/trace")
def code_trace(payload: CodeTrace):
    from .services.interpreter import trace_code
    return trace_code(payload.code)
