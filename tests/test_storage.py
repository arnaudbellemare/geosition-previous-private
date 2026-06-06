"""Tests for storage tier configuration."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from geo_optimizer.storage.artifacts import LocalArtifactStore, get_artifact_store
from geo_optimizer.storage.paths import resolve_collection_home, resolve_data_dir, resolve_platform_db_path
from geo_optimizer.storage.platform import get_platform_store


def test_resolve_data_dir_repo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    data = tmp_path / "data"
    data.mkdir()
    monkeypatch.setenv("GEO_DATA_DIR", str(data))
    assert resolve_data_dir() == data
    assert resolve_platform_db_path() == data / "platform.db"


def test_local_artifact_store_uri(tmp_path):
    store = LocalArtifactStore(tmp_path / "collection")
    uri = store.save_json("orgs/test/raw/run1/file.json", {"ok": True}, run_id="run1")
    assert uri.startswith("file://")
    loaded = json.loads(store.read_text(uri))
    assert loaded["ok"] is True


def test_get_artifact_store_defaults_local():
    store = get_artifact_store()
    assert store.scheme == "file"


def test_get_artifact_store_s3_requires_config(monkeypatch):
    monkeypatch.setenv("GEO_ARTIFACT_BACKEND", "s3")
    monkeypatch.delenv("GEO_S3_BUCKET", raising=False)
    with pytest.raises(RuntimeError, match="GEO_S3"):
        get_artifact_store()


def test_platform_store_sqlite_default(tmp_path, monkeypatch):
    monkeypatch.setenv("GEO_DATA_DIR", str(tmp_path))
    monkeypatch.setenv("GEO_PLATFORM_BACKEND", "sqlite")
    store = get_platform_store()
    from geo_optimizer.saas.store import PlatformStore

    assert isinstance(store, PlatformStore)
    assert store.db_path == tmp_path / "platform.db"
