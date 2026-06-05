"""Password hashing + JWT signing/verification.

Used by ``/api/auth/register``, ``/api/auth/login``, and the ``verify_jwt``
dependency that gates every authenticated endpoint.
"""
from __future__ import annotations

from datetime import datetime, timedelta, timezone

import bcrypt
import jwt
from fastapi import HTTPException, status

from app.core.config import settings

JWT_ALGORITHM = "HS256"


# --- password hashing ------------------------------------------------------

def hash_password(plain: str) -> str:
    """Return a bcrypt hash (UTF-8 string, ~60 chars) for storage."""
    if not plain:
        raise ValueError("password must not be empty")
    salt = bcrypt.gensalt()
    return bcrypt.hashpw(plain.encode("utf-8"), salt).decode("utf-8")


def verify_password(plain: str, hashed: str | None) -> bool:
    """Check a candidate password against a stored bcrypt hash.

    Returns False on any mismatch *and* on missing hash, so callers don't
    need a separate null check before calling.
    """
    if not hashed:
        return False
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except ValueError:
        # Malformed hash on disk — treat as auth failure, never crash auth.
        return False


# --- JWT --------------------------------------------------------------------

def create_access_token(*, user_id: int, username: str, ttl_days: int = 7) -> str:
    """Issue a signed JWT carrying the user's id + username.

    ``sub`` is stringified per RFC 7519. Caller is responsible for casting it
    back to int when decoding (``decode_access_token`` already does so).
    """
    now = datetime.now(timezone.utc)
    payload = {
        "sub": str(user_id),
        "username": username,
        "iat": now,
        "exp": now + timedelta(days=ttl_days),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=JWT_ALGORITHM)


def decode_access_token(token: str) -> dict:
    """Verify signature + expiry and return ``{user_id: int, username: str}``.

    Raises HTTPException 401 with a precise reason on any failure so the
    frontend can distinguish "token expired" from "token tampered".
    """
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "token expired")
    except jwt.InvalidTokenError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, f"invalid token: {exc}")

    sub = payload.get("sub")
    username = payload.get("username")
    # Allow admin tokens (role=admin, sub can be non-numeric)
    if payload.get("role") == "admin":
        return {"user_id": 0, "username": username or "admin", "role": "admin"}
    if sub is None or username is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "token missing claims")
    try:
        user_id = int(sub)
    except (TypeError, ValueError):
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "token sub is not numeric")
    return {"user_id": user_id, "username": username}


def create_admin_token() -> str:
    """Issue a JWT for the admin account (no user_id, uses role=admin)."""
    import datetime as _dt
    now = _dt.datetime.now(_dt.timezone.utc)
    payload = {
        "sub": "admin",
        "username": settings.ADMIN_USERNAME,
        "role": "admin",
        "iat": now,
        "exp": now + _dt.timedelta(hours=12),
    }
    return jwt.encode(payload, settings.JWT_SECRET, algorithm=JWT_ALGORITHM)


def verify_admin_token(token: str) -> dict:
    """Verify admin JWT (sub can be non-numeric)."""
    try:
        payload = jwt.decode(token, settings.JWT_SECRET, algorithms=[JWT_ALGORITHM])
    except jwt.ExpiredSignatureError:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "token expired")
    except jwt.InvalidTokenError as exc:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, f"invalid token: {exc}")
    if payload.get("role") != "admin":
        raise HTTPException(status.HTTP_403_FORBIDDEN, "admin access required")
    return payload
