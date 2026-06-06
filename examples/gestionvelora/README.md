# Gestion Velora — platform & benchmark examples

**Workspace email:** `info@gestionvelora.com`
**Website:** `www.gestionvelora.com` (or apex `gestionvelora.com`)
**Email domain:** `gestionvelora.com`

## Platform setup

```bash
cp .env.storage.example .env.storage   # optional
export GEO_DATA_DIR=./data GEO_USE_REPO_DATA=1
pip install -e ".[web]"
geo-web
```

Storage tiers: see `docs/STORAGE.md` (SQLite + `data/collection/` MVP; Supabase + Fil One S3 for production).

1. Open http://localhost:8000/platform/register
2. Register with **info@gestionvelora.com** and your password
3. On the dashboard, add website **www.gestionvelora.com** (or `gestionvelora.com`)
4. Verify ownership:
   - **DNS:** TXT on `_geo-verify.gestionvelora.com` with the value shown in the UI, or
   - **HTTPS:** publish `https://www.gestionvelora.com/.well-known/geo-verify.txt` (or on apex) with the same token line
5. Add competitors, then paste answers from `benchmark-answers.json` and run benchmark

## CLI benchmark (after verification in platform, or local dev)

```bash
geo benchmark run gestionvelora.com \
  --competitor rivala.example \
  --answers-file examples/gestionvelora/benchmark-answers.json
```

Use domain `gestionvelora.com` or `www.gestionvelora.com` consistently; citation matching normalizes to hostnames.

## Collect pipeline (when API keys are set)

```bash
geo benchmark collect run gestionvelora.com \
  --prompts-file examples/gestionvelora/benchmark-prompts.json \
  --provider perplexity \
  --output /tmp/gestionvelora-answers.json
```

## Audit homepage

```bash
geo audit --url https://www.gestionvelora.com
```
