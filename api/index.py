"""Vercel serverless entrypoint for the GEOSITION FastAPI app."""

from __future__ import annotations

from geo_optimizer.web.app import app

__all__ = ["app"]
