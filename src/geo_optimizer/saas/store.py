"""SQLite persistence for GEO platform tenants."""

from __future__ import annotations

import os
import re
import sqlite3
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlparse

from geo_optimizer.saas.models import (
    Organization,
    OrgBenchmarkLink,
    OrgCompetitor,
    OrgPrompt,
    PlatformRun,
    PlatformUser,
    SessionInfo,
    VerifiedDomain,
)
from geo_optimizer.storage.paths import resolve_platform_db_path

_SLUG_RE = re.compile(r"[^a-z0-9]+")


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def _normalize_domain(domain: str) -> str:
    raw = domain.strip().lower()
    if raw.startswith(("http://", "https://")):
        return (urlparse(raw).hostname or raw).lower()
    return raw.split("/")[0].split(":")[0]


def _slugify(value: str) -> str:
    slug = _SLUG_RE.sub("-", value.lower()).strip("-")
    return slug[:48] or "org"


class PlatformStore:
    """Tenant store for users, orgs, domains, prompts, and benchmark links."""

    def __init__(self, db_path: Path | None = None):
        env_path = os.environ.get("GEO_PLATFORM_DB")
        self.db_path = db_path or (Path(env_path) if env_path else resolve_platform_db_path())
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS platform_users (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    email TEXT NOT NULL UNIQUE,
                    email_domain TEXT NOT NULL,
                    password_hash TEXT NOT NULL,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS organizations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email_domain TEXT NOT NULL,
                    slug TEXT NOT NULL UNIQUE,
                    created_at TEXT NOT NULL
                );

                CREATE TABLE IF NOT EXISTS memberships (
                    user_id INTEGER NOT NULL,
                    org_id INTEGER NOT NULL,
                    role TEXT NOT NULL DEFAULT 'owner',
                    PRIMARY KEY (user_id, org_id),
                    FOREIGN KEY (user_id) REFERENCES platform_users(id) ON DELETE CASCADE,
                    FOREIGN KEY (org_id) REFERENCES organizations(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS sessions (
                    token TEXT PRIMARY KEY,
                    user_id INTEGER NOT NULL,
                    expires_at TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (user_id) REFERENCES platform_users(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS verified_domains (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    org_id INTEGER NOT NULL,
                    domain TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'pending',
                    verify_token TEXT NOT NULL,
                    verify_method TEXT NOT NULL DEFAULT 'dns',
                    verified_at TEXT,
                    created_at TEXT NOT NULL,
                    UNIQUE (org_id, domain),
                    FOREIGN KEY (org_id) REFERENCES organizations(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS org_competitors (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    org_id INTEGER NOT NULL,
                    domain TEXT NOT NULL,
                    UNIQUE (org_id, domain),
                    FOREIGN KEY (org_id) REFERENCES organizations(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS org_prompts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    org_id INTEGER NOT NULL,
                    external_id TEXT NOT NULL DEFAULT '',
                    query_text TEXT NOT NULL,
                    query_class TEXT NOT NULL DEFAULT '',
                    keyword_topic TEXT NOT NULL DEFAULT '',
                    persona TEXT NOT NULL DEFAULT '',
                    country TEXT NOT NULL DEFAULT '',
                    UNIQUE (org_id, external_id),
                    FOREIGN KEY (org_id) REFERENCES organizations(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS org_benchmark_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    org_id INTEGER NOT NULL,
                    domain TEXT NOT NULL,
                    benchmark_run_id INTEGER NOT NULL,
                    benchmark_score INTEGER NOT NULL,
                    band TEXT NOT NULL,
                    run_at TEXT NOT NULL,
                    FOREIGN KEY (org_id) REFERENCES organizations(id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS platform_runs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    org_id INTEGER NOT NULL,
                    kind TEXT NOT NULL,
                    domain TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'queued',
                    score INTEGER,
                    band TEXT NOT NULL DEFAULT '',
                    external_run_id TEXT NOT NULL DEFAULT '',
                    error TEXT NOT NULL DEFAULT '',
                    result_summary TEXT NOT NULL DEFAULT '',
                    created_at TEXT NOT NULL,
                    started_at TEXT,
                    completed_at TEXT,
                    FOREIGN KEY (org_id) REFERENCES organizations(id) ON DELETE CASCADE
                );

                CREATE INDEX IF NOT EXISTS idx_sessions_user ON sessions (user_id);
                CREATE INDEX IF NOT EXISTS idx_domains_org ON verified_domains (org_id);
                CREATE INDEX IF NOT EXISTS idx_platform_runs_org ON platform_runs (org_id, created_at);
                """
            )

    def create_user(self, email: str, email_domain: str, password_hash: str) -> PlatformUser:
        created_at = _now_iso()
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO platform_users (email, email_domain, password_hash, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (email, email_domain, password_hash, created_at),
            )
            user_id = int(cursor.lastrowid or 0)
        return PlatformUser(user_id=user_id, email=email, email_domain=email_domain, created_at=created_at)

    def get_user_by_email(self, email: str) -> PlatformUser | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM platform_users WHERE email = ?", (email,)).fetchone()
        return self._row_user(row) if row else None

    def get_user_by_id(self, user_id: int) -> PlatformUser | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM platform_users WHERE id = ?", (user_id,)).fetchone()
        return self._row_user(row) if row else None

    def get_password_hash(self, user_id: int) -> str | None:
        with self._connect() as conn:
            row = conn.execute("SELECT password_hash FROM platform_users WHERE id = ?", (user_id,)).fetchone()
        return str(row["password_hash"]) if row else None

    def create_organization(self, *, name: str, email_domain: str, owner_user_id: int) -> Organization:
        created_at = _now_iso()
        slug_base = _slugify(email_domain)
        with self._connect() as conn:
            slug = slug_base
            suffix = 0
            while conn.execute("SELECT 1 FROM organizations WHERE slug = ?", (slug,)).fetchone():
                suffix += 1
                slug = f"{slug_base}-{suffix}"
            cursor = conn.execute(
                """
                INSERT INTO organizations (name, email_domain, slug, created_at)
                VALUES (?, ?, ?, ?)
                """,
                (name, email_domain, slug, created_at),
            )
            org_id = int(cursor.lastrowid or 0)
            conn.execute(
                "INSERT INTO memberships (user_id, org_id, role) VALUES (?, ?, 'owner')",
                (owner_user_id, org_id),
            )
        return Organization(org_id=org_id, name=name, email_domain=email_domain, slug=slug, created_at=created_at)

    def get_primary_org_for_user(self, user_id: int) -> Organization | None:
        with self._connect() as conn:
            row = conn.execute(
                """
                SELECT o.* FROM organizations o
                JOIN memberships m ON m.org_id = o.id
                WHERE m.user_id = ?
                ORDER BY m.role = 'owner' DESC, o.id ASC
                LIMIT 1
                """,
                (user_id,),
            ).fetchone()
        return self._row_org(row) if row else None

    def create_session(self, user_id: int, token: str, expires_at: str) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO sessions (token, user_id, expires_at, created_at) VALUES (?, ?, ?, ?)",
                (token, user_id, expires_at, _now_iso()),
            )

    def get_session(self, token: str) -> SessionInfo | None:
        with self._connect() as conn:
            row = conn.execute("SELECT * FROM sessions WHERE token = ?", (token,)).fetchone()
        if row is None:
            return None
        return SessionInfo(token=row["token"], user_id=int(row["user_id"]), expires_at=row["expires_at"])

    def delete_session(self, token: str) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM sessions WHERE token = ?", (token,))

    def add_domain(self, org_id: int, domain: str, verify_token: str) -> VerifiedDomain:
        normalized = _normalize_domain(domain)
        email_domain = self._org_email_domain(org_id)
        if normalized != email_domain and not normalized.endswith("." + email_domain):
            pass  # allow www or subdomains after verify — still allow add; verify proves control
        created_at = _now_iso()
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO verified_domains (
                    org_id, domain, status, verify_token, verify_method, created_at
                ) VALUES (?, ?, 'pending', ?, 'dns', ?)
                ON CONFLICT(org_id, domain) DO UPDATE SET verify_token = excluded.verify_token
                """,
                (org_id, normalized, verify_token, created_at),
            )
            if cursor.lastrowid:
                domain_id = int(cursor.lastrowid)
            else:
                row = conn.execute(
                    "SELECT id FROM verified_domains WHERE org_id = ? AND domain = ?",
                    (org_id, normalized),
                ).fetchone()
                domain_id = int(row["id"])
        return VerifiedDomain(
            domain_id=domain_id,
            org_id=org_id,
            domain=normalized,
            status="pending",
            verify_token=verify_token,
            created_at=created_at,
        )

    def _org_email_domain(self, org_id: int) -> str:
        with self._connect() as conn:
            row = conn.execute("SELECT email_domain FROM organizations WHERE id = ?", (org_id,)).fetchone()
        return str(row["email_domain"]) if row else ""

    def list_domains(self, org_id: int) -> list[VerifiedDomain]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM verified_domains WHERE org_id = ? ORDER BY id ASC",
                (org_id,),
            ).fetchall()
        return [self._row_domain(row) for row in rows]

    def get_domain(self, domain_id: int, org_id: int) -> VerifiedDomain | None:
        with self._connect() as conn:
            row = conn.execute(
                "SELECT * FROM verified_domains WHERE id = ? AND org_id = ?",
                (domain_id, org_id),
            ).fetchone()
        return self._row_domain(row) if row else None

    def mark_domain_verified(self, domain_id: int, *, method: str) -> VerifiedDomain | None:
        verified_at = _now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE verified_domains
                SET status = 'verified', verify_method = ?, verified_at = ?
                WHERE id = ?
                """,
                (method, verified_at, domain_id),
            )
            row = conn.execute("SELECT * FROM verified_domains WHERE id = ?", (domain_id,)).fetchone()
        return self._row_domain(row) if row else None

    def add_competitor(self, org_id: int, domain: str) -> OrgCompetitor:
        normalized = _normalize_domain(domain)
        with self._connect() as conn:
            cursor = conn.execute(
                "INSERT OR IGNORE INTO org_competitors (org_id, domain) VALUES (?, ?)",
                (org_id, normalized),
            )
            if cursor.lastrowid:
                comp_id = int(cursor.lastrowid)
            else:
                row = conn.execute(
                    "SELECT id FROM org_competitors WHERE org_id = ? AND domain = ?",
                    (org_id, normalized),
                ).fetchone()
                comp_id = int(row["id"])
        return OrgCompetitor(competitor_id=comp_id, org_id=org_id, domain=normalized)

    def list_competitors(self, org_id: int) -> list[OrgCompetitor]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM org_competitors WHERE org_id = ? ORDER BY domain ASC",
                (org_id,),
            ).fetchall()
        return [OrgCompetitor(competitor_id=int(r["id"]), org_id=org_id, domain=r["domain"]) for r in rows]

    def add_prompt(
        self,
        org_id: int,
        *,
        external_id: str,
        query_text: str,
        query_class: str = "",
        keyword_topic: str = "",
        persona: str = "",
        country: str = "",
    ) -> OrgPrompt:
        ext = external_id or f"p{abs(hash(query_text)) % 10_000_000}"
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO org_prompts (
                    org_id, external_id, query_text, query_class,
                    keyword_topic, persona, country
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(org_id, external_id) DO UPDATE SET
                    query_text = excluded.query_text,
                    query_class = excluded.query_class
                """,
                (org_id, ext, query_text, query_class, keyword_topic, persona, country),
            )
            if cursor.lastrowid:
                pid = int(cursor.lastrowid)
            else:
                row = conn.execute(
                    "SELECT id FROM org_prompts WHERE org_id = ? AND external_id = ?",
                    (org_id, ext),
                ).fetchone()
                pid = int(row["id"])
        return OrgPrompt(
            prompt_id=pid,
            org_id=org_id,
            external_id=ext,
            query_text=query_text,
            query_class=query_class,
            keyword_topic=keyword_topic,
            persona=persona,
            country=country,
        )

    def list_prompts(self, org_id: int) -> list[OrgPrompt]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT * FROM org_prompts WHERE org_id = ? ORDER BY id ASC",
                (org_id,),
            ).fetchall()
        return [self._row_prompt(row) for row in rows]

    def link_benchmark_run(
        self,
        org_id: int,
        *,
        domain: str,
        benchmark_run_id: int,
        benchmark_score: int,
        band: str,
        run_at: str,
    ) -> OrgBenchmarkLink:
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO org_benchmark_runs (
                    org_id, domain, benchmark_run_id, benchmark_score, band, run_at
                ) VALUES (?, ?, ?, ?, ?, ?)
                """,
                (org_id, _normalize_domain(domain), benchmark_run_id, benchmark_score, band, run_at),
            )
            link_id = int(cursor.lastrowid or 0)
        return OrgBenchmarkLink(
            link_id=link_id,
            org_id=org_id,
            domain=_normalize_domain(domain),
            benchmark_run_id=benchmark_run_id,
            benchmark_score=benchmark_score,
            band=band,
            run_at=run_at,
        )

    def list_benchmark_runs(self, org_id: int, limit: int = 12) -> list[OrgBenchmarkLink]:
        with self._connect() as conn:
            rows = conn.execute(
                """
                SELECT * FROM org_benchmark_runs
                WHERE org_id = ?
                ORDER BY run_at DESC, id DESC
                LIMIT ?
                """,
                (org_id, limit),
            ).fetchall()
        return [
            OrgBenchmarkLink(
                link_id=int(r["id"]),
                org_id=org_id,
                domain=r["domain"],
                benchmark_run_id=int(r["benchmark_run_id"]),
                benchmark_score=int(r["benchmark_score"]),
                band=r["band"],
                run_at=r["run_at"],
            )
            for r in rows
        ]

    def create_run(self, org_id: int, *, kind: str, domain: str, status: str = "queued") -> PlatformRun:
        created_at = _now_iso()
        with self._connect() as conn:
            cursor = conn.execute(
                """
                INSERT INTO platform_runs (org_id, kind, domain, status, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (org_id, kind, _normalize_domain(domain), status, created_at),
            )
            run_id = int(cursor.lastrowid or 0)
        return PlatformRun(
            run_id=run_id,
            org_id=org_id,
            kind=kind,
            domain=_normalize_domain(domain),
            status=status,
            created_at=created_at,
        )

    def mark_run_running(self, run_id: int, org_id: int) -> PlatformRun | None:
        started_at = _now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE platform_runs
                SET status = 'running', started_at = ?
                WHERE id = ? AND org_id = ?
                """,
                (started_at, run_id, org_id),
            )
            row = conn.execute("SELECT * FROM platform_runs WHERE id = ? AND org_id = ?", (run_id, org_id)).fetchone()
        return self._row_run(row) if row else None

    def complete_run(
        self,
        run_id: int,
        org_id: int,
        *,
        score: int | None = None,
        band: str = "",
        external_run_id: str = "",
        result_summary: str = "",
    ) -> PlatformRun | None:
        completed_at = _now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE platform_runs
                SET status = 'completed',
                    score = ?,
                    band = ?,
                    external_run_id = ?,
                    error = '',
                    result_summary = ?,
                    completed_at = ?
                WHERE id = ? AND org_id = ?
                """,
                (score, band, external_run_id, result_summary, completed_at, run_id, org_id),
            )
            row = conn.execute("SELECT * FROM platform_runs WHERE id = ? AND org_id = ?", (run_id, org_id)).fetchone()
        return self._row_run(row) if row else None

    def fail_run(self, run_id: int, org_id: int, *, error: str) -> PlatformRun | None:
        completed_at = _now_iso()
        with self._connect() as conn:
            conn.execute(
                """
                UPDATE platform_runs
                SET status = 'failed',
                    error = ?,
                    completed_at = ?
                WHERE id = ? AND org_id = ?
                """,
                (error[:1000], completed_at, run_id, org_id),
            )
            row = conn.execute("SELECT * FROM platform_runs WHERE id = ? AND org_id = ?", (run_id, org_id)).fetchone()
        return self._row_run(row) if row else None

    def list_runs(self, org_id: int, *, limit: int = 12, kind: str = "") -> list[PlatformRun]:
        params: list[object] = [org_id]
        kind_filter = ""
        if kind:
            kind_filter = "AND kind = ?"
            params.append(kind)
        params.append(limit)
        with self._connect() as conn:
            rows = conn.execute(
                f"""
                SELECT * FROM platform_runs
                WHERE org_id = ?
                {kind_filter}
                ORDER BY created_at DESC, id DESC
                LIMIT ?
                """,
                tuple(params),
            ).fetchall()
        return [self._row_run(row) for row in rows]

    def _row_user(self, row: sqlite3.Row) -> PlatformUser:
        return PlatformUser(
            user_id=int(row["id"]),
            email=row["email"],
            email_domain=row["email_domain"],
            created_at=row["created_at"],
        )

    def _row_org(self, row: sqlite3.Row) -> Organization:
        return Organization(
            org_id=int(row["id"]),
            name=row["name"],
            email_domain=row["email_domain"],
            slug=row["slug"],
            created_at=row["created_at"],
        )

    def _row_domain(self, row: sqlite3.Row) -> VerifiedDomain:
        return VerifiedDomain(
            domain_id=int(row["id"]),
            org_id=int(row["org_id"]),
            domain=row["domain"],
            status=row["status"],
            verify_token=row["verify_token"],
            verify_method=row["verify_method"] or "",
            verified_at=row["verified_at"],
            created_at=row["created_at"],
        )

    def _row_prompt(self, row: sqlite3.Row) -> OrgPrompt:
        return OrgPrompt(
            prompt_id=int(row["id"]),
            org_id=int(row["org_id"]),
            external_id=row["external_id"],
            query_text=row["query_text"],
            query_class=row["query_class"],
            keyword_topic=row["keyword_topic"],
            persona=row["persona"],
            country=row["country"],
        )

    def _row_run(self, row: sqlite3.Row) -> PlatformRun:
        return PlatformRun(
            run_id=int(row["id"]),
            org_id=int(row["org_id"]),
            kind=row["kind"],
            domain=row["domain"],
            status=row["status"],
            score=int(row["score"]) if row["score"] is not None else None,
            band=row["band"] or "",
            external_run_id=row["external_run_id"] or "",
            error=row["error"] or "",
            result_summary=row["result_summary"] or "",
            created_at=row["created_at"],
            started_at=row["started_at"],
            completed_at=row["completed_at"],
        )
