# Security Audit (Release 0/1)
## Fixed/present
Keys env-only, never to frontend; AST interpreter blocks imports/file/network, loop/output limits; Pydantic validation + length caps; expected outputs stripped from lesson API; per-learner scoping; conversation ownership 403; claim isolation 409; PBKDF2 (260k iter, salted); JWT HS256 expiry; auth rate-limit 10/10min per IP+email; security headers (nosniff, frame DENY, referrer, permissions, HSTS on https); CORS not enabled (same-origin only); no arbitrary code in FastAPI process.
## Risks / TODO
No email verification/password reset yet; JWT in localStorage (XSS-sensitive — CSP header + httpOnly cookie migration planned); no CSP yet (inline onclick in UI); in-memory rate-limit resets on restart (Redis later); anonymous learner endpoints still unauthenticated by design (UUID capability) — tighten when accounts mandatory; Render free DB expiry; exposed chat tokens (GitHub/Render) must be revoked by Mohamed; dependency updates manual.
