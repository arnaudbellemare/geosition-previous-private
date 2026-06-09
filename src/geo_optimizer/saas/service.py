"""Platform business logic: workspace, verify, audit, benchmark."""

from __future__ import annotations

import os
from dataclasses import asdict
from pathlib import Path
from urllib.parse import urlparse

from geo_optimizer.core.audit import run_full_audit
from geo_optimizer.core.benchmark.runner import run_domain_benchmark
from geo_optimizer.core.benchmark.store import BenchmarkStore
from geo_optimizer.core.collection.normalize import batch_from_dict, batch_to_benchmark_answers
from geo_optimizer.core.monitor import normalize_monitor_domain
from geo_optimizer.saas.auth import login_user, register_user, resolve_session
from geo_optimizer.saas.domain_verify import (
    dns_verify_hostname,
    generate_verify_token,
    https_verify_url,
    verify_domain,
)
from geo_optimizer.saas.models import PlatformDashboard


class PlatformService:
    """Orchestrates tenant operations on top of PlatformStore."""

    def __init__(self, store=None):
        if store is None:
            from geo_optimizer.storage.platform import get_platform_store

            store = get_platform_store()
        self.store = store

    def register(self, *, email: str, password: str, org_name: str = "") -> dict:
        user, org, session = register_user(self.store, email=email, password=password, org_name=org_name)
        return {
            "user": asdict(user),
            "organization": asdict(org),
            "session": {"token": session.token, "expires_at": session.expires_at},
        }

    def login(self, *, email: str, password: str) -> dict:
        user, org, session = login_user(self.store, email=email, password=password)
        return {
            "user": asdict(user),
            "organization": asdict(org),
            "session": {"token": session.token, "expires_at": session.expires_at},
        }

    def logout(self, token: str) -> None:
        self.store.delete_session(token)

    def require_session(self, token: str) -> tuple:
        resolved = resolve_session(self.store, token)
        if resolved is None:
            raise PermissionError("Invalid or expired session")
        return resolved

    def dashboard(self, token: str) -> PlatformDashboard:
        user, org = self.require_session(token)
        domains = self.store.list_domains(org.org_id)
        verified = [d for d in domains if d.status == "verified"]
        primary = verified[0].domain if verified else (domains[0].domain if domains else "")
        return PlatformDashboard(
            organization=org,
            user=user,
            domains=domains,
            competitors=self.store.list_competitors(org.org_id),
            prompts=self.store.list_prompts(org.org_id),
            recent_benchmarks=self.store.list_benchmark_runs(org.org_id),
            recent_runs=self.store.list_runs(org.org_id),
            primary_verified_domain=primary,
        )

    def add_website_domain(self, token: str, domain: str) -> dict:
        """Register website domain; must align with workspace email domain."""
        user, org = self.require_session(token)
        normalized = self._normalize_domain(domain)
        if not self._domain_allowed_for_org(normalized, org.email_domain):
            raise ValueError(
                f"Website domain must match your work email domain ({org.email_domain}), "
                f"e.g. {org.email_domain} or www.{org.email_domain}. You entered {normalized}."
            )
        verify_token = generate_verify_token()
        record = self.store.add_domain(org.org_id, normalized, verify_token)
        return {
            "domain": asdict(record),
            "dns_host": dns_verify_hostname(normalized),
            "dns_value": f"geo-verify={verify_token}",
            "https_url": https_verify_url(normalized),
            "https_body": f"geo-verify={verify_token}",
        }

    def check_domain_verification(self, token: str, domain_id: int, *, method: str = "dns") -> dict:
        user, org = self.require_session(token)
        record = self.store.get_domain(domain_id, org.org_id)
        if record is None:
            raise ValueError("Domain not found")
        ok, message = verify_domain(record.domain, record.verify_token, method=method)
        if ok:
            record = self.store.mark_domain_verified(record.domain_id, method=method)
        return {"verified": ok, "message": message, "domain": asdict(record) if record else {}}

    def add_competitor(self, token: str, domain: str) -> dict:
        user, org = self.require_session(token)
        self._require_any_verified_domain(org.org_id)
        comp = self.store.add_competitor(org.org_id, domain)
        return asdict(comp)

    def add_prompt(
        self,
        token: str,
        *,
        query_text: str,
        external_id: str = "",
        query_class: str = "",
        keyword_topic: str = "",
    ) -> dict:
        user, org = self.require_session(token)
        self._require_any_verified_domain(org.org_id)
        prompt = self.store.add_prompt(
            org.org_id,
            external_id=external_id,
            query_text=query_text,
            query_class=query_class,
            keyword_topic=keyword_topic,
        )
        return asdict(prompt)

    def run_site_audit(self, token: str, domain: str) -> dict:
        """GEO audit for verified domain homepage."""
        user, org = self.require_session(token)
        normalized = self._normalize_domain(domain)
        self._require_verified(org.org_id, normalized)
        url = normalize_monitor_domain(normalized)
        run = self.store.create_run(org.org_id, kind="audit", domain=normalized)
        self.store.mark_run_running(run.run_id, org.org_id)
        try:
            result = run_full_audit(url, use_cache=True)
        except Exception as exc:
            self.store.fail_run(run.run_id, org.org_id, error=str(exc))
            raise

        summary = f"{len(result.recommendations[:15])} priority recommendations"
        if result.error:
            completed = self.store.fail_run(run.run_id, org.org_id, error=result.error)
        else:
            completed = self.store.complete_run(
                run.run_id,
                org.org_id,
                score=result.score,
                band=result.band,
                result_summary=summary,
            )
        return {
            "url": result.url,
            "score": result.score,
            "band": result.band,
            "error": result.error,
            "recommendations": result.recommendations[:15],
            "run": asdict(completed) if completed else {},
        }

    def run_benchmark(
        self,
        token: str,
        *,
        domain: str,
        answers_payload: dict | list,
    ) -> dict:
        """Run domain benchmark from canonical or legacy answers JSON."""
        user, org = self.require_session(token)
        normalized = self._normalize_domain(domain)
        self._require_verified(org.org_id, normalized)

        if isinstance(answers_payload, list):
            payload = {"answers": answers_payload}
        else:
            payload = answers_payload

        batch = batch_from_dict(payload)
        answer_rows = batch_to_benchmark_answers(batch)
        if not answer_rows:
            raise ValueError("No valid answers in payload")

        competitors = [c.domain for c in self.store.list_competitors(org.org_id)]
        from geo_optimizer.storage.paths import resolve_benchmark_db_path

        run = self.store.create_run(org.org_id, kind="benchmark", domain=normalized)
        self.store.mark_run_running(run.run_id, org.org_id)
        bench_db = os.environ.get("GEO_BENCHMARK_DB")
        benchmark_store = BenchmarkStore(Path(bench_db) if bench_db else resolve_benchmark_db_path())
        try:
            result = run_domain_benchmark(
                normalized,
                competitors=competitors,
                answers=answer_rows,
                audit_url=normalize_monitor_domain(normalized),
                use_cache=True,
                store=benchmark_store,
            )
        except Exception as exc:
            self.store.fail_run(run.run_id, org.org_id, error=str(exc))
            raise
        link = self.store.link_benchmark_run(
            org.org_id,
            domain=normalized,
            benchmark_run_id=result.run_id,
            benchmark_score=result.benchmark_score,
            band=result.band,
            run_at=result.run_at,
        )
        completed = self.store.complete_run(
            run.run_id,
            org.org_id,
            score=result.benchmark_score,
            band=result.band,
            external_run_id=str(result.run_id),
            result_summary=(result.executive_summary or "")[:1000],
        )
        return {
            "benchmark": {
                "run_id": result.run_id,
                "score": result.benchmark_score,
                "band": result.band,
                "executive_summary": result.executive_summary,
                "task_gaps": [asdict(g) for g in result.task_gaps[:5]],
                "matrix_rows": [asdict(r) for r in result.competitor_matrix.rows],
            },
            "link": asdict(link),
            "run": asdict(completed) if completed else {},
        }

    def list_runs(self, token: str, *, kind: str = "") -> dict:
        """Return recent durable platform run records for the current workspace."""
        user, org = self.require_session(token)
        return {"runs": [asdict(run) for run in self.store.list_runs(org.org_id, kind=kind)]}

    def citation_share_summary(self, token: str, *, domain: str = "") -> dict:
        """Return latest AI-answer monitoring summary for a verified domain."""
        user, org = self.require_session(token)
        normalized = self._normalize_domain(domain or self._primary_domain(org.org_id))
        if not normalized:
            raise ValueError("Add and verify a domain before viewing citation share.")
        self._require_verified(org.org_id, normalized)

        from geo_optimizer.storage.paths import resolve_benchmark_db_path

        bench_db = os.environ.get("GEO_BENCHMARK_DB")
        benchmark_store = BenchmarkStore(Path(bench_db) if bench_db else resolve_benchmark_db_path())
        summary = benchmark_store.get_latest_citation_share_summary(normalized)
        if summary is None:
            return {
                "domain": normalized,
                "has_data": False,
                "message": "Run an AI benchmark to start monitoring citation share.",
            }
        return {
            "has_data": True,
            "summary": asdict(summary),
        }

    def _require_verified(self, org_id: int, domain: str) -> None:
        for record in self.store.list_domains(org_id):
            if record.domain == domain and record.status == "verified":
                return
        raise ValueError(f"Domain {domain} is not verified. Complete DNS or HTTPS verification first.")

    def _require_any_verified_domain(self, org_id: int) -> None:
        """Workspace features need at least one verified domain on the work email."""
        for record in self.store.list_domains(org_id):
            if record.status == "verified":
                return
        raise ValueError(
            "Verify your work-email domain before using standings, citations, audits, or benchmarks."
        )

    def _primary_domain(self, org_id: int) -> str:
        """Return the first verified domain, falling back to the first added domain."""
        domains = self.store.list_domains(org_id)
        for record in domains:
            if record.status == "verified":
                return record.domain
        return domains[0].domain if domains else ""

    def _normalize_domain(self, domain: str) -> str:
        raw = domain.strip().lower()
        if raw.startswith(("http://", "https://")):
            return (urlparse(raw).hostname or raw).lower()
        return raw.split("/")[0].split(":")[0]

    @staticmethod
    def _domain_allowed_for_org(domain: str, email_domain: str) -> bool:
        """Allow apex, www, or other subdomains of the workspace email domain."""
        if domain == email_domain:
            return True
        if domain == f"www.{email_domain}":
            return True
        return domain.endswith(f".{email_domain}")
