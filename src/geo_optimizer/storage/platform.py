"""Platform store factory: SQLite (MVP) or Supabase Postgres (production)."""

from __future__ import annotations

import os
from pathlib import Path
from typing import Union

from geo_optimizer.storage.paths import resolve_platform_db_path

PlatformStoreLike = Union["PlatformStore", "SupabasePlatformStore"]


def get_platform_store(db_path: Path | None = None):
    """Return active platform persistence backend."""
    backend = os.environ.get("GEO_PLATFORM_BACKEND", "sqlite").strip().lower()
    if backend == "supabase":
        from geo_optimizer.saas.supabase_store import SupabasePlatformStore

        return SupabasePlatformStore()
    from geo_optimizer.saas.store import PlatformStore

    path = db_path or resolve_platform_db_path()
    return PlatformStore(path)
