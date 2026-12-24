# Test Report
- Baseline audit 2026-12-25: pytest 13 passed (existing suite).
- Release 1: pytest **19 passed** (13 old + 6 new: register+claim+/api/me, duplicate/wrong-password/login/401, claim isolation 409, chat history saved+scoped 403, provider failure→offline fallback, security headers+status).
- Local uvicorn smoke + live verification: recorded after deploy in DEVELOPMENT_LOG / release report.
- Not tested: real Gemini failure live (mocked), Sentry (no DSN), OpenAI provider (no key), iOS PWA install (device), load/security pen-test.

## 2026-12-25 R4/QA/PlayStore/OTP
- pytest 29/29 (22 old + 7 new: offline-dictionary regression, build CRUD/isolation/export, AI-build fallback, privacy/terms/deletion, OTP unconfigured 503, OTP mocked create/link, IRT theta).
- QA sweep script: every endpoint local (auth, onboarding, diagnostic, 30 lessons, 12 exercises, puriyala, feedback, tutor x9, questions, understand code/image, dashboard, agents, projects, interview, status, PWA files) — only failure was dictionary 500, fixed.
- Frontend: node --check ok; all JS ids exist in HTML; all onclick handlers defined.
