# Development Log
- 2026-12-24: Standalone v1 live on Render; GitHub auto-deploy; Gemini Teacher active. Deploy fix: postgresql+psycopg2 URL.
- 2026-12-25 Release 0 audit: 13/13 existing tests pass; live health ok; gaps = no auth, no chat persistence, expiring DB, no monitoring.
- 2026-12-25 Release 1: auth (PBKDF2/JWT, claim, rate-limit), conversations/messages + UI history, provider chain abstraction, security headers, Sentry-optional, additive migration (learners.user_id). Tests 19/19. Deployed + live-verified (see TEST_REPORT).
- 2026-12-25 Release 2: 4 more playable lessons (strings/dictionaries/errors/OOP, interpreter extended dict/try/class) = 12 playable/18 outline; dynamic question engine (20-question bank, exposure tracking, adaptive difficulty, shuffled answer positions); voice-ask UI; Mermaid lesson flow diagrams. Tests 21→22 with R3.
- 2026-12-25 Release 3: /api/understand/image (Gemini Vision, validation) + /api/understand/code (AST structure + tutor); Pyodide real-Python runner UI; photo upload UI.
- 2026-12-25 Rename: **Friendly Python** (formerly Puriyum AI) in UI/manifest/README/docs; live link unchanged; college docs unchanged.
- 2026-12-25 QA sweep: all endpoints exercised; BUG found+fixed — offline tutor 'dictionary' template braces -> .format() KeyError -> live /api/tutor/chat 500 (Gemini fallback path). Fix + regression test. Gemini model fallback chain added. SW cache bumped (stale shell risk).
- 2026-12-25 Release 4 Build Studio: Monaco (lazy, textarea fallback), projects/files CRUD+isolation, AI build Gemini/offline-template labelled, ZIP export, Pyodide run+stdin, IRT theta. Tests 29/29.
- 2026-12-25 Play Store free readiness: /privacy /terms, account+data deletion, listing/data-safety/assets/TWA config/assetlinks template, gzip+cache headers, a11y basics. Remaining paid/human: Play Console $25, identity, signing build, 12 testers x 14 days closed testing, real screenshots.
- 2026-12-25 Mobile OTP (Firebase Phone Auth): code complete + mocked tests; BLOCKED on Firebase env config; founder deprioritised SMS — honest pending UI, email login unaffected.
- 2026-12-25 R5-R8: orchestrator, lesson projects, simulator, portfolio, 18 playable, trace, notes search. Gemini timeout 15s + 2-model chain (live timeouts observed).

