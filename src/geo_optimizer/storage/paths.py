"""Resolve data directories for MVP (repo data/) vs production paths."""

from __future__ import annotations

import os
from pathlib import Path

from geo_optimizer.models.config import GEO_OPTIMIZER_HOME


def resolve_data_dir() -> Path:
    """Primary data root: GEO_DATA_DIR, else ./data if present, else ~/.geo-optimizer."""
    explicit = os.environ.get("GEO_DATA_DIR", "").strip()
    if explicit:
        path = Path(explicit)
        path.mkdir(parents=True, exist_ok=True)
        return path

    if os.environ.get("VERCEL", "").strip().lower() in ("1", "true", "yes"):
        path = Path(os.environ.get("TMPDIR", "/tmp")) / "geosition"
        path.mkdir(parents=True, exist_ok=True)
        return path

    cwd_data = Path.cwd() / "data"
    if cwd_data.is_dir() or os.environ.get("GEO_USE_REPO_DATA", "").lower() in ("1", "true", "yes"):
        cwd_data.mkdir(parents=True, exist_ok=True)
        return cwd_data

    GEO_OPTIMIZER_HOME.mkdir(parents=True, exist_ok=True)
    return GEO_OPTIMIZER_HOME


def resolve_collection_home() -> Path:
    """Collection artifacts: under data dir when MVP, or override via GEO_COLLECTION_HOME."""
    override = os.environ.get("GEO_COLLECTION_HOME", "").strip()
    if override:
        path = Path(override)
        path.mkdir(parents=True, exist_ok=True)
        return path
    path = resolve_data_dir() / "collection"
    path.mkdir(parents=True, exist_ok=True)
    return path


def resolve_platform_db_path() -> Path:
    """Platform SQLite path under data dir."""
    override = os.environ.get("GEO_PLATFORM_DB", "").strip()
    if override:
        return Path(override)
    return resolve_data_dir() / "platform.db"


def resolve_benchmark_db_path() -> Path:
    """Benchmark SQLite path under data dir."""
    override = os.environ.get("GEO_BENCHMARK_DB", "").strip()
    if override:
        return Path(override)
    return resolve_data_dir() / "benchmark.db"


def s3_object_key(
    *,
    org_slug: str,
    run_id: str,
    filename: str,
    category: str = "raw",
) -> str:
    """Canonical S3 key for Fil One / S3-compatible storage."""
    safe_org = org_slug.strip().lower().replace(" ", "-")
    safe_run = run_id.strip().replace("/", "-")
    return f"orgs/{safe_org}/{category}/{safe_run}/{filename}"
