"""Firebase Phone Auth ID-token verification — Google public keys (JWKS).

firebase-admin heavy dep venaam: PyJWT + Google securetoken JWKS vachu
RS256 signature, issuer, audience (project id), expiry ellame verify pannum.
Config illana configured()=False — UI honest-aa 'OTP setup pending' sollum.
"""
import json
import time
import urllib.request

from ..config import settings

_JWKS_URL = "https://www.googleapis.com/service_accounts/v1/jwk/securetoken@system.gserviceaccount.com"
_cache = {"keys": None, "at": 0.0}


def configured() -> bool:
    return bool(settings.firebase_api_key and settings.firebase_project_id)


def public_config() -> dict:
    return {"configured": configured(),
            "apiKey": settings.firebase_api_key,
            "authDomain": settings.firebase_auth_domain,
            "projectId": settings.firebase_project_id,
            "appId": settings.firebase_app_id}


def _jwks() -> dict:
    if _cache["keys"] and time.time() - _cache["at"] < 3600:
        return _cache["keys"]
    with urllib.request.urlopen(_JWKS_URL, timeout=10) as resp:
        data = json.loads(resp.read().decode())
    _cache.update(keys=data, at=time.time())
    return data


def verify_id_token(id_token: str) -> dict:
    """Returns claims dict (phone_number etc.) or raises ValueError."""
    if not configured():
        raise ValueError("Firebase configure pannala")
    import jwt
    from jwt.algorithms import RSAAlgorithm
    header = jwt.get_unverified_header(id_token)
    kid = header.get("kid")
    key = None
    for jwk in _jwks().get("keys", []):
        if jwk.get("kid") == kid:
            key = RSAAlgorithm.from_jwk(json.dumps(jwk))
            break
    if key is None:
        raise ValueError("Token key theriyala")
    claims = jwt.decode(
        id_token, key, algorithms=["RS256"],
        audience=settings.firebase_project_id,
        issuer=f"https://securetoken.google.com/{settings.firebase_project_id}")
    if not claims.get("phone_number"):
        raise ValueError("Phone number token la illa")
    return claims
