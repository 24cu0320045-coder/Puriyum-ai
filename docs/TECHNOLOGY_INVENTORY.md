# Technology Inventory / Integration Matrix
| Tech | Why | Module | Env | Verify | Failure handling | Status |
|---|---|---|---|---|---|---|
| FastAPI+Uvicorn | API+PWA one service | app/main.py | PORT | /api/health | Render restart | VERIFIED |
| SQLAlchemy+psycopg2 | ORM Postgres/SQLite | app/database.py, models.py | DATABASE_URL | tests, dashboard | pool_pre_ping | VERIFIED |
| Gemini API | AI Teacher | services/llm_teacher.py | GEMINI_API_KEY, GEMINI_MODEL | status llm, chat engine=gemini | provider chain → offline labelled | VERIFIED |
| OpenAI-compatible | fallback LLM | llm_teacher.py | OPENAI_API_KEY/BASE_URL/MODEL | mocked tests | → offline | IMPLEMENTED (no live key) |
| PBKDF2+JWT (stdlib) | auth, no new deps | services/auth.py | JWT_SECRET, JWT_EXPIRY_HOURS | test_release1 | 401/429 | VERIFIED |
| AST interpreter | safe beginner code | services/interpreter.py | — | tests incl. import block | Error Doctor Tanglish | VERIFIED |
| BKT | mastery | services/bkt.py | — | tests | — | VERIFIED |
| PWA/SW | installable, offline shell | static/ | — | manifest/sw tests | cached shell | VERIFIED |
| Sentry (optional) | error monitoring | main.py init | SENTRY_DSN | set DSN, trigger test error | no-op if absent/import missing | IMPLEMENTED (needs Mohamed DSN) |
| Neon/Supabase Postgres | replace expiring Render DB, pgvector | DATABASE_URL swap | DATABASE_URL | health+login after swap | rollback = old URL | BLOCKED (Mohamed account) |
| Pyodide, pgvector, Monaco, Docker/Redis, FCM, Razorpay, Capacitor | blueprint R2–R9 | — | — | per release | — | NOT STARTED |

## Free-alternative substitutions (founder rule)
| Paid blueprint tech | Free alternative used | Status |
|---|---|---|
| Docker sandbox + Redis workers | Pyodide in-browser Python + AST interpreter | VERIFIED (R3 UI; browser execution) |
| Paid OCR (PaddleOCR hosting) | Gemini Vision free tier | IMPLEMENTED, live key present |
| Paid Postgres | Neon/Supabase free (migration BLOCKED on Mohamed account) | BLOCKED |
| Paid hosting workers | Render free + in-process async | VERIFIED |
| Paid auth (Firebase/Auth0) | Self-built PBKDF2+JWT | VERIFIED |
| Paid monitoring | Sentry free tier (optional DSN) | IMPLEMENTED |
| Monaco (free, CDN) / Mermaid (free CDN) | jsDelivr CDN | Mermaid VERIFIED in UI; Monaco R4 |
