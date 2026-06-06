"""Registration, login, sessions, and email-domain policy."""

from __future__ import annotations

import hashlib
import re
import secrets
from datetime import datetime, timedelta, timezone

from geo_optimizer.models.config import BLOCKED_CONSUMER_EMAIL_DOMAINS, PLATFORM_SESSION_DAYS
from geo_optimizer.saas.models import Organization, PlatformUser, SessionInfo
from geo_optimizer.saas.store import PlatformStore

_EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
_PBKDF2_ITERATIONS = 260_000


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _email_domain(email: str) -> str:
    return email.strip().lower().split("@", 1)[1]


def hash_password(password: str, *, salt: bytes | None = None) -> str:
    """Return salt:hexdigest for storage."""
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _PBKDF2_ITERATIONS)
    return f"{salt.hex()}:{digest.hex()}"


def verify_password(password: str, stored: str) -> bool:
    """Verify password against stored salt:hexdigest."""
    try:
        salt_hex, digest_hex = stored.split(":", 1)
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(digest_hex)
    except (ValueError, TypeError):
        return False
    computed = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, _PBKDF2_ITERATIONS)
    return secrets.compare_digest(computed, expected)


def is_consumer_email_domain(domain: str) -> bool:
    """True if domain is a public mailbox provider."""
    return domain.lower() in BLOCKED_CONSUMER_EMAIL_DOMAINS


def register_user(
    store: PlatformStore,
    *,
    email: str,
    password: str,
    org_name: str = "",
) -> tuple[PlatformUser, Organization, SessionInfo]:
    """Create user, organization (from email domain), and session."""
    normalized = email.strip().lower()
    if not _EMAIL_RE.match(normalized):
        raise ValueError("Invalid email address")
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters")

    domain = _email_domain(normalized)
    if is_consumer_email_domain(domain):
        raise ValueError(
            f"Use a work email on your company domain (not {domain}). "
            "Consumer email providers cannot create a workspace."
        )

    if store.get_user_by_email(normalized):
        raise ValueError("An account with this email already exists")

    password_hash = hash_password(password)
    user = store.create_user(normalized, domain, password_hash)
    name = org_name.strip() or domain.split(".")[0].title()
    org = store.create_organization(name=name, email_domain=domain, owner_user_id=user.user_id)
    token = secrets.token_urlsafe(32)
    expires = (datetime.now(timezone.utc) + timedelta(days=PLATFORM_SESSION_DAYS)).isoformat()
    store.create_session(user.user_id, token, expires)
    return user, org, SessionInfo(token=token, user_id=user.user_id, expires_at=expires)


def login_user(store: PlatformStore, *, email: str, password: str) -> tuple[PlatformUser, Organization, SessionInfo]:
    """Authenticate and issue a new session."""
    normalized = email.strip().lower()
    user = store.get_user_by_email(normalized)
    if user is None:
        raise ValueError("Invalid email or password")
    row = store.get_password_hash(user.user_id)
    if not row or not verify_password(password, row):
        raise ValueError("Invalid email or password")

    org = store.get_primary_org_for_user(user.user_id)
    if org is None:
        raise ValueError("No workspace linked to this account")

    token = secrets.token_urlsafe(32)
    expires = (datetime.now(timezone.utc) + timedelta(days=PLATFORM_SESSION_DAYS)).isoformat()
    store.create_session(user.user_id, token, expires)
    return user, org, SessionInfo(token=token, user_id=user.user_id, expires_at=expires)


def resolve_session(store: PlatformStore, token: str) -> tuple[PlatformUser, Organization] | None:
    """Return user and org for a valid session token."""
    session = store.get_session(token)
    if session is None:
        return None
    try:
        expires = datetime.fromisoformat(session.expires_at.replace("Z", "+00:00"))
    except ValueError:
        return None
    if expires.tzinfo is None:
        expires = expires.replace(tzinfo=timezone.utc)
    if expires < datetime.now(timezone.utc):
        store.delete_session(token)
        return None

    user = store.get_user_by_id(session.user_id)
    if user is None:
        return None
    org = store.get_primary_org_for_user(user.user_id)
    if org is None:
        return None
    return user, org
