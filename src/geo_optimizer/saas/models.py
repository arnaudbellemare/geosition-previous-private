"""Dataclasses for GEO platform (SaaS) layer."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass
class PlatformUser:
    user_id: int = 0
    email: str = ""
    email_domain: str = ""
    created_at: str = ""


@dataclass
class Organization:
    org_id: int = 0
    name: str = ""
    email_domain: str = ""
    slug: str = ""
    created_at: str = ""


@dataclass
class SessionInfo:
    token: str = ""
    user_id: int = 0
    expires_at: str = ""


@dataclass
class VerifiedDomain:
    domain_id: int = 0
    org_id: int = 0
    domain: str = ""
    status: str = "pending"  # pending | verified
    verify_token: str = ""
    verify_method: str = ""  # dns | https
    verified_at: str | None = None
    created_at: str = ""


@dataclass
class OrgCompetitor:
    competitor_id: int = 0
    org_id: int = 0
    domain: str = ""


@dataclass
class OrgPrompt:
    prompt_id: int = 0
    org_id: int = 0
    external_id: str = ""
    query_text: str = ""
    query_class: str = ""
    keyword_topic: str = ""
    persona: str = ""
    country: str = ""


@dataclass
class OrgBenchmarkLink:
    link_id: int = 0
    org_id: int = 0
    domain: str = ""
    benchmark_run_id: int = 0
    benchmark_score: int = 0
    band: str = ""
    run_at: str = ""


@dataclass
class PlatformRun:
    """Durable platform job/run record for audits, benchmarks, and future collection work."""

    run_id: int = 0
    org_id: int = 0
    kind: str = ""  # audit | benchmark | collection | export
    domain: str = ""
    status: str = "queued"  # queued | running | completed | failed
    score: int | None = None
    band: str = ""
    external_run_id: str = ""
    error: str = ""
    result_summary: str = ""
    created_at: str = ""
    started_at: str | None = None
    completed_at: str | None = None


@dataclass
class PlatformDashboard:
    """Aggregated workspace view for the client UI."""

    organization: Organization = field(default_factory=Organization)
    user: PlatformUser = field(default_factory=PlatformUser)
    domains: list[VerifiedDomain] = field(default_factory=list)
    competitors: list[OrgCompetitor] = field(default_factory=list)
    prompts: list[OrgPrompt] = field(default_factory=list)
    recent_benchmarks: list[OrgBenchmarkLink] = field(default_factory=list)
    recent_runs: list[PlatformRun] = field(default_factory=list)
    primary_verified_domain: str = ""
