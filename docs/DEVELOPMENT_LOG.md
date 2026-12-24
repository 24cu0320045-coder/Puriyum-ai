# Development Log
- 2026-12-24: Standalone v1 live on Render; GitHub auto-deploy; Gemini Teacher active. Deploy fix: postgresql+psycopg2 URL.
- 2026-12-25 Release 0 audit: 13/13 existing tests pass; live health ok; gaps = no auth, no chat persistence, expiring DB, no monitoring.
- 2026-12-25 Release 1: auth (PBKDF2/JWT, claim, rate-limit), conversations/messages + UI history, provider chain abstraction, security headers, Sentry-optional, additive migration (learners.user_id). Tests 19/19. Deployed + live-verified (see TEST_REPORT).
- 2026-12-25 Release 2: 4 more playable lessons (strings/dictionaries/errors/OOP, interpreter extended dict/try/class) = 12 playable/18 outline; dynamic question engine (20-question bank, exposure tracking, adaptive difficulty, shuffled answer positions); voice-ask UI; Mermaid lesson flow diagrams. Tests 21→22 with R3.
- 2026-12-25 Release 3: /api/understand/image (Gemini Vision, validation) + /api/understand/code (AST structure + tutor); Pyodide real-Python runner UI; photo upload UI.
- 2026-12-25 Rename: **Friendly Python** (formerly Puriyum AI) in UI/manifest/README/docs; live link unchanged; college docs unchanged.
