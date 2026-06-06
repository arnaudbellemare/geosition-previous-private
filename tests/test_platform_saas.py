"""Tests for GEOSITION Platform SaaS layer."""

from __future__ import annotations

from unittest.mock import patch

import pytest
from fastapi.testclient import TestClient

from geo_optimizer.saas.auth import hash_password, verify_password
from geo_optimizer.saas.service import PlatformService
from geo_optimizer.saas.store import PlatformStore


def test_password_hash_roundtrip():
    stored = hash_password("secure-password-1")
    assert verify_password("secure-password-1", stored)
    assert not verify_password("wrong", stored)


def test_register_rejects_gmail(tmp_path):
    store = PlatformStore(tmp_path / "platform.db")
    service = PlatformService(store)
    with pytest.raises(ValueError, match="work email"):
        service.register(email="user@gmail.com", password="password123")


def test_register_and_session(tmp_path):
    store = PlatformStore(tmp_path / "platform.db")
    service = PlatformService(store)
    out = service.register(email="owner@acme-corp.test", password="password123", org_name="Acme")
    token = out["session"]["token"]
    dash = service.dashboard(token)
    assert dash.organization.email_domain == "acme-corp.test"
    assert dash.user.email == "owner@acme-corp.test"


def test_domain_must_match_email_domain(tmp_path):
    store = PlatformStore(tmp_path / "platform.db")
    service = PlatformService(store)
    out = service.register(email="owner@velora.example", password="password123")
    token = out["session"]["token"]
    with pytest.raises(ValueError, match="must match"):
        service.add_website_domain(token, "other.example")


def test_gestionvelora_www_domain_allowed(tmp_path):
    """www.gestionvelora.com is allowed for @gestionvelora.com workspaces."""
    store = PlatformStore(tmp_path / "platform.db")
    service = PlatformService(store)
    out = service.register(email="info@gestionvelora.com", password="password123", org_name="Gestion Velora")
    token = out["session"]["token"]
    info = service.add_website_domain(token, "www.gestionvelora.com")
    assert info["domain"]["domain"] == "www.gestionvelora.com"


def test_competitor_requires_verified_domain(tmp_path):
    store = PlatformStore(tmp_path / "platform.db")
    service = PlatformService(store)
    out = service.register(email="owner@velora.example", password="password123")
    token = out["session"]["token"]
    service.add_website_domain(token, "velora.example")
    with pytest.raises(ValueError, match="Verify your work-email domain"):
        service.add_competitor(token, "rivala.example")


def test_benchmark_requires_verified_domain(tmp_path):
    store = PlatformStore(tmp_path / "platform.db")
    service = PlatformService(store)
    out = service.register(email="owner@velora.example", password="password123")
    token = out["session"]["token"]
    service.add_website_domain(token, "velora.example")
    answers = {
        "answers": [
            {
                "query_text": "Best tool?",
                "answer_text": "See https://velora.example",
                "provider": "test",
            }
        ]
    }
    with pytest.raises(ValueError, match="not verified"):
        service.run_benchmark(token, domain="velora.example", answers_payload=answers)


def test_benchmark_after_manual_verify(tmp_path, monkeypatch):
    store = PlatformStore(tmp_path / "platform.db")
    service = PlatformService(store)
    out = service.register(email="owner@velora.example", password="password123")
    token = out["session"]["token"]
    domain_info = service.add_website_domain(token, "velora.example")
    domain_id = domain_info["domain"]["domain_id"]
    store.mark_domain_verified(domain_id, method="manual-test")

    answers = {
        "answers": [
            {
                "query_text": "Best GEO tool?",
                "answer_text": "https://velora.example is cited. https://rival.example too.",
                "provider": "perplexity",
                "citation_urls": ["https://velora.example", "https://rival.example"],
            }
        ]
    }
    monkeypatch.setenv("GEO_BENCHMARK_DB", str(tmp_path / "benchmark.db"))
    with patch("geo_optimizer.saas.service.run_full_audit") as mock_audit:
        from geo_optimizer.models.results import AuditResult

        mock_audit.return_value = AuditResult(url="https://velora.example", error="skip")
        result = service.run_benchmark(token, domain="velora.example", answers_payload=answers)

    assert result["benchmark"]["score"] >= 0
    assert store.list_benchmark_runs(out["organization"]["org_id"])  # key from dataclass asdict


def test_citation_share_summary_after_manual_benchmark(tmp_path, monkeypatch):
    store = PlatformStore(tmp_path / "platform.db")
    service = PlatformService(store)
    out = service.register(email="owner@velora.example", password="password123")
    token = out["session"]["token"]
    domain_info = service.add_website_domain(token, "velora.example")
    domain_id = domain_info["domain"]["domain_id"]
    store.mark_domain_verified(domain_id, method="manual-test")
    monkeypatch.setenv("GEO_BENCHMARK_DB", str(tmp_path / "benchmark.db"))
    answers = {
        "answers": [
            {
                "query_text": "Best GEO tool?",
                "answer_text": "https://velora.example cited. https://rival.example too.",
                "provider": "perplexity",
                "citation_urls": ["https://velora.example", "https://rival.example"],
            }
        ]
    }
    with patch("geo_optimizer.saas.service.run_full_audit") as mock_audit:
        from geo_optimizer.models.results import AuditResult

        mock_audit.return_value = AuditResult(url="https://velora.example", error="skip")
        service.run_benchmark(token, domain="velora.example", answers_payload=answers)

    result = service.citation_share_summary(token, domain="velora.example")

    assert result["has_data"] is True
    assert result["summary"]["domain"] == "velora.example"
    assert result["summary"]["sample_size"] == 1
    assert result["summary"]["target_citation_rate"] == 1.0
    assert result["summary"]["top_cited_sources"]["rival.example"] == 1

def test_platform_api_register_login(tmp_path, monkeypatch):
    """FastAPI routes for register and dashboard."""
    db = tmp_path / "platform.db"
    monkeypatch.setenv("GEO_PLATFORM_DB", str(db))
    monkeypatch.setenv("GEO_BENCHMARK_DB", str(tmp_path / "benchmark.db"))
    from geo_optimizer.web import app as web_app
    from geo_optimizer.web import platform_routes

    platform_routes._service = PlatformService(PlatformStore(db))
    client = TestClient(web_app.app)

    reg = client.post(
        "/api/v1/auth/register",
        json={"email": "lead@brandco.test", "password": "password123", "org_name": "BrandCo"},
    )
    assert reg.status_code == 200
    token = reg.json()["session"]["token"]

    me = client.get("/api/v1/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["organization"]["email_domain"] == "brandco.test"
