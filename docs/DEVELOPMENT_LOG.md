# Development Log
- 2026-12-24: Standalone v1 live on Render; GitHub auto-deploy; Gemini Teacher active. Deploy fix: postgresql+psycopg2 URL.
- 2026-12-25 Release 0 audit: 13/13 existing tests pass; live health ok; gaps = no auth, no chat persistence, expiring DB, no monitoring.
- 2026-12-25 Release 1: auth (PBKDF2/JWT, claim, rate-limit), conversations/messages + UI history, provider chain abstraction, security headers, Sentry-optional, additive migration (learners.user_id). Tests 19/19. Deployed + live-verified (see TEST_REPORT).
