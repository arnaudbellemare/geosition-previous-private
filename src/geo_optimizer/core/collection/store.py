"""Persist raw collection payloads before normalization."""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from geo_optimizer.storage.paths import resolve_collection_home

COLLECTION_HOME = resolve_collection_home()
PARSER_VERSION = "1.0.0"


def _now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()


def new_collection_run_id() -> str:
    """Generate a unique collection run identifier."""
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    return f"{stamp}-{uuid4().hex[:8]}"


class CollectionArtifactStore:
    """Filesystem store for raw API/scrape responses and rendered evidence."""

    def __init__(self, base_dir: Path | None = None, *, org_slug: str = "default"):
        self.org_slug = org_slug
        self.base_dir = base_dir or COLLECTION_HOME
        self.base_dir.mkdir(parents=True, exist_ok=True)
        try:
            from geo_optimizer.storage.artifacts import get_artifact_store

            self._remote = get_artifact_store()
            if self._remote.scheme != "s3":
                self._remote = None
        except Exception:
            self._remote = None

    def run_dir(self, run_id: str) -> Path:
        path = self.base_dir / "raw" / run_id
        path.mkdir(parents=True, exist_ok=True)
        return path

    def save_raw(
        self,
        run_id: str,
        *,
        provider: str,
        prompt_id: str,
        payload: object,
        suffix: str = "json",
    ) -> str:
        """Save raw payload; return relative path from collection home."""
        directory = self.run_dir(run_id)
        safe_id = prompt_id or "prompt"
        filename = f"{provider}_{safe_id}.{suffix}"
        path = directory / filename
        if suffix == "json":
            path.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
        else:
            path.write_text(str(payload), encoding="utf-8")
        rel = str(path.relative_to(self.base_dir))
        if self._remote is not None:
            uri = self._remote.save_raw_collection(
                run_id,
                org_slug=self.org_slug,
                provider=provider,
                prompt_id=prompt_id,
                payload=payload,
            )
            return uri
        return rel

    def save_rendered_html(self, run_id: str, provider: str, prompt_id: str, html: str) -> str:
        """Store rendered HTML evidence from browser lane."""
        directory = self.run_dir(run_id)
        path = directory / f"{provider}_{prompt_id or 'prompt'}.html"
        path.write_text(html, encoding="utf-8")
        return str(path.relative_to(self.base_dir))
