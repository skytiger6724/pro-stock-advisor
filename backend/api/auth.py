"""Mock auth — simulate FaceID-style token auth."""
import secrets
from datetime import datetime, timedelta
from typing import Optional

# Mock users DB
MOCK_USERS = {
    "admin": {"password": "pro2026", "name": "Pro User"},
    "demo": {"password": "demo", "name": "Demo User"},
}

# Token store: token -> (username, expiry)
_active_tokens: dict[str, tuple[str, datetime]] = {}


def generate_token(username: str) -> str:
    """Generate a short-lived token."""
    token = secrets.token_urlsafe(32)
    expiry = datetime.now() + timedelta(hours=24)
    _active_tokens[token] = (username, expiry)
    return token


def verify_token(token: str) -> Optional[str]:
    """Verify token, return username if valid."""
    if token not in _active_tokens:
        return None
    _, expiry = _active_tokens[token]
    if datetime.now() > expiry:
        del _active_tokens[token]
        return None
    return _active_tokens[token][0]


def login(username: str, password: str) -> Optional[dict]:
    """Mock login — return token + user info."""
    user = MOCK_USERS.get(username)
    if user and user["password"] == password:
        token = generate_token(username)
        return {"token": token, "name": user["name"], "username": username}
    return None
