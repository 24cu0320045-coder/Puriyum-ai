"""Friendly Python standalone settings — ellaame environment variable la irundhu.

API key code la ezhudha koodadhu. Local la .env, Render la Environment
settings la podanum. .env git la anuppa koodadhu (.gitignore la irukku).
"""
import os


def _normalize_db_url(url: str) -> str:
    # Render/Heroku sila time postgres:// nu kudukum; SQLAlchemy ku postgresql:// venum.
    if url.startswith("postgres://"):
        return "postgresql+psycopg2://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg2://" + url[len("postgresql://"):]
    return url


class Settings:
    app_name: str = "Friendly Python"
    version: str = "1.0.0-standalone"
    # SQLite local fallback; production la PostgreSQL DATABASE_URL kudunga.
    database_url: str = _normalize_db_url(
        os.getenv("DATABASE_URL", "sqlite:///./puriyum.db"))
    # AI Teacher keys (optional). Key illa na offline tutor, clear-aa label pannum.
    gemini_api_key: str = os.getenv("GEMINI_API_KEY", "")
    gemini_model: str = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")
    # OpenAI-compatible fallback (OpenAI / Groq / OpenRouter ellame idhe shape).
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")
    openai_base_url: str = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    llm_provider: str = os.getenv("LLM_PROVIDER", "auto")  # auto|gemini|openai|offline
    llm_timeout_seconds: float = float(os.getenv("LLM_TIMEOUT_SECONDS", "60"))
    # Auth: JWT_SECRET Render env la set pannunga. Illana stable fallback
    # (key/url hash) — token restart la invalid aagaadhu, secret veliya pogadhu.
    jwt_secret: str = os.getenv("JWT_SECRET", "")
    jwt_expiry_hours: int = int(os.getenv("JWT_EXPIRY_HOURS", "720"))
    sentry_dsn: str = os.getenv("SENTRY_DSN", "")
    # Firebase Phone Auth (free quota) — Mohamed console la create panni env podanum.
    firebase_api_key: str = os.getenv("FIREBASE_API_KEY", "")
    firebase_auth_domain: str = os.getenv("FIREBASE_AUTH_DOMAIN", "")
    firebase_project_id: str = os.getenv("FIREBASE_PROJECT_ID", "")
    firebase_app_id: str = os.getenv("FIREBASE_APP_ID", "")


settings = Settings()
