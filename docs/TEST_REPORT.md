# Test Report
- Baseline audit 2026-12-25: pytest 13 passed (existing suite).
- Release 1: pytest **19 passed** (13 old + 6 new: register+claim+/api/me, duplicate/wrong-password/login/401, claim isolation 409, chat history saved+scoped 403, provider failure→offline fallback, security headers+status).
- Local uvicorn smoke + live verification: recorded after deploy in DEVELOPMENT_LOG / release report.
- Not tested: real Gemini failure live (mocked), Sentry (no DSN), OpenAI provider (no key), iOS PWA install (device), load/security pen-test.
