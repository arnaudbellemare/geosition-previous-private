"""Deployment entrypoint for FastAPI auto-detection."""

from __future__ import annotations

from geo_optimizer.web.app import app

__all__ = ["app"]
