# System Architecture (current, Release 1)
PWA (static/index.html+app.js, service worker) → FastAPI (app/main.py)
→ services: curriculum, interpreter (AST), bkt, agents (deterministic), llm_teacher (provider chain Gemini→OpenAI-compatible→offline), auth (PBKDF2+JWT)
→ SQLAlchemy → PostgreSQL (Render) / SQLite (local). Tables: learners, concept_mastery, attempts, agent_activity, users, conversations, messages.
Deploy: GitHub push → Render auto-deploy (render.yaml). Health: /api/health. Status honesty: /api/system/status.
Target architecture: see Master Blueprint §5, §14, §17 (modular api/ai/agents/learning/visual/sandbox) — migrate incrementally, never rewrite.
