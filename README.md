# Friendly Python — Standalone App

> Formerly **Puriyum AI** (renamed 2026-12-25 by founder). College submission docs still say Puriyum AI. Live link unchanged: https://puriyum-ai.onrender.com

**Coding, unga style la puriyum.** Adaptive coding tutor in Tanglish / Tamil / simple
English that takes a complete non-programmer from zero toward developer — each learner
taught differently (language, interest examples, pace, mastery).

Idhu Muse illaama thaniya run aagura version: oru FastAPI service API + installable
PWA frontend rendu-me serve pannum. Deploy panna sondha link varum
(e.g. `https://puriyum-ai.onrender.com`), yaarum Muse login illaama use pannalam,
phone la app maadhiri install-um pannalam.

## Implemented (real, working)

- **Onboarding** — name, language (Tanglish/Tamil/English), interest
  (shop/bike/food/cricket), goal, minutes/day. No password/email: anonymous learner
  UUID browser la save aagum, ella data-vum andha learner ku mattum scope.
- **Diagnostic** — 5 questions, level (zero/beginner/intermediate) + starting lesson.
- **30-lesson roadmap** (Python → DSA → Web → SQL/API → Git/Deploy → Interview).
  - **8 Python basics lessons FULLY PLAYABLE**: print, variables, numbers, input,
    if/else, for loop, functions, lists — explanation, analogy, code example,
    common mistakes, exercise, hints.
  - **22 lessons OUTLINE**: topic + yen mukkiyam + summary, exercise innum illa
    (app la "Outline" badge oda clear-aa theriyum).
- **Puriyala — Explain Until You Understand**: 9 styles rotate (vera example,
  step-by-step, interest analogy, real life, code walkthrough, common mistake,
  chinna exercise, one-line summary, teach-back).
- **Code practice**: safe AST mini-interpreter (print/variable/if/loop/function/list;
  import/file/network block, loop + output limits) + **Tanglish Error Doctor** +
  **live red/green line feedback** editor la type pannum podhe.
- **BKT mastery** (Bayesian Knowledge Tracing, hint-weighted) + **spaced repetition**
  revision queue + adaptive difficulty.
- **Dashboard**: XP, streak, mastery bars, revision queue, frequent mistakes,
  today plan — Learner Digital Twin (profile + mastery + mistakes).
- **12 agents** with decision log (deterministic orchestrator; Teacher mattum LLM).
- **AI Teacher**: real LLM via `GEMINI_API_KEY` (Gemini free tier) illa
  OpenAI-compatible key (`OPENAI_API_KEY` + base URL). Key illa na / API fail aana
  **offline tutor** answer pannum, label oda — fake AI answer poda maatom.
- **Projects ladder** (5 levels) + **mock interview** questions with Tanglish hints.
- **Voice read-aloud** browser TTS (Tamil script na ta-IN voice try pannum;
  voice illa na honest message).
- **PWA**: manifest + service worker + icons — iPhone/Android home screen install.
- **Security**: AST whitelist code execution, input validation (Pydantic),
  keys env-only, `.env` gitignored, per-learner isolation (tested).

## Roadmap (innum illa — honest)

- Outline 22 lessons ku full exercises
- Docker sandbox la full Python run
- Notes RAG, screenshot doctor, knowledge graph (Muse space version la irukku)
- Login/accounts (ippo anonymous learner id — browser data clear panna progress pogum)
- Payments / premium

## Local run (laptop)

```bash
cd puriyum-ai-standalone
python -m venv .venv
# Windows: .venv\Scripts\activate    Mac/Linux: source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

Browser la `http://localhost:8000` open pannunga. API docs: `http://localhost:8000/docs`.
AI Teacher venum na `.env.example` copy panni `.env` la `GEMINI_API_KEY` podunga
(illa terminal la env set pannunga). Key illa na offline tutor work aagum.

## Tests

```bash
pip install -r requirements-dev.txt
python -m pytest tests -q
```

## Deploy (sondha link)

Full click-by-click guide: **[docs/DEPLOY_GUIDE.md](docs/DEPLOY_GUIDE.md)**
(GitHub push → free Gemini key → Render free deploy → phone install).
`render.yaml` Blueprint ready: web service + free PostgreSQL automatic.
Dockerfile-um irukku (Railway/Fly/VPS ku).

## Tech stack & why

| Piece | Why |
|---|---|
| FastAPI (Python) | Mohamed Python kathukuraaru; API + docs automatic |
| SQLAlchemy | SQLite local, PostgreSQL production — code maaradhu |
| Vanilla JS PWA | Build step illa, free hosting la easy, phone install |
| AST interpreter | Learner code safe-aa run panna (exec illa) |
| BKT | Mastery probability — interview la explain panna nalla topic |
| Gemini free tier | AI Teacher cost illaama start panna |

## Folder structure

```
puriyum-ai-standalone/
├── app/                  # FastAPI backend
│   ├── main.py           # API routes + PWA serving
│   ├── models.py         # Learner, mastery, attempts, agent log
│   ├── schemas.py        # Input validation
│   └── services/         # curriculum, interpreter, bkt, llm_teacher, agents
├── static/               # PWA frontend (index.html, app.js, styles.css, sw.js, icons)
├── tests/test_api.py
├── docs/DEPLOY_GUIDE.md
├── render.yaml  Dockerfile  Procfile
└── requirements.txt  .env.example  .gitignore
```

Built by Mohamed Ismail — solo 3rd-year design project / portfolio.
