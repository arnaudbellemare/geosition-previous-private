"""Supabase PostgREST backend for GEOSITION Platform (production)."""

from __future__ import annotations

import os
from datetime import datetime, timezone
from typing import Any
from urllib.parse import quote

import requests

from geo_optimizer.saas.models import (
    OrgBenchmarkLink,
    OrgCompetitor,
    OrgPrompt,
    Organization,
    PlatformUser,
    SessionInfo,
    VerifiedDomain,
)
from geo_optimizer.saas.store import _normalize_domain, _slugify

_TABLE_USERS = "geo_platform_users"
_TABLE_ORGS = "geo_organizations"
_TABLE_MEMBERSHIPS = "geo_memberships"
_TABLE_SESSIONS = "geo_sessions"
_TABLE_DOMAINS = "geo_verified_domains"
_TABLE_COMPETITORS = "geo_org_competitors"
_TABLE_PROMPTS = "geo_org_prompts"
_TABLE_BENCHMARKS = "geo_org_benchmark_runs"


class SupabasePlatformStore:
    """Platform persistence via Supabase REST (service role). Mirrors PlatformStore API."""

    def __init__(self) -> None:
        base = os.environ.get("SUPABASE_URL", os.environ.get("NEXT_PUBLIC_SUPABASE_URL", "")).rstrip("/")
        key = os.environ.get("SUPABASE_SERVICE_ROLE_KEY", "").strip()
        if not base or not key:
            raise RuntimeError("SUPABASE_URL and SUPABASE_SERVICE_ROLE_KEY are required for Supabase backend")
        self.base_url = f"{base}/rest/v1"
        self.headers = {
            "apikey": key,
            "Authorization": f"Bearer {key}",
            "Content-Type": "application/json",
        }

    def _request(
        self,
        method: str,
        table: str,
        *,
        params: dict[str, str] | None = None,
        json_body: Any = None,
        prefer: str = "return=representation",
    ) -> list[dict]:
        url = f"{self.base_url}/{table}"
        if params:
            query = "&".join(f"{quote(k)}={quote(v)}" for k, v in params.items())
            url = f"{url}?{query}"
        headers = {**self.headers, "Prefer": prefer}
        response = requests.request(method, url, headers=headers, json=json_body, timeout=30)
        if response.status_code >= 400:
            raise RuntimeError(f"Supabase {method} {table} failed: {response.status_code} {response.text[:300]}")
        if not response.text:
            return []
        data = response.json()
        return data if isinstance(data, list) else [data]

    def create_user(self, email: str, email_domain: str, password_hash: str) -> PlatformUser:
        rows = self._request(
            "POST",
            _TABLE_USERS,
            json_body={"email": email, "email_domain": email_domain, "password_hash": password_hash},
        )
        row = rows[0]
        return PlatformUser(
            user_id=int(row["id"]),
            email=row["email"],
            email_domain=row["email_domain"],
            created_at=row["created_at"],
        )

    def get_user_by_email(self, email: str) -> PlatformUser | None:
        rows = self._request("GET", _TABLE_USERS, params={"email": f"eq.{email}", "limit": "1"})
        return self._row_user(rows[0]) if rows else None

    def get_user_by_id(self, user_id: int) -> PlatformUser | None:
        rows = self._request("GET", _TABLE_USERS, params={"id": f"eq.{user_id}", "limit": "1"})
        return self._row_user(rows[0]) if rows else None

    def get_password_hash(self, user_id: int) -> str | None:
        rows = self._request(
            "GET",
            _TABLE_USERS,
            params={"id": f"eq.{user_id}", "select": "password_hash", "limit": "1"},
        )
        return str(rows[0]["password_hash"]) if rows else None

    def create_organization(self, *, name: str, email_domain: str, owner_user_id: int) -> Organization:
        slug = _slugify(email_domain)
        rows = self._request(
            "POST",
            _TABLE_ORGS,
            json_body={"name": name, "email_domain": email_domain, "slug": slug},
        )
        row = rows[0]
        org_id = int(row["id"])
        self._request(
            "POST",
            _TABLE_MEMBERSHIPS,
            json_body={"user_id": owner_user_id, "org_id": org_id, "role": "owner"},
            prefer="return=minimal",
        )
        return Organization(
            org_id=org_id,
            name=row["name"],
            email_domain=row["email_domain"],
            slug=row["slug"],
            created_at=row["created_at"],
        )

    def get_primary_org_for_user(self, user_id: int) -> Organization | None:
        rows = self._request(
            "GET",
            _TABLE_MEMBERSHIPS,
            params={"user_id": f"eq.{user_id}", "select": "org_id,role", "limit": "1"},
        )
        if not rows:
            return None
        org_id = int(rows[0]["org_id"])
        org_rows = self._request("GET", _TABLE_ORGS, params={"id": f"eq.{org_id}", "limit": "1"})
        return self._row_org(org_rows[0]) if org_rows else None

    def create_session(self, user_id: int, token: str, expires_at: str) -> None:
        self._request(
            "POST",
            _TABLE_SESSIONS,
            json_body={"token": token, "user_id": user_id, "expires_at": expires_at},
            prefer="return=minimal",
        )

    def get_session(self, token: str) -> SessionInfo | None:
        rows = self._request("GET", _TABLE_SESSIONS, params={"token": f"eq.{token}", "limit": "1"})
        if not rows:
            return None
        row = rows[0]
        return SessionInfo(token=row["token"], user_id=int(row["user_id"]), expires_at=row["expires_at"])

    def delete_session(self, token: str) -> None:
        self._request("DELETE", _TABLE_SESSIONS, params={"token": f"eq.{token}"}, prefer="return=minimal")

    def add_domain(self, org_id: int, domain: str, verify_token: str) -> VerifiedDomain:
        normalized = _normalize_domain(domain)
        rows = self._request(
            "POST",
            _TABLE_DOMAINS,
            json_body={
                "org_id": org_id,
                "domain": normalized,
                "status": "pending",
                "verify_token": verify_token,
                "verify_method": "dns",
            },
        )
        return self._row_domain(rows[0])

    def list_domains(self, org_id: int) -> list[VerifiedDomain]:
        rows = self._request("GET", _TABLE_DOMAINS, params={"org_id": f"eq.{org_id}", "order": "id.asc"})
        return [self._row_domain(row) for row in rows]

    def get_domain(self, domain_id: int, org_id: int) -> VerifiedDomain | None:
        rows = self._request(
            "GET",
            _TABLE_DOMAINS,
            params={"id": f"eq.{domain_id}", "org_id": f"eq.{org_id}", "limit": "1"},
        )
        return self._row_domain(rows[0]) if rows else None

    def mark_domain_verified(self, domain_id: int, *, method: str) -> VerifiedDomain | None:
        verified_at = datetime.now(timezone.utc).isoformat()
        self._request(
            "PATCH",
            _TABLE_DOMAINS,
            params={"id": f"eq.{domain_id}"},
            json_body={"status": "verified", "verify_method": method, "verified_at": verified_at},
            prefer="return=representation",
        )
        rows = self._request("GET", _TABLE_DOMAINS, params={"id": f"eq.{domain_id}", "limit": "1"})
        return self._row_domain(rows[0]) if rows else None

    def add_competitor(self, org_id: int, domain: str) -> OrgCompetitor:
        normalized = _normalize_domain(domain)
        rows = self._request(
            "POST",
            _TABLE_COMPETITORS,
            json_body={"org_id": org_id, "domain": normalized},
        )
        row = rows[0] if rows else {"id": 0, "domain": normalized}
        return OrgCompetitor(competitor_id=int(row.get("id", 0)), org_id=org_id, domain=normalized)

    def list_competitors(self, org_id: int) -> list[OrgCompetitor]:
        rows = self._request("GET", _TABLE_COMPETITORS, params={"org_id": f"eq.{org_id}", "order": "domain.asc"})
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
        rows = self._request(
            "POST",
            _TABLE_PROMPTS,
            json_body={
                "org_id": org_id,
                "external_id": ext,
                "query_text": query_text,
                "query_class": query_class,
                "keyword_topic": keyword_topic,
                "persona": persona,
                "country": country,
            },
        )
        return self._row_prompt(rows[0])

    def list_prompts(self, org_id: int) -> list[OrgPrompt]:
        rows = self._request("GET", _TABLE_PROMPTS, params={"org_id": f"eq.{org_id}", "order": "id.asc"})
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
        artifact_report_uri: str = "",
    ) -> OrgBenchmarkLink:
        rows = self._request(
            "POST",
            _TABLE_BENCHMARKS,
            json_body={
                "org_id": org_id,
                "domain": _normalize_domain(domain),
                "benchmark_run_id": benchmark_run_id,
                "benchmark_score": benchmark_score,
                "band": band,
                "run_at": run_at,
                "artifact_report_uri": artifact_report_uri,
            },
        )
        row = rows[0]
        return OrgBenchmarkLink(
            link_id=int(row["id"]),
            org_id=org_id,
            domain=row["domain"],
            benchmark_run_id=int(row["benchmark_run_id"]),
            benchmark_score=int(row["benchmark_score"]),
            band=row["band"],
            run_at=row["run_at"],
        )

    def list_benchmark_runs(self, org_id: int, limit: int = 12) -> list[OrgBenchmarkLink]:
        rows = self._request(
            "GET",
            _TABLE_BENCHMARKS,
            params={"org_id": f"eq.{org_id}", "order": "run_at.desc", "limit": str(limit)},
        )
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

    def _row_user(self, row: dict) -> PlatformUser:
        return PlatformUser(
            user_id=int(row["id"]),
            email=row["email"],
            email_domain=row["email_domain"],
            created_at=str(row.get("created_at", "")),
        )

    def _row_org(self, row: dict) -> Organization:
        return Organization(
            org_id=int(row["id"]),
            name=row["name"],
            email_domain=row["email_domain"],
            slug=row["slug"],
            created_at=str(row.get("created_at", "")),
        )

    def _row_domain(self, row: dict) -> VerifiedDomain:
        return VerifiedDomain(
            domain_id=int(row["id"]),
            org_id=int(row["org_id"]),
            domain=row["domain"],
            status=row["status"],
            verify_token=row["verify_token"],
            verify_method=row.get("verify_method") or "",
            verified_at=row.get("verified_at"),
            created_at=str(row.get("created_at", "")),
        )

    def _row_prompt(self, row: dict) -> OrgPrompt:
        return OrgPrompt(
            prompt_id=int(row["id"]),
            org_id=int(row["org_id"]),
            external_id=row.get("external_id", ""),
            query_text=row["query_text"],
            query_class=row.get("query_class", ""),
            keyword_topic=row.get("keyword_topic", ""),
            persona=row.get("persona", ""),
            country=row.get("country", ""),
        )
