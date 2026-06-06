#!/usr/bin/env python3
"""Seed Gestion Velora workspace for local platform dev (optional DNS skip)."""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

# Allow running from repo root without install
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from geo_optimizer.saas.service import PlatformService
from geo_optimizer.saas.store import PlatformStore

VELORA_EMAIL = "info@gestionvelora.com"
VELORA_WEBSITE = "www.gestionvelora.com"
VELORA_APEX = "gestionvelora.com"
DEFAULT_PASSWORD = "ChangeMe-Velora-2026!"


def main() -> int:
    parser = argparse.ArgumentParser(description="Seed Gestion Velora platform workspace")
    default_db = os.path.join(os.path.dirname(__file__), "..", "data", "platform.db")
    parser.add_argument("--db", default=default_db, help="Path to platform.db")
    parser.add_argument("--password", default=os.environ.get("VELORA_PLATFORM_PASSWORD", DEFAULT_PASSWORD))
    parser.add_argument("--skip-verify", action="store_true", help="Mark www domain verified (local dev only)")
    parser.add_argument("--import-prompts", action="store_true", help="Load examples/gestionvelora/benchmark-prompts.json")
    args = parser.parse_args()

    store = PlatformStore(Path(args.db))
    service = PlatformService(store)

    try:
        out = service.register(
            email=VELORA_EMAIL,
            password=args.password,
            org_name="Gestion Velora",
        )
        print(f"Created account: {VELORA_EMAIL}")
    except ValueError as exc:
        if "already exists" not in str(exc):
            raise
        out = service.login(email=VELORA_EMAIL, password=args.password)
        print(f"Logged in existing account: {VELORA_EMAIL}")

    token = out["session"]["token"]
    print(f"Session token (Bearer): {token[:16]}...")

    for domain in (VELORA_WEBSITE,):
        try:
            info = service.add_website_domain(token, domain)
            print(f"Added domain: {domain}")
            if args.skip_verify:
                domain_id = info["domain"]["domain_id"]
                store.mark_domain_verified(domain_id, method="dev-seed")
                print(f"Marked verified (dev): {domain}")
        except ValueError as exc:
            print(f"Domain {domain}: {exc}")

    if args.import_prompts:
        import json

        path = Path(__file__).parent.parent / "examples" / "gestionvelora" / "benchmark-prompts.json"
        prompts = json.loads(path.read_text(encoding="utf-8")).get("prompts", [])
        for item in prompts:
            service.add_prompt(
                token,
                query_text=item["query_text"],
                external_id=item.get("prompt_id", ""),
                query_class=item.get("query_class", ""),
                keyword_topic=item.get("keyword_topic", ""),
            )
        print(f"Imported {len(prompts)} prompts")

    print("\nNext:")
    print("  geo-web  →  http://localhost:8000/platform")
    print(f"  Login: {VELORA_EMAIL}")
    print("  Benchmark answers: examples/gestionvelora/benchmark-answers.json")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
