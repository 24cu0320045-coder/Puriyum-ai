# Feature Tracker (honest statuses)
## VERIFIED
Onboarding+diagnostic; 30-lesson roadmap (8 playable, 22 outline labelled); Puriyala 9 styles; AST code practice+Error Doctor+red/green feedback; BKT+spaced repetition+adaptive difficulty; dashboard XP/streak/Digital Twin basics; 12 deterministic agents+activity log; projects ladder; mock interview Qs; AI Teacher Gemini live + offline fallback labelled; PWA install; voice read-aloud (browser TTS); per-learner isolation; **R1: email+password auth (PBKDF2/JWT), learner claim, /api/me, logout, auth rate-limit; chat history persistence+UI; LLM provider abstraction+fallback; security headers; additive DB migration.**
## VERIFIED (R2/R3, 2026-12-25)
12 playable lessons; dynamic questions; voice-ask UI (browser-dependent); Mermaid diagrams; understand/code AST; Pyodide runner UI; rename Friendly Python.
## VERIFIED (R4 + QA + Play Store prep, 2026-12-25)
Build Studio: Monaco editor (textarea fallback), projects/files CRUD + ownership isolation, AI build (Gemini JSON / labelled offline template), ZIP export, Pyodide run with stdin; IRT theta in assessments; privacy /privacy + terms /terms; account+data deletion; gzip + cache headers; lazy Monaco/Pyodide/Mermaid; chat typing state; SW cache friendly-python-v4.
QA bug fixed: offline tutor dictionary template braces crashed .format() -> live tutor chat 500. Gemini model fallback chain (configured -> 2.5-flash -> 2.0-flash -> flash-latest) + last_provider_error in status.
Play Store free package: listing, data safety, icon/feature graphic/screenshot mocks, TWA manifest, assetlinks template (playstore/, docs/PLAY_STORE_CHECKLIST.md).
## VERIFIED (urgent fixes, 2026-12-25)
Photo explain (Gemini Vision + Tesseract.js OCR fallback + AST explain); editor contrast both themes; offline project template library (8 real projects); English UI; teacher greetings/40 topics offline; Gemini 60s timeout + retry + exact error logging.
## IMPLEMENTED (not live-verified)
OpenAI-compatible provider (no key); Sentry hook (no DSN yet).
## BLOCKED
DB migration Render→Neon/Supabase (Mohamed must create account + paste DATABASE_URL in Render; steps in DEPLOYMENT_GUIDE). JWT_SECRET env set in Render (fallback works; set for best practice). Sentry DSN creation. **Mobile OTP: Firebase code ready (frontend SDK + backend JWKS verify + tests mocked), BLOCKED on Mohamed Firebase config env (steps DEPLOYMENT_GUIDE); founder deprioritised SMS for now — email login works, UI honest pending.** Play Console $25 (paid, approval) + 12 testers/14-day closed testing + Bubblewrap signing build.
## NOT STARTED
18 outline lesson exercises; IRT; pgvector RAG; visual execution trace; 13-agent orchestrator; Docker sandbox; lesson→project evaluation; FCM; PostHog; professional simulator; portfolio; Capacitor/Play Store; Razorpay; password reset/email verify (needs email service decision).
R5 agent orchestrator (budget/cancel, tester run, reviewer); R6 lesson->project evaluation; R7 simulator 4 tasks; R8 portfolio/resume/skill gaps; 18 playable lessons; visual trace; notes keyword RAG. 

## VERIFIED (next-level round, 2026-12-29)
**30/30 lessons playable** (remaining 12: modules, HTML, CSS, JavaScript, DOM/fetch, SQL basics, SQL JOIN, FastAPI, auth/testing, Git, capstone, Docker/deploy — web/SQL/Git/Docker exercises are honestly labelled Python simulation practice, real syntax explained, real tools in Build Studio/AI Teacher). Safe interpreter extended: `import math` only (sqrt/ceil/floor/pi; os etc still blocked), sorted/sum/min/max/abs/round/list, slicing, `in`, break/continue, list sort/reverse/index/count/insert/remove, string split/join/replace/find, dict keys/values/items. Question bank +12 (new concepts). UX: lesson search, done checkmarks + progress bar (x/30), "Put example in editor", Next-lesson button after correct answer, SW cache v6. Tests 42/42.
