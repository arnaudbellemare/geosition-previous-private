# Defensive Security and Quality Audit

## Scan Log / Coverage Checklist

- Current pass started: 2026-06-13.
- Status values: `pending`, `in progress`, `done`, `skipped`.
- Current pass state: all in-scope source, config, docs, templates, tracker frontend/server files, Supabase config, and tests have been reviewed and marked `done` or `skipped`.
- Rule for this pass: every in-scope file below must move from `pending` to `done` or `skipped` with a reason before the audit is complete.

### Fix Pass Status

- Fix pass started: 2026-06-14.
- Implemented fixes for `CUR-001` through `CUR-024` across the Python package, FastAPI platform, GitHub Action, docs/installers, and the `apps/geo-aeo-tracker` app.
- Submodule conversion: `apps/geo-aeo-tracker` was converted from an external git submodule to vendored source in this repository after GitHub rejected pushes to the upstream `danishashko/geo-aeo-tracker` repo.
- Dependency caveat: npm tracker advisories are fixed and `npm audit --audit-level=moderate` reports 0 vulnerabilities. Python dependency manifests now use fixed versions for Python 3.10+ and best-available pins for Python 3.9. The audited 2026 fixed releases for `requests`, `urllib3`, `python-dotenv`, and `starlette` require Python 3.10+, so a fully clean pip-audit on Python 3.9 is not possible without dropping the repository's stated Python 3.9 support.

### Project Understanding

- Project root: `/Users/cno/GEOoptimization`.
- Primary project: Python 3.9+ package `geosition` / `geo_optimizer` for Generative Engine Optimization.
- Primary frameworks/tools: Click CLI, FastAPI web app, MCP server, SQLite storage, optional Supabase/S3 backends, pytest, Ruff, setuptools.
- Secondary Python service: `apps/ai-scraper-api`, a FastAPI API-key-metered AI scraping service using Pydantic settings, httpx, and aiosqlite.
- Vendored tracker app: `apps/geo-aeo-tracker`, a Next.js 16/React 19/TypeScript local-first AI visibility dashboard with API routes for Bright Data, OpenRouter, Gemini, Supabase-backed KV, and scraping helpers.
- Root Node tooling: `package.json` provides `npm run seo:verify` via `scripts/verify-seo-artifacts.ts`; dependency manifests use npm lockfiles.
- Deployment surfaces: Vercel serverless shim `api/index.py`, FastAPI `geo-web`, Dockerfiles, Render/Vercel configs, GitHub Actions, and the Next.js tracker app.
- Key entry points: `geo_optimizer.cli.main:cli`, `geo_optimizer.cli.geosition_cmd:geosition`, `geo_optimizer.web.app:app`, `geo_optimizer.web.cli:main`, `geo_optimizer.mcp.server:main`, `api/index.py`, `apps/ai-scraper-api/src/main.py`, and `apps/geo-aeo-tracker/app/api/*/route.ts`.
- Main untrusted input surfaces: CLI URL/path/options; FastAPI query/form/JSON bodies; browser-facing auth/dashboard forms; MCP tool arguments; Next.js API request bodies; external URLs fetched for audits/SERP/media/site context; prompt/answers JSON files; YAML/JSON skill/config files; install shell scripts; SQLite/Supabase filters; template-rendered HTML.

### Verification Commands Identified

- Python install/dev: `pip install -e ".[dev]"`.
- Python tests: `pytest tests/ -v` or focused `pytest tests/test_platform_saas.py tests/test_geosition_cmd.py -q`.
- Python lint/format: `ruff check src/geo_optimizer/ tests/`; `ruff format src/geo_optimizer/ tests/`.
- Root SEO verifier: `npm run seo:verify`.
- Next.js tracker app: `cd apps/geo-aeo-tracker && npm run lint && npm run build` (subject to dependencies/env).
- AI scraper API: no repo-level test command found yet; audit should verify by reading code and any Docker/requirements config.

### Exclusions

| Path / pattern | Reason |
| --- | --- |
| `node_modules/`, `.venv/`, `apps/**/node_modules/`, `apps/**/.venv/` | Vendored dependencies; dependency posture covered through manifests/lockfiles. |
| `build/`, `dist/`, `*.egg-info/`, `__pycache__/`, `.pytest_cache/`, `.ruff_cache/` | Generated build/cache artifacts. |
| `data/`, `runs/`, `tmp/`, `out/`, `local_cache/` | Runtime/generated audit outputs and local data. |
| `docs/bugs/audit.md` | Living audit output file; excluded from its own checklist. |
| Binary images/icons and compiled translation assets (`*.png`, `*.jpg`, `*.webp`, `*.ico`, `*.mo`, etc.) | Non-source assets. SVG text assets, lockfiles, templates, translations, env examples, and dot-config files are included. |

<details>
<summary>Excluded tracked files (38)</summary>

| File | Reason |
| --- | --- |
| `docs/bugs/audit.md` | Living audit output file; excluded to avoid recursively auditing generated findings. |
| `runs/gestionvelora-2026-04-28/content.json` | Generated/runtime/build/cache artifact or dependency tree. |
| `runs/gestionvelora-2026-04-28/diff-vs-solutioncondo.md` | Generated/runtime/build/cache artifact or dependency tree. |
| `runs/gestionvelora-2026-04-28/github-audit.json` | Generated/runtime/build/cache artifact or dependency tree. |
| `runs/gestionvelora-2026-04-28/links.json` | Generated/runtime/build/cache artifact or dependency tree. |
| `runs/gestionvelora-2026-04-28/orchestrate.json` | Generated/runtime/build/cache artifact or dependency tree. |
| `runs/gestionvelora-2026-04-28/pipeline-cwv.json` | Generated/runtime/build/cache artifact or dependency tree. |
| `runs/gestionvelora-2026-04-28/pipeline-serp.json` | Generated/runtime/build/cache artifact or dependency tree. |
| `runs/gestionvelora-2026-04-28/playbooks.txt` | Generated/runtime/build/cache artifact or dependency tree. |
| `runs/gestionvelora-2026-04-28/readiness-report.html` | Generated/runtime/build/cache artifact or dependency tree. |
| `runs/gestionvelora-2026-04-28/rivalry-laucandrique.md` | Generated/runtime/build/cache artifact or dependency tree. |
| `runs/gestionvelora-2026-04-28/rivalry-solutioncondo.md` | Generated/runtime/build/cache artifact or dependency tree. |
| `src/geo_optimizer/i18n/locales/en/LC_MESSAGES/geo_optimizer.mo` | Binary or compiled asset. |
| `src/geo_optimizer/i18n/locales/it/LC_MESSAGES/geo_optimizer.mo` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/ai-companies.webp` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/apple-touch-icon.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/avatars/agency-owner.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/avatars/content-lead.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/avatars/editor.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/avatars/founder.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/avatars/independent-analyst.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/avatars/operator.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/earn-per-citation.webp` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/favicon-16.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/favicon-32.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/favicon-48.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/favicon-64.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/favicon.ico` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/hero-bg.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/hero-mountain.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/mobile-cta-trees.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/publishers-data.webp` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/terminal-cta-landscape.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/terminal-cta-reference.jpg` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/terminal-cta-scene.jpg` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/terminal-cta-trees-crop.png` | Binary or compiled asset. |
| `src/geo_optimizer/web/templates/platform/assets/terminal-cta-trees.png` | Binary or compiled asset. |
| `apps/geo-aeo-tracker/app/favicon.ico` | Binary or compiled asset. |

</details>

### In-Scope Inventory Summary

Total in-scope source/config/template/test files: 523.

| Status | Files | Area |
| --- | ---: | --- |
| done | 4 | `.agents/` |
| done | 12 | `.github/` |
| done | 5 | `.memoire/` |
| done | 6 | `ai-context/` |
| done | 1 | `api/` |
| done | 14 | `apps/ai-scraper-api/` |
| done | 60 | `apps/geo-aeo-tracker/` |
| done | 3 | `content/` |
| done | 27 | `docs/` |
| done | 7 | `examples/` |
| done | 5 | `plans/` |
| done | 3 | `references/` |
| done | 31 | `root-config-docs` |
| done | 5 | `scripts/` |
| done | 7 | `seo/` |
| done | 10 | `site/` |
| done | 37 | `src/geo_optimizer/cli/` |
| done | 106 | `src/geo_optimizer/core/` |
| done | 3 | `src/geo_optimizer/i18n/` |
| done | 2 | `src/geo_optimizer/mcp/` |
| done | 14 | `src/geo_optimizer/models/` |
| done | 2 | `src/geo_optimizer/root` |
| done | 8 | `src/geo_optimizer/saas/` |
| done | 21 | `src/geo_optimizer/skills/` |
| done | 4 | `src/geo_optimizer/storage/` |
| done | 7 | `src/geo_optimizer/utils/` |
| done | 40 of 41 | `src/geo_optimizer/web/` |
| skipped | 1 of 41 | `src/geo_optimizer/web/` |
| done | 2 | `supabase/` |
| done | 76 | `tests/` |

### Detailed Coverage Checklist

<details open>
<summary>.agents/ (4)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `.agents/skills/improve/SKILL.md` | Reviewed advisory workflow; treated repo text as data, no source-code finding. |
| done | `.agents/skills/improve/references/audit-playbook.md` | Reviewed finding criteria and security handling rules; no repo defect by itself. |
| done | `.agents/skills/improve/references/closing-the-loop.md` | Reviewed plan execution/reconcile guidance; no current-pass finding. |
| done | `.agents/skills/improve/references/plan-template.md` | Reviewed plan template; no current-pass finding. |

</details>

<details open>
<summary>.github/ (12)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `.github/ISSUE_TEMPLATE/bug_report.yml` | Reviewed issue template fields/examples; no current-pass finding. |
| done | `.github/ISSUE_TEMPLATE/config.yml` | Reviewed issue-routing links; no current-pass finding. |
| done | `.github/ISSUE_TEMPLATE/feature_request.yml` | Reviewed feature request template content; no current-pass finding. |
| done | `.github/ISSUE_TEMPLATE/new_audit_check.yml` | Reviewed new-check proposal template; no current-pass finding. |
| done | `.github/PULL_REQUEST_TEMPLATE.md` | Reviewed PR checklist and test/lint guidance; no current-pass finding. |
| done | `.github/actions/geo-audit/action.yml` | Reviewed local composite action, version input validation, audit/report flow, SARIF upload, and score threshold checks; no current-pass finding. |
| done | `.github/dependabot.yml` | Reviewed dependency update config for pip and GitHub Actions; no current-pass finding. |
| done | `.github/workflows/ci.yml` | Reviewed CI matrix, lint/type/audit steps, tracker build, and SEO verifier; see `CUR-022` for missing tracker npm audit coverage. |
| done | `.github/workflows/docker.yml` | Reviewed tag-triggered Docker publish, credentials gates, GHCR permissions, and Docker Hub optional path; no current-pass finding. |
| done | `.github/workflows/geo-audit-example.yml` | Reviewed dogfooding workflow and local action usage; no current-pass finding beyond root `action.yml` finding where relevant. |
| done | `.github/workflows/pages.yml` | Reviewed GitHub Pages build/deploy permissions and docs-to-site preparation; no current-pass finding. |
| done | `.github/workflows/publish.yml` | Reviewed PyPI trusted-publisher release flow and test/build gates; no current-pass finding. |

</details>

<details open>
<summary>.memoire/ (5)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `.memoire/AGENTS.md` | Reviewed design-agent roles; no executable source defect. |
| done | `.memoire/HEARTBEAT.md` | Reviewed design-system heartbeat checklist; no current-pass finding. |
| done | `.memoire/SOUL.md` | Reviewed design direction note; no current-pass finding. |
| done | `.memoire/TOOLS.md` | Reviewed tool permission note; no source-code finding. |
| done | `.memoire/project.json` | Reviewed stale project metadata; no current-pass finding. |

</details>

<details open>
<summary>ai-context/ (6)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `ai-context/chatgpt-custom-gpt.md` | Reviewed AI-agent instructions; score bands align, broader stale wrapper drift covered by `CUR-019`. |
| done | `ai-context/chatgpt-instructions.md` | Reviewed short AI-agent instructions; no separate current-pass finding. |
| done | `ai-context/claude-project.md` | Reviewed AI-agent project context; old `geo-optimizer-skill` install model covered by `CUR-019`. |
| done | `ai-context/cursor.mdc` | Reviewed AI-agent rule file; stale `./geo`/old band guidance noted as docs drift, folded into `CUR-019` unless prioritized separately. |
| done | `ai-context/kiro-steering.md` | Reviewed AI-agent steering file; stale wrapper reference folded into `CUR-019`. |
| done | `ai-context/windsurf.md` | Reviewed AI-agent rule file; stale score-band guidance noted, no separate higher-severity finding. |

</details>

<details open>
<summary>api/ (1)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `api/index.py` | Vercel FastAPI entrypoint imports the app only; production storage selection is deferred to app/store factories. |

</details>

<details open>
<summary>apps/ai-scraper-api/ (14)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `apps/ai-scraper-api/.dockerignore` | Reviewed service packaging exclusions; no current-pass finding. |
| done | `apps/ai-scraper-api/.env.example` | Reviewed placeholder config; admin placeholder is now fail-closed in code. |
| done | `apps/ai-scraper-api/.gitignore` | Reviewed local secret/data exclusions; no current-pass finding. |
| done | `apps/ai-scraper-api/Dockerfile` | Reviewed container entrypoint/deps; no current-pass finding. |
| done | `apps/ai-scraper-api/docker-compose.yml` | Reviewed local deployment surface; no current-pass finding. |
| done | `apps/ai-scraper-api/requirements.txt` | Reviewed dependency manifest; Python dependency audit follow-up covered by `CUR-023`. |
| done | `apps/ai-scraper-api/src/__init__.py` | Empty package marker. |
| done | `apps/ai-scraper-api/src/auth.py` | Reviewed API-key/admin auth; placeholder admin key now fails closed. |
| done | `apps/ai-scraper-api/src/brand.py` | Reviewed parsing helpers; no current-pass finding. |
| done | `apps/ai-scraper-api/src/config.py` | Reviewed settings defaults; admin placeholder mitigated by auth guard. |
| done | `apps/ai-scraper-api/src/main.py` | Reviewed FastAPI routes/CORS/admin key management; no new current-pass finding. |
| done | `apps/ai-scraper-api/src/meter.py` | Reviewed SQLite metering and quota transaction; no current-pass finding. |
| done | `apps/ai-scraper-api/src/providers.py` | Reviewed provider fan-out and error paths; no current-pass finding. |
| done | `apps/ai-scraper-api/src/schemas.py` | Reviewed request/response schemas and limits; no current-pass finding. |

</details>

<details open>
<summary>apps/geo-aeo-tracker/ (60)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `apps/geo-aeo-tracker/.gitignore` | Reviewed ignore rules for env/build artifacts; no current-pass finding. |
| done | `apps/geo-aeo-tracker/CHANGELOG.md` | Reviewed cloud-sync release notes; see `CUR-021` for save-failure mismatch. |
| done | `apps/geo-aeo-tracker/README.md` | Reviewed setup/API/cloud-sync docs; `CUR-001` and `CUR-021` cover cloud-route risks. |
| done | `apps/geo-aeo-tracker/app/api/analyze/route.ts` | Reviewed public OpenRouter proxy route; covered by `CUR-002`. |
| done | `apps/geo-aeo-tracker/app/api/audit/route.ts` | Reviewed direct fetches and checks; see `CUR-003`. |
| done | `apps/geo-aeo-tracker/app/api/brightdata-platforms/route.ts` | Reviewed public Bright Data platform route; covered by `CUR-002`. |
| done | `apps/geo-aeo-tracker/app/api/bulk-sro/route.ts` | Reviewed bulk provider fan-out; covered by `CUR-002`. |
| done | `apps/geo-aeo-tracker/app/api/scrape/route.ts` | Reviewed public Bright Data scraper route; covered by `CUR-002`. |
| done | `apps/geo-aeo-tracker/app/api/serp/route.ts` | Reviewed public SERP route; covered by `CUR-002`. |
| done | `apps/geo-aeo-tracker/app/api/site-context/route.ts` | Reviewed homepage scrape and OpenRouter context route; covered by `CUR-002`. |
| done | `apps/geo-aeo-tracker/app/api/sro-analyze/route.ts` | Reviewed OpenRouter analysis route and broad client-supplied context; covered by `CUR-002`. |
| done | `apps/geo-aeo-tracker/app/api/state/route.ts` | Reviewed cloud KV state route; see `CUR-001`. |
| done | `apps/geo-aeo-tracker/app/api/unlocker/route.ts` | Reviewed public Bright Data unlocker route; covered by `CUR-002`. |
| done | `apps/geo-aeo-tracker/app/demo/page.tsx` | Reviewed demo entrypoint; no current-pass finding. |
| done | `apps/geo-aeo-tracker/app/globals.css` | Reviewed theme/global CSS; no security finding. |
| done | `apps/geo-aeo-tracker/app/layout.tsx` | Reviewed metadata/theme script; constant inline script only. |
| done | `apps/geo-aeo-tracker/app/page.tsx` | Reviewed main entrypoint and demo env gate; no current-pass finding. |
| done | `apps/geo-aeo-tracker/components/dashboard/tabs/aeo-audit-tab.tsx` | Reviewed audit display; direct audit API risk covered by `CUR-003`. |
| done | `apps/geo-aeo-tracker/components/dashboard/tabs/automation-tab-v2.tsx` | Reviewed scheduler/drift alert UI; no current-pass finding. |
| done | `apps/geo-aeo-tracker/components/dashboard/tabs/battlecards-tab.tsx` | Reviewed competitor editing/rendering; no current-pass finding. |
| done | `apps/geo-aeo-tracker/components/dashboard/tabs/citation-opportunities-tab.tsx` | Reviewed URL grouping/CSV export/link rendering; no current-pass finding. |
| done | `apps/geo-aeo-tracker/components/dashboard/tabs/documentation-tab.tsx` | Reviewed in-app docs; API-route auth gaps covered by `CUR-001`/`CUR-002`. |
| done | `apps/geo-aeo-tracker/components/dashboard/tabs/fan-out-tab.tsx` | Reviewed persona prompt UI; no current-pass finding. |
| done | `apps/geo-aeo-tracker/components/dashboard/tabs/niche-explorer-tab.tsx` | Reviewed generated query UI; no current-pass finding. |
| done | `apps/geo-aeo-tracker/components/dashboard/tabs/partner-discovery-tab.tsx` | Reviewed citation domain grouping/CSV export; no current-pass finding. |
| done | `apps/geo-aeo-tracker/components/dashboard/tabs/project-settings-tab.tsx` | Reviewed brand settings/cloud toggle; see `CUR-021`. |
| done | `apps/geo-aeo-tracker/components/dashboard/tabs/prompt-hub-tab.tsx` | Reviewed prompt/tag editing; no current-pass finding. |
| done | `apps/geo-aeo-tracker/components/dashboard/tabs/reputation-sources-tab.tsx` | Reviewed answer normalization/highlighting/link rendering; no unsafe HTML sink found. |
| done | `apps/geo-aeo-tracker/components/dashboard/tabs/sro-analysis-tab.tsx` | Reviewed multi-stage provider calls; public provider route exposure covered by `CUR-002`, grounding-flow defect covered by `CUR-024`. |
| done | `apps/geo-aeo-tracker/components/dashboard/tabs/visibility-analytics-tab.tsx` | Reviewed chart/CSV export; no current-pass finding. |
| done | `apps/geo-aeo-tracker/components/dashboard/types.ts` | Type definitions only; no current-pass finding. |
| done | `apps/geo-aeo-tracker/components/sovereign-dashboard.tsx` | Reviewed workspace state, scheduler, provider calls, and persistence; see `CUR-021`; API route risks covered by `CUR-002`/`CUR-003`. |
| done | `apps/geo-aeo-tracker/eslint.config.mjs` | Reviewed lint configuration; no current-pass finding. |
| done | `apps/geo-aeo-tracker/lib/client/cloud-mode.ts` | Reviewed cloud-mode default-on logic; see `CUR-021`. |
| done | `apps/geo-aeo-tracker/lib/client/sovereign-store.ts` | Reviewed local/cloud persistence abstraction; see `CUR-021`. |
| done | `apps/geo-aeo-tracker/lib/demo-data.ts` | Reviewed deterministic demo data; no current-pass finding. |
| done | `apps/geo-aeo-tracker/lib/server/brightdata-platforms.ts` | Reviewed Bright Data dataset trigger/poll flow; covered by `CUR-002`. |
| done | `apps/geo-aeo-tracker/lib/server/brightdata-scraper.ts` | Reviewed Bright Data scraper trigger/poll/cache/source extraction; covered by `CUR-002`. |
| done | `apps/geo-aeo-tracker/lib/server/gemini-grounding.ts` | Reviewed Gemini grounding provider helper; covered by `CUR-002`. |
| done | `apps/geo-aeo-tracker/lib/server/kv-store.ts` | Reviewed service-role backed KV operations; see `CUR-001`. |
| done | `apps/geo-aeo-tracker/lib/server/openrouter-sro.ts` | Reviewed OpenRouter analysis helper and prompt construction; covered by `CUR-002`. |
| done | `apps/geo-aeo-tracker/lib/server/serp.ts` | Reviewed Bright Data SERP helper; covered by `CUR-002`. |
| done | `apps/geo-aeo-tracker/lib/server/sro-types.ts` | Type declarations only; no current-pass finding. |
| done | `apps/geo-aeo-tracker/lib/server/supabase.ts` | Reviewed service-role Supabase helper; see `CUR-001`. |
| done | `apps/geo-aeo-tracker/lib/server/unlocker.ts` | Reviewed Bright Data web unlocker helper; covered by `CUR-002`. |
| done | `apps/geo-aeo-tracker/next.config.ts` | Reviewed Next config; no current-pass finding. |
| done | `apps/geo-aeo-tracker/package-lock.json` | Reviewed lockfile as dependency manifest companion; no high-confidence advisory recorded offline. |
| done | `apps/geo-aeo-tracker/package.json` | Reviewed scripts/dependencies; no test script for app logic, but CI builds tracker. |
| done | `apps/geo-aeo-tracker/postcss.config.mjs` | Reviewed Tailwind PostCSS config; no current-pass finding. |
| done | `apps/geo-aeo-tracker/public/banner.svg` | Reviewed static SVG; no script/event-handler payload. |
| done | `apps/geo-aeo-tracker/public/file.svg` | Reviewed static SVG; no current-pass finding. |
| done | `apps/geo-aeo-tracker/public/globe.svg` | Reviewed static SVG; no current-pass finding. |
| done | `apps/geo-aeo-tracker/public/next.svg` | Reviewed static SVG; no current-pass finding. |
| done | `apps/geo-aeo-tracker/public/vercel.svg` | Reviewed static SVG; no current-pass finding. |
| done | `apps/geo-aeo-tracker/public/window.svg` | Reviewed static SVG; no current-pass finding. |
| done | `apps/geo-aeo-tracker/scripts/test-pillar.js` | Reviewed feature-presence smoke script; no current-pass finding. |
| done | `apps/geo-aeo-tracker/scripts/test-scraper.js` | Reviewed Bright Data validation script; live-network test intentionally optional. |
| done | `apps/geo-aeo-tracker/supabase/migrations/001_kv_store.sql` | Reviewed single-table cloud KV schema; service-role route risk covered by `CUR-001`. |
| done | `apps/geo-aeo-tracker/tsconfig.json` | Reviewed TypeScript strict/noEmit settings; no current-pass finding. |
| done | `apps/geo-aeo-tracker/vercel.json` | Reviewed minimal Vercel config; no current-pass finding. |

</details>

<details open>
<summary>content/ (3)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `content/articles/03-devto-v4-stable-release.md` | Reviewed draft marketing article and command/package references; historical content is stale but unpublished. |
| done | `content/articles/03-medium-robots-txt-blocking-chatgpt.txt` | Reviewed draft article content and command examples; no current-pass finding. |
| done | `content/published.md` | Reviewed publication tracker; no current-pass finding. |

</details>

<details open>
<summary>docs/ (27)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `docs/GEOSITION_CLI.md` | Reviewed CLI product-flow notes and scoring copy; no current-pass finding. |
| done | `docs/PLATFORM.md` | Reviewed SaaS MVP setup, production storage, password reset delivery, worker token, and API docs; no current-pass finding. |
| done | `docs/POSITIONING.md` | Reviewed platform positioning and roadmap framing; no current-pass finding. |
| done | `docs/ROADMAP.md` | Reviewed release roadmap; no current-pass finding. |
| done | `docs/ai-bots-reference.md` | Reviewed bot reference docs; no current-pass finding. |
| done | `docs/ai-context.md` | Reviewed AI-context distribution docs; no current-pass finding. |
| done | `docs/bugs/e2e-test-2026-04-25.md` | Reviewed historical E2E note; no current-pass finding. |
| done | `docs/ci-cd.md` | Reviewed CI examples; no current-pass finding. |
| done | `docs/geo-audit.md` | Reviewed audit docs and scoring tables; no current-pass finding. |
| done | `docs/geo-coherence.md` | Reviewed coherence command docs; no current-pass finding. |
| done | `docs/geo-diff.md` | Reviewed diff command docs; no current-pass finding. |
| done | `docs/geo-fix.md` | Reviewed fix command docs and write-path guidance; no current-pass finding. |
| done | `docs/geo-history.md` | Reviewed history command docs; no current-pass finding. |
| done | `docs/geo-logs.md` | Reviewed log analyzer docs; no current-pass finding. |
| done | `docs/geo-methods.md` | Reviewed current 47-method docs; no current-pass finding. |
| done | `docs/geo-monitor.md` | Reviewed monitor command docs; no current-pass finding. |
| done | `docs/geo-snapshots.md` | Reviewed snapshots command docs; no current-pass finding. |
| done | `docs/geo-track.md` | Reviewed tracking docs and cron example; no current-pass finding. |
| done | `docs/getting-started.md` | Reviewed setup docs; see `CUR-019` for stale installer behavior. |
| done | `docs/index.md` | Reviewed docs index; no current-pass finding. |
| done | `docs/llms-txt.md` | Reviewed llms.txt docs; no current-pass finding. |
| done | `docs/mcp-server.md` | Reviewed MCP docs and current tool/resource count; no current-pass finding. |
| done | `docs/schema-injector.md` | Reviewed schema docs/templates; no current-pass finding. |
| done | `docs/scoring-rubric.md` | Reviewed canonical score weights and max-total docs; no current-pass finding. |
| done | `docs/skill-roadmap.md` | Reviewed skill roadmap docs; no current-pass finding. |
| done | `docs/skill-system.md` | Reviewed skill system docs; no current-pass finding. |
| done | `docs/troubleshooting.md` | Reviewed troubleshooting docs and command examples; no current-pass finding. |

</details>

<details open>
<summary>examples/ (7)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `examples/benchmark-answers.sample.json` | Reviewed sample benchmark answer payload; no current-pass finding. |
| done | `examples/benchmark-prompts.sample.json` | Reviewed sample prompt payload; no current-pass finding. |
| done | `examples/collected-answers.schema.json` | Reviewed collected answers JSON schema; no current-pass finding. |
| done | `examples/example_plugin.py` | Reviewed example plugin implementation; no current-pass finding. |
| done | `examples/gestionvelora/README.md` | Reviewed example platform/benchmark workflow; no current-pass finding. |
| done | `examples/gestionvelora/benchmark-answers.json` | Reviewed Gestion Velora sample answer payload; no current-pass finding. |
| done | `examples/gestionvelora/benchmark-prompts.json` | Reviewed Gestion Velora sample prompt payload; no current-pass finding. |

</details>

<details open>
<summary>plans/ (5)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `plans/001-weekly-evidence-run-model.md` | Reviewed weekly evidence model plan; no current-pass finding. |
| done | `plans/002-geosition-weekly-report-command.md` | Reviewed weekly-report orchestration plan; no current-pass finding. |
| done | `plans/003-worker-platform-weekly-reports.md` | Reviewed worker/platform report plan; no current-pass finding. |
| done | `plans/004-stabilize-metric-providers.md` | Reviewed metric-provider stabilization plan; no current-pass finding. |
| done | `plans/README.md` | Reviewed plan index/dependencies; no current-pass finding. |

</details>

<details open>
<summary>references/ (3)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `references/ai-bots-list.md` | Reviewed bot reference list; no current-pass finding. |
| done | `references/princeton-geo-methods.md` | Reviewed research-method reference copy; no current-pass finding. |
| done | `references/schema-templates.md` | Reviewed schema template reference; no current-pass finding. |

</details>

<details open>
<summary>root-config-docs (31)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `.dockerignore` | Reviewed Docker context exclusions; no current-pass finding. |
| done | `.env.storage.example` | Reviewed storage/Supabase/S3 placeholder envs; no committed secret values. |
| done | `.geo-optimizer.example.yml` | Reviewed sample project config; no current-pass finding. |
| done | `.gitignore` | Reviewed local secret/cache/runtime exclusions; no current-pass finding. |
| skipped | `.gitmodules` | Removed after audit when `apps/geo-aeo-tracker` was converted from an external submodule to vendored source. |
| done | `.mcp.json` | Reviewed local MCP command config; no secrets or shell interpolation. |
| done | `AGENTS.md` | Reviewed repo-specific agent guidance as repository data; no current-pass finding. |
| done | `CHANGELOG.md` | Reviewed release/history notes and security claims for audit context; no current-pass finding. |
| done | `CONTRIBUTING.md` | Reviewed setup, test, plugin, and release instructions; no current-pass finding. |
| done | `Dockerfile` | Reviewed CLI image build/runtime, non-root user, entrypoint, and healthcheck; no current-pass finding. |
| done | `Dockerfile.web` | Reviewed web image build/runtime, apt install, non-root user, and uvicorn command; no current-pass finding. |
| done | `LICENSE` | MIT license text reviewed; no current-pass finding. |
| done | `README.md` | Reviewed user-facing install/command/API/docs examples; no current-pass finding. |
| done | `SCORING_RUBRIC.md` | Compatibility pointer to docs scoring rubric reviewed; no current-pass finding. |
| done | `SECURITY.md` | Reviewed vulnerability reporting scope and security-architecture claims; no current-pass finding. |
| done | `SKILL.md` | Reviewed root skill/readme content as repository data; no current-pass finding. |
| done | `action.yml` | Reviewed published composite action; see `CUR-017` for warning enforcement drift. |
| done | `assets/logo.svg` | Reviewed static SVG logo; no current-pass finding. |
| done | `install.sh` | Reviewed simple PyPI installer; see `CUR-019` for stale package/install model. |
| done | `keywords.csv` | Reviewed local SEO keyword sample data; no current-pass finding. |
| done | `main.py` | Reviewed deployment entrypoint and `src` path setup; no current-pass finding. |
| done | `package-lock.json` | Reviewed root npm lockfile metadata for script/tooling deps; advisory scan not run in this pass. |
| done | `package.json` | Reviewed root npm scripts/deps/engines; no current-pass finding. |
| done | `pyproject.toml` | Reviewed package metadata, dependencies, entry points, package data, pytest/Ruff/mypy config; see `CUR-023` for dependency audit follow-up. |
| done | `render.yaml` | Reviewed Render blueprint envs and secret sync flag; no current-pass finding. |
| done | `seo-changelog.md` | Reviewed SEO program changelog and stale tactic list; no current-pass finding. |
| done | `skills-lock.json` | Reviewed skill lock metadata; no current-pass finding. |
| done | `tsconfig.json` | Reviewed root TypeScript config for scripts; no current-pass finding. |
| done | `update.sh` | Reviewed simple PyPI upgrade script; see `CUR-019` for stale package/install model. |
| done | `uv.lock` | Reviewed Python lockfile as dependency manifest; advisory scan not run in this pass. |
| done | `vercel.json` | Reviewed Vercel Python function routing; no current-pass finding. |

</details>

<details open>
<summary>scripts/ (5)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `scripts/install-geosition.sh` | Reviewed installer wrapper and profile edit flow; no current-pass finding. |
| done | `scripts/open-localhost.sh` | Reviewed local server opener/port handling; no current-pass finding. |
| done | `scripts/run_geo_site.sh` | Reviewed runbook command orchestration; see `CUR-005`. |
| done | `scripts/seed-gestionvelora-platform.py` | Reviewed local development seed script; no current-pass finding. |
| done | `scripts/verify-seo-artifacts.ts` | Reviewed SEO artifact verifier; no current-pass finding. |

</details>

<details open>
<summary>seo/ (7)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `seo/BACKLOG.md` | Reviewed governance/backlog template; placeholder state is intentional. |
| done | `seo/PR_TEMPLATE.md` | Reviewed SEO/GEO PR checklist; no current-pass finding. |
| done | `seo/README.md` | Reviewed SEO program index/policy; no current-pass finding. |
| done | `seo/audit-issues.json` | Reviewed placeholder issue schema; no current-pass finding. |
| done | `seo/decision-cards.md` | Reviewed decision-card template; no current-pass finding. |
| done | `seo/gsc-dashboard-handbook.md` | Reviewed operator handbook; no current-pass finding. |
| done | `seo/representative-urls.json` | Reviewed placeholder representative URLs; README explicitly says replace before production use. |

</details>

<details open>
<summary>site/ (10)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `site/.well-known/ai.txt` | Reviewed AI crawler permission file; no current-pass finding. |
| done | `site/Gemfile` | Reviewed Jekyll dependency manifest; advisory scan not run in this pass. |
| done | `site/_config.yml` | Reviewed Jekyll config, included crawler assets, and navigation metadata; no current-pass finding. |
| done | `site/_layouts/default.html` | Reviewed Jekyll layout, Liquid variables, JSON-LD snippets, navigation, and links; see `CUR-018` for stale method-count label. |
| done | `site/ai/faq.json` | Reviewed agent-facing FAQ JSON; see `CUR-018` for stale MCP tool count. |
| done | `site/ai/service.json` | Reviewed agent-facing service metadata; no current-pass finding. |
| done | `site/ai/summary.json` | Reviewed agent-facing summary metadata; no current-pass finding. |
| done | `site/index.md` | Reviewed static docs homepage content; no current-pass finding. |
| done | `site/llms.txt` | Reviewed crawler-facing llms.txt content; see `CUR-018` for stale MCP tool count. |
| done | `site/robots.txt` | Reviewed crawler policy and sitemap URL; no current-pass finding. |

</details>

<details open>
<summary>src/geo_optimizer/cli/ (37)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `src/geo_optimizer/cli/__init__.py` | Package marker only; includes required future annotations. |
| done | `src/geo_optimizer/cli/agent_cmd.py` | Reviewed URL validation and generated endpoint write path; follow-up core review queued for generated path constants. |
| done | `src/geo_optimizer/cli/apply_cmd.py` | Reviewed repo path routing into `apply_fix_plan_to_repo()`; follow-up core review queued for containment. |
| done | `src/geo_optimizer/cli/audit_cmd.py` | Reviewed URL validation, output formats, history save, PDF/HTML output, and optional config path handling. |
| done | `src/geo_optimizer/cli/autopilot_cmd.py` | Reviewed local repo path handling and core autopilot handoff. |
| done | `src/geo_optimizer/cli/benchmark_cmd.py` | Reviewed answers-file, report export, database options, and formatter handoff. |
| done | `src/geo_optimizer/cli/benchmark_formatter.py` | Reviewed report generation; see `CUR-006` for unescaped HTML interpolation. |
| done | `src/geo_optimizer/cli/ci_formatter.py` | Reviewed SARIF/JUnit serialization; ElementTree handles XML escaping and SARIF uses JSON encoding. |
| done | `src/geo_optimizer/cli/coherence_cmd.py` | Reviewed sitemap URL validation and core handoff. |
| done | `src/geo_optimizer/cli/collect_cmd.py` | Reviewed prompt/manual/canonical file import/export paths and provider selection; core collection store already covered. |
| done | `src/geo_optimizer/cli/content_cmd.py` | Reviewed public URL and safe local HTML path validation before core analysis. |
| done | `src/geo_optimizer/cli/diff_cmd.py` | Reviewed both URL validations and report output. |
| done | `src/geo_optimizer/cli/fix_cmd.py` | Revalidated generated-fix output path containment via `resolve_fix_target()`. |
| done | `src/geo_optimizer/cli/formatters.py` | Reviewed JSON/text serialization; presentation only, dynamic max scores align to config. |
| done | `src/geo_optimizer/cli/fullaudit_cmd.py` | Reviewed fetch paths; uses hardened `fetch_url()` for page/rival fetches. |
| done | `src/geo_optimizer/cli/geosition_cmd.py` | Reviewed local health checks, report writers, updater subprocess argv usage, and URL guard helpers. |
| done | `src/geo_optimizer/cli/github_cmd.py` | Reviewed clone subprocess argv usage and local report writes; core repo audit still queued. |
| done | `src/geo_optimizer/cli/github_formatter.py` | Reviewed GitHub annotation output; presentation only. |
| done | `src/geo_optimizer/cli/history_cmd.py` | Reviewed URL validation and local history store path handoff. |
| done | `src/geo_optimizer/cli/html_formatter.py` | Reviewed main audit HTML escaping and embedded JSON escaping; benchmark report gap tracked separately. |
| done | `src/geo_optimizer/cli/links_cmd.py` | Reviewed public sitemap URL validation and report output. |
| done | `src/geo_optimizer/cli/llms_cmd.py` | Reviewed public base URL validation, sitemap discovery handoff, and output write. |
| done | `src/geo_optimizer/cli/logs_cmd.py` | Reviewed local access-log analyzer entry point. |
| done | `src/geo_optimizer/cli/main.py` | Reviewed command registration surface. |
| done | `src/geo_optimizer/cli/marketing_cmd.py` | Reviewed hardened fetch usage for target/rival URLs and report output. |
| done | `src/geo_optimizer/cli/monitor_cmd.py` | Reviewed public domain validation, cache/config/history options, and report output. |
| done | `src/geo_optimizer/cli/orchestrate_cmd.py` | Reviewed URL/sitemap validation before orchestration. |
| done | `src/geo_optimizer/cli/pdf_formatter.py` | Reviewed optional WeasyPrint conversion from internally generated audit HTML. |
| done | `src/geo_optimizer/cli/pipeline_cmd.py` | Reviewed URL validation and hardened fetch usage before pipeline checks. |
| done | `src/geo_optimizer/cli/playbook_cmd.py` | Reviewed static playbook listing/rendering and optional output write. |
| done | `src/geo_optimizer/cli/rich_formatter.py` | Reviewed terminal-only Rich rendering and score breakdown presentation. |
| done | `src/geo_optimizer/cli/rivalry_cmd.py` | Reviewed audit/rival/batch/history/report flow; output report escaping/Markdown concerns deferred to report-generation finding class. |
| done | `src/geo_optimizer/cli/schema_cmd.py` | Reviewed `validate_safe_path()` use for HTML/FAQ files and schema injection handoff. |
| done | `src/geo_optimizer/cli/scoring_helpers.py` | Reviewed delegation to core scoring helpers. |
| done | `src/geo_optimizer/cli/seo_cmd.py` | Reviewed SEO command group; URL normalization delegates provider behavior to core. |
| done | `src/geo_optimizer/cli/snapshots_cmd.py` | Reviewed local answer-file read, snapshot store, and report output. |
| done | `src/geo_optimizer/cli/track_cmd.py` | Reviewed URL validation, history store path, and report output. |

</details>

<details open>
<summary>src/geo_optimizer/core/ (106)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `src/geo_optimizer/core/__init__.py` | Package marker only; includes required future annotations. |
| done | `src/geo_optimizer/core/action_intelligence.py` | Reviewed next-action gap logic; see `CUR-009` for stale category ceilings. |
| done | `src/geo_optimizer/core/agent_endpoints.py` | Reviewed generated endpoint constants, hardened fetch usage, and static generated paths. |
| done | `src/geo_optimizer/core/audit.py` | Reviewed sync/async orchestration; see `CUR-007` for async missing newer checks. |
| done | `src/geo_optimizer/core/audit_aeo.py` | Reviewed AEO schema integration; see `CUR-010`. |
| done | `src/geo_optimizer/core/audit_ai_discovery.py` | Reviewed AI endpoint fetches via hardened `fetch_url()` and JSON validation. |
| done | `src/geo_optimizer/core/audit_attribution.py` | Reviewed opt-in LLM attribution comparison and bounded snippets. |
| done | `src/geo_optimizer/core/audit_brand.py` | Reviewed static brand/entity analysis using `SchemaResult.raw_schemas`. |
| done | `src/geo_optimizer/core/audit_cdn.py` | Reviewed CDN requests use URL validation, DNS pinning, disabled redirects, and response-size guard. |
| done | `src/geo_optimizer/core/audit_citation_map.py` | Reviewed opt-in LLM citation-map loop and brand mention heuristics. |
| done | `src/geo_optimizer/core/audit_content.py` | Reviewed static content-quality checks and non-mutating clean-soup handling. |
| done | `src/geo_optimizer/core/audit_context_window.py` | Reviewed static context-window/token heuristics. |
| done | `src/geo_optimizer/core/audit_conversion.py` | Reviewed static CRO/conversion checks and schema fallback parsing. |
| done | `src/geo_optimizer/core/audit_decay.py` | Reviewed static content-decay pattern checks. |
| done | `src/geo_optimizer/core/audit_embedding.py` | Reviewed optional embedding model path and writable cache fallback. |
| done | `src/geo_optimizer/core/audit_freshness.py` | Reviewed visible/header/schema freshness comparison. |
| done | `src/geo_optimizer/core/audit_indexability.py` | Reviewed meta/header robots conflict parsing. |
| done | `src/geo_optimizer/core/audit_indexnow.py` | Reviewed static IndexNow signal checks. |
| done | `src/geo_optimizer/core/audit_instruction.py` | Reviewed static agent-form/action readiness checks. |
| done | `src/geo_optimizer/core/audit_js.py` | Reviewed JS-rendering heuristics and deepcopy guard. |
| done | `src/geo_optimizer/core/audit_links.py` | Reviewed link checks use hardened `fetch_url()` with bounded samples and concurrency. |
| done | `src/geo_optimizer/core/audit_llms.py` | Reviewed llms.txt fetches via hardened `fetch_url()` and coverage scoring. |
| done | `src/geo_optimizer/core/audit_marketing/__init__.py` | Package exports only. |
| done | `src/geo_optimizer/core/audit_marketing/analysis.py` | Reviewed marketing copy/content/AI-presence/image helpers; see `CUR-011` and `CUR-012`. |
| done | `src/geo_optimizer/core/audit_marketing/orchestrator.py` | Reviewed marketing orchestrator, media/SERP handoff, and scoring aggregation. |
| done | `src/geo_optimizer/core/audit_marketing/planning.py` | Reviewed marketing action ranking and copy/action construction; see `CUR-012`. |
| done | `src/geo_optimizer/core/audit_media.py` | Revalidated media HEAD requests use DNS validation/pinning and no redirects. |
| done | `src/geo_optimizer/core/audit_meta.py` | Reviewed static meta tag extraction. |
| done | `src/geo_optimizer/core/audit_negative.py` | Reviewed static negative-signal detection using existing results and schemas. |
| done | `src/geo_optimizer/core/audit_perf.py` | Reviewed static performance issue extraction and scoring. |
| done | `src/geo_optimizer/core/audit_persistence.py` | Reviewed opt-in multi-turn LLM persistence analysis. |
| done | `src/geo_optimizer/core/audit_platform.py` | Reviewed pure platform citation score aggregation. |
| done | `src/geo_optimizer/core/audit_rag.py` | Reviewed static RAG chunk-readiness heuristics. |
| done | `src/geo_optimizer/core/audit_robots.py` | Reviewed robots fetch via hardened `fetch_url()` and structured parser usage. |
| done | `src/geo_optimizer/core/audit_schema.py` | Reviewed JSON-LD parsing, `@graph` support, size cap, and raw schema storage. |
| done | `src/geo_optimizer/core/audit_sentiment.py` | Reviewed opt-in LLM brand sentiment analysis and bounded raw response storage. |
| done | `src/geo_optimizer/core/audit_serp.py` | Revalidated competitor fetches now use hardened `fetch_url()`; search-engine fetches target fixed public engines. |
| done | `src/geo_optimizer/core/audit_signals.py` | Reviewed static language/RSS/freshness signal extraction. |
| done | `src/geo_optimizer/core/audit_sxo.py` | Reviewed static search-intent alignment heuristics. |
| done | `src/geo_optimizer/core/audit_tracking.py` | Reviewed static analytics/conversion-pixel detection. |
| done | `src/geo_optimizer/core/audit_webmcp.py` | Reviewed static WebMCP and potentialAction checks using `raw_schemas`. |
| done | `src/geo_optimizer/core/batch_audit.py` | Reviewed async batch path and timeout handling; see `CUR-007`. |
| done | `src/geo_optimizer/core/benchmark/__init__.py` | Package exports only. |
| done | `src/geo_optimizer/core/benchmark/citation_economics.py` | Reviewed pure citation economics calculations and domain normalization. |
| done | `src/geo_optimizer/core/benchmark/citation_share.py` | Reviewed task/provider citation metrics; see `CUR-008`. |
| done | `src/geo_optimizer/core/benchmark/competitor_matrix.py` | Reviewed pure matrix aggregation. |
| done | `src/geo_optimizer/core/benchmark/competitors.py` | Reviewed answer mention extraction; see `CUR-008`. |
| done | `src/geo_optimizer/core/benchmark/monitoring.py` | Reviewed latest-run summary aggregation and domain matching. |
| done | `src/geo_optimizer/core/benchmark/page_task.py` | Reviewed page-to-task mapping and gap generation. |
| done | `src/geo_optimizer/core/benchmark/runner.py` | Reviewed benchmark orchestration, audit handoff, persistence, and report rehydration. |
| done | `src/geo_optimizer/core/benchmark/schedule.py` | Reviewed due schedule query and timestamp update logic. |
| done | `src/geo_optimizer/core/benchmark/score.py` | Reviewed pure aggregate scoring. |
| done | `src/geo_optimizer/core/benchmark/store.py` | Reviewed SQLite schema, parameterized statements, and dynamic retention deletes. |
| done | `src/geo_optimizer/core/benchmark/task_classifier.py` | Reviewed rules/optional LLM classifier flow. |
| done | `src/geo_optimizer/core/benchmark/unique_value.py` | Reviewed pure unique-value/commodity-risk scoring. |
| done | `src/geo_optimizer/core/citability/__init__.py` | Reviewed score aggregation and improvement selection; see `CUR-013`. |
| done | `src/geo_optimizer/core/citability/_helpers.py` | Reviewed shared text/date/schema helpers, including `@graph` handling used by some detectors. |
| done | `src/geo_optimizer/core/citability/entity.py` | Reviewed entity extraction and identity heuristics; no current-pass finding. |
| done | `src/geo_optimizer/core/citability/freshness.py` | Reviewed freshness and inverted stale/decay checks; see `CUR-013`. |
| done | `src/geo_optimizer/core/citability/platform.py` | Reviewed shopping/voice/platform/international/crawl-budget detectors; see `CUR-014`. |
| done | `src/geo_optimizer/core/citability/signals.py` | Reviewed keyword stuffing, negative signals, comparison/content-density detectors; see `CUR-013`. |
| done | `src/geo_optimizer/core/citability/sources.py` | Reviewed citation/trust/social-proof detectors; see `CUR-014`. |
| done | `src/geo_optimizer/core/citability/structure.py` | Reviewed structural/schema-backed citability detectors; see `CUR-014`. |
| done | `src/geo_optimizer/core/citation_quality.py` | Reviewed citation quality heuristics and extraction helpers; no current-pass finding. |
| done | `src/geo_optimizer/core/coherence_analyzer.py` | Reviewed local coherence scoring and contradiction heuristics; no current-pass finding. |
| done | `src/geo_optimizer/core/collection/__init__.py` | Package exports only. |
| done | `src/geo_optimizer/core/collection/adapters/__init__.py` | Reviewed adapter registry and provider dispatch. |
| done | `src/geo_optimizer/core/collection/adapters/brightdata_browser.py` | Revalidated tracker URL guard blocks non-public targets while allowing local dev hosts. |
| done | `src/geo_optimizer/core/collection/adapters/gemini_grounding.py` | Reviewed fixed Google API POST integration and raw payload conversion. |
| done | `src/geo_optimizer/core/collection/adapters/manual.py` | Reviewed local JSON manual answer loading and keyed lookup. |
| done | `src/geo_optimizer/core/collection/adapters/perplexity.py` | Reviewed fixed Perplexity API POST integration and citation parsing. |
| done | `src/geo_optimizer/core/collection/normalize.py` | Reviewed canonical import/export and artifact path resolution. |
| done | `src/geo_optimizer/core/collection/pipeline.py` | Reviewed prompt loading, adapter execution, raw artifact persistence, and tracker import. |
| done | `src/geo_optimizer/core/collection/protocol.py` | Interface/dataclass only. |
| done | `src/geo_optimizer/core/collection/store.py` | Revalidated provider/prompt/suffix filename segment sanitization. |
| done | `src/geo_optimizer/core/collection/tracker_bridge.py` | Reviewed tracker export normalization. |
| done | `src/geo_optimizer/core/content_workflow.py` | Reviewed URL fetch via hardened `fetch_url()` and local-file analysis path. |
| done | `src/geo_optimizer/core/diffing.py` | Reviewed comparison/report generation over local content snapshots; no current-pass finding. |
| done | `src/geo_optimizer/core/factual_accuracy.py` | Reviewed extraction/comparison heuristics and optional LLM verifier usage; no current-pass finding. |
| done | `src/geo_optimizer/core/fixer.py` | Reviewed generated fix content and file names; output containment enforced by site integrator. |
| done | `src/geo_optimizer/core/gap_analysis.py` | Reviewed competitor gap scoring and content opportunity generation; no current-pass finding. |
| done | `src/geo_optimizer/core/github_repo_audit.py` | Reviewed local repo audit reads and Markdown report generation. |
| done | `src/geo_optimizer/core/history.py` | Reviewed SQLite history store with parameterized queries. |
| done | `src/geo_optimizer/core/injection_detector.py` | Reviewed static prompt-injection pattern detection; no current-pass finding. |
| done | `src/geo_optimizer/core/link_graph.py` | Reviewed sitemap-driven internal-link graph fetches via hardened fetch path; no current-pass finding. |
| done | `src/geo_optimizer/core/llm_client.py` | Reviewed provider auto-detection and SDK calls; no secret values logged. |
| done | `src/geo_optimizer/core/llms_generator.py` | Reviewed sitemap fetch/discovery, DNS validation, size/depth limits, and llms generation. |
| done | `src/geo_optimizer/core/log_analyzer.py` | Reviewed bounded local log parsing and JSON-line handling. |
| done | `src/geo_optimizer/core/monitor.py` | Reviewed passive monitor normalization, audit/history reuse, and scoring aggregation; no current-pass finding. |
| done | `src/geo_optimizer/core/orchestrator.py` | Reviewed parallel workflow orchestration and hardened fetch reuse; no current-pass finding. |
| done | `src/geo_optimizer/core/playbooks.py` | Reviewed static playbook library; no current-pass finding. |
| done | `src/geo_optimizer/core/prompt_library.py` | Reviewed opt-in LLM prompt execution and brand mention parsing; no current-pass finding. |
| done | `src/geo_optimizer/core/registry.py` | Reviewed plugin entry-point loading, locking, and plugin soup isolation; no current-pass finding. |
| done | `src/geo_optimizer/core/schema_injector.py` | Reviewed safe path validation, JSON-LD escaping, backup/write flow, and FAQ extraction. |
| done | `src/geo_optimizer/core/schema_validator.py` | Reviewed standalone JSON-LD validation; see `CUR-015`. |
| done | `src/geo_optimizer/core/scoring.py` | Reviewed score computations against central config; see `CUR-009` for downstream display drift. |
| done | `src/geo_optimizer/core/seo_intelligence.py` | Reviewed local providers, hardened URL fetches, SQLite rank tracking, and Lighthouse CLI argv usage. |
| done | `src/geo_optimizer/core/site_coherence.py` | Reviewed sitemap coherence orchestration and async/sync fetch paths; no current-pass finding. |
| done | `src/geo_optimizer/core/site_integrator.py` | Revalidated generated-fix path containment via `resolve_fix_target()`. |
| done | `src/geo_optimizer/core/snapshots.py` | Reviewed SQLite snapshot store and citation extraction; see `CUR-008` for domain normalization impact. |
| done | `src/geo_optimizer/core/templates/content_rewrite_plan.md.tpl` | Reviewed static rewrite-plan template; no current-pass finding. |
| done | `src/geo_optimizer/core/templates/vertical_faq_seed.md.tpl` | Reviewed static FAQ seed template; no current-pass finding. |
| done | `src/geo_optimizer/core/templates/vertical_trust_page.md.tpl` | Reviewed static trust-page template; no current-pass finding. |
| done | `src/geo_optimizer/core/term_extractor.py` | Reviewed local page term extraction; no current-pass finding. |
| done | `src/geo_optimizer/core/trust_stack.py` | Reviewed trust-layer aggregation over existing audit data; no current-pass finding. |
| done | `src/geo_optimizer/core/vertical_profile.py` | Reviewed vertical inference/readiness scoring; see `CUR-012` for related marketing copy drift. |

</details>

<details open>
<summary>src/geo_optimizer/i18n/ (3)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `src/geo_optimizer/i18n/__init__.py` | Reviewed gettext setup, language detection, environment override, and supported-language fallback; no current-pass finding. |
| done | `src/geo_optimizer/i18n/locales/en/LC_MESSAGES/geo_optimizer.po` | Reviewed translation catalog strings; no current-pass finding. |
| done | `src/geo_optimizer/i18n/locales/it/LC_MESSAGES/geo_optimizer.po` | Reviewed translation catalog strings; no current-pass finding. |

</details>

<details open>
<summary>src/geo_optimizer/mcp/ (2)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `src/geo_optimizer/mcp/__init__.py` | Package marker with required future import. |
| done | `src/geo_optimizer/mcp/server.py` | Reviewed MCP tools/resources, URL validation, error handling, and JSON caps; see `CUR-015` for schema validator behavior exposed through MCP. |

</details>

<details open>
<summary>src/geo_optimizer/models/ (14)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `src/geo_optimizer/models/__init__.py` | Package marker with required future import. |
| done | `src/geo_optimizer/models/config.py` | Reviewed centralized constants, scoring weights, schema templates, bot lists, and thresholds; see `CUR-009` for downstream display drift. |
| done | `src/geo_optimizer/models/project_config.py` | Reviewed YAML config discovery/loading; uses `yaml.safe_load` and typed defaults. |
| done | `src/geo_optimizer/models/results/__init__.py` | Reviewed public result exports and benchmark imports; no current-pass finding. |
| done | `src/geo_optimizer/models/results/analytics.py` | Reviewed analytics/LLM-related result dataclasses and defaults; no current-pass finding. |
| done | `src/geo_optimizer/models/results/audit.py` | Reviewed aggregate audit, history, monitor, fix, and workflow dataclasses; see `CUR-010` for AEO consumer field drift. |
| done | `src/geo_optimizer/models/results/benchmark.py` | Reviewed benchmark/trend/citation economics dataclasses and exports; no current-pass finding. |
| done | `src/geo_optimizer/models/results/citability.py` | Reviewed citability score dataclasses; see `CUR-013` for aggregator semantics issue. |
| done | `src/geo_optimizer/models/results/collection.py` | Reviewed canonical AI-answer collection schema; no current-pass finding. |
| done | `src/geo_optimizer/models/results/core.py` | Reviewed core audit result contracts; see `CUR-010` for production `SchemaResult.raw_schemas` mismatch in AEO. |
| done | `src/geo_optimizer/models/results/marketing.py` | Reviewed marketing/perf/conversion/SEO result contracts; no current-pass finding. |
| done | `src/geo_optimizer/models/results/rag.py` | Reviewed RAG/coherence result dataclasses; no current-pass finding. |
| done | `src/geo_optimizer/models/results/seo.py` | Reviewed classic SEO intelligence result dataclasses; no current-pass finding. |
| done | `src/geo_optimizer/models/results/trust.py` | Reviewed prompt-injection/negative-signal/trust result dataclasses; no current-pass finding. |

</details>

<details open>
<summary>src/geo_optimizer/root (2)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `src/geo_optimizer/__init__.py` | Reviewed public API exports, version, and package-level warning filter; no current-pass finding. |
| done | `src/geo_optimizer/py.typed` | Empty PEP 561 marker reviewed. |

</details>

<details open>
<summary>src/geo_optimizer/saas/ (8)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `src/geo_optimizer/saas/__init__.py` | Package marker reviewed; no current-pass finding. |
| done | `src/geo_optimizer/saas/auth.py` | Reviewed registration/login/session/password-reset flow; reset tokens are random, hashed at rest, expiring, and single-use. See `CUR-004` for production-store registration consistency. |
| done | `src/geo_optimizer/saas/domain_verify.py` | Reviewed DNS and HTTPS verification; HTTPS path uses public URL validation and hardened fetch. |
| done | `src/geo_optimizer/saas/models.py` | Dataclass transport models only; no current-pass finding. |
| done | `src/geo_optimizer/saas/service.py` | Reviewed platform orchestration, reset delivery, verified-domain gates, and hosted collection gates. See `CUR-004` for production signup consistency. |
| done | `src/geo_optimizer/saas/store.py` | Reviewed SQLite auth/workspace/session/domain/run storage; slug collision handling is present in SQLite. |
| done | `src/geo_optimizer/saas/supabase_store.py` | Reviewed Supabase production store; see `CUR-004`. |
| done | `src/geo_optimizer/saas/weekly_evidence.py` | Reviewed weekly evidence report generation and HTML escaping; no current-pass finding. |

</details>

<details open>
<summary>src/geo_optimizer/skills/ (21)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `src/geo_optimizer/skills/__init__.py` | Reviewed package exports; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/README.md` | Reviewed catalog contract docs; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/_template/prompt.md` | Reviewed template prompt as repository data; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/_template/skill.yaml` | Reviewed template YAML contract; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/geo_ai_discovery_readiness/prompt.md` | Reviewed packaged skill prompt as repository data; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/geo_ai_discovery_readiness/skill.yaml` | Reviewed skill metadata/workflow surfaces; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/geo_audit_orchestrator/prompt.md` | Reviewed packaged skill prompt as repository data; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/geo_audit_orchestrator/skill.yaml` | Reviewed skill metadata/workflow surfaces; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/geo_citation_readiness/prompt.md` | Reviewed packaged skill prompt as repository data; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/geo_citation_readiness/skill.yaml` | Reviewed skill metadata/workflow surfaces; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/geo_competitor_comparison/prompt.md` | Reviewed packaged skill prompt as repository data; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/geo_competitor_comparison/skill.yaml` | Reviewed skill metadata/workflow surfaces; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/geo_foundation_repair/prompt.md` | Reviewed packaged skill prompt as repository data; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/geo_foundation_repair/skill.yaml` | Reviewed skill metadata/workflow surfaces; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/geo_schema_readiness/prompt.md` | Reviewed packaged skill prompt as repository data; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/geo_schema_readiness/skill.yaml` | Reviewed skill metadata/workflow surfaces; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/geo_trust_signal_review/prompt.md` | Reviewed packaged skill prompt as repository data; no current-pass finding. |
| done | `src/geo_optimizer/skills/catalog/geo_trust_signal_review/skill.yaml` | Reviewed skill metadata/workflow surfaces; no current-pass finding. |
| done | `src/geo_optimizer/skills/loader.py` | Reviewed YAML loading, prompt-file containment, catalog iteration, and typed parsing; uses safe YAML and rejects prompt path escapes. |
| done | `src/geo_optimizer/skills/models.py` | Reviewed skill dataclasses and prompt path property; no current-pass finding. |
| done | `src/geo_optimizer/skills/validator.py` | Reviewed surface validation, AST-based MCP discovery, package-resource doc resolution, and catalog validation; no current-pass finding. |

</details>

<details open>
<summary>src/geo_optimizer/storage/ (4)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `src/geo_optimizer/storage/__init__.py` | Reviewed storage exports; no current-pass finding. |
| done | `src/geo_optimizer/storage/artifacts.py` | Revalidated local artifact containment fix; no current-pass finding. |
| done | `src/geo_optimizer/storage/paths.py` | Revalidated S3 key segment sanitization; no current-pass finding. |
| done | `src/geo_optimizer/storage/platform.py` | Reviewed SQLite/Supabase backend selection; Vercel fails closed unless Supabase is configured or sqlite explicitly chosen. |

</details>

<details open>
<summary>src/geo_optimizer/utils/ (7)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `src/geo_optimizer/utils/__init__.py` | Package marker reviewed; no current-pass finding. |
| done | `src/geo_optimizer/utils/cache.py` | Reviewed file cache hashing, TTL, eviction, and clear behavior; no current-pass finding. |
| done | `src/geo_optimizer/utils/http.py` | Reviewed sync safe fetch: DNS pinning, manual redirects, size caps, and retry behavior; prior async/sync pinning issue remains resolved. |
| done | `src/geo_optimizer/utils/http_async.py` | Reviewed async safe fetch: URL validation, context-local DNS pinning, manual redirects, and size caps; no current-pass finding. |
| done | `src/geo_optimizer/utils/robots_parser.py` | Reviewed robots parser and bot classification logic; no current-pass finding. |
| done | `src/geo_optimizer/utils/seo_program_note.py` | Constant text only; no current-pass finding. |
| done | `src/geo_optimizer/utils/validators.py` | Reviewed URL/path/domain validators and blocked network coverage; no current-pass finding. |

</details>

<details open>
<summary>src/geo_optimizer/web/ (41)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `src/geo_optimizer/web/__init__.py` | Package metadata marker reviewed; no current-pass finding. |
| done | `src/geo_optimizer/web/app.py` | Reviewed FastAPI middleware, public audit/PDF/badge routes, stats fetches, docs rendering, cache/report handling, and security headers. |
| done | `src/geo_optimizer/web/badge.py` | Reviewed SVG badge escaping, band whitelist, score clamp, and error badge behavior; no current-pass finding. |
| done | `src/geo_optimizer/web/cli.py` | Reviewed uvicorn entrypoint and options; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/ai-bots-reference.md` | Reviewed docs content rendered by slug-whitelisted docs route; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/ai-context.md` | Reviewed docs content rendered by slug-whitelisted docs route; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/ci-cd.md` | Reviewed GitHub Actions examples and embedded expressions; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/geo-audit.md` | Reviewed audit command docs/examples; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/geo-diff.md` | Reviewed diff docs/examples; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/geo-fix.md` | Reviewed fix docs/examples for write-path guidance; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/geo-history.md` | Reviewed history docs/examples; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/geo-methods.md` | Reviewed methodology docs; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/geo-monitor.md` | Reviewed monitoring docs/examples; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/geo-snapshots.md` | Reviewed snapshot docs/examples; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/geo-track.md` | Reviewed tracking docs/examples; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/getting-started.md` | Reviewed setup docs/examples; see `CUR-019` for stale installer behavior. |
| done | `src/geo_optimizer/web/docs/index.md` | Reviewed docs index content; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/llms-txt.md` | Reviewed llms.txt docs/examples; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/mcp-server.md` | Reviewed MCP docs/examples and AI-agent prompt content as repository data; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/schema-injector.md` | Reviewed schema injector docs/examples; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/scoring-rubric.md` | Reviewed scoring docs for config-drift indicators; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/skill-roadmap.md` | Reviewed skill roadmap docs; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/skill-system.md` | Reviewed skill system docs and instruction text as repository data; no current-pass finding. |
| done | `src/geo_optimizer/web/docs/troubleshooting.md` | Reviewed troubleshooting examples; no current-pass finding. |
| done | `src/geo_optimizer/web/platform_routes.py` | Reviewed platform HTML/API routes, cookie session auth, CSRF, rate limits, body limits, and auth/reset endpoints. See `CUR-004` for production signup consistency. |
| done | `src/geo_optimizer/web/templates/compare.html` | Reviewed static compare UI, audit fetches, DOM rendering, target links, and URL handling; no current-pass finding. |
| done | `src/geo_optimizer/web/templates/docs.html` | Reviewed docs template placeholders and client JS; repo docs are slug-whitelisted and injected server-side. Hardening note: `_markdown_to_html()` sanitizer is incomplete for arbitrary untrusted markdown, but this route does not accept user-authored markdown. |
| done | `src/geo_optimizer/web/templates/index.html` | Reviewed public audit homepage scripts and output rendering; no current-pass finding. |
| done | `src/geo_optimizer/web/templates/manifesto.html` | Reviewed static manifesto template and stats/mobile-nav scripts; no current-pass finding. |
| skipped | `src/geo_optimizer/web/templates/platform/assets/cobe.esm.js` | Bundled/minified third-party WebGL renderer; skipped as vendored generated asset, with integration surface reviewed through platform landing template. |
| done | `src/geo_optimizer/web/templates/platform/assets/favicon.svg` | Reviewed SVG text asset; no current-pass finding. |
| done | `src/geo_optimizer/web/templates/platform/dashboard.html` | Reviewed authenticated workspace UI, CSRF headers, JSON parsing fallback, DOM construction, domain verification panel, benchmark/audit flows, and locked-workspace UX; no current-pass finding. |
| done | `src/geo_optimizer/web/templates/platform/forgot-password.html` | Reviewed reset-request UX, JSON/non-JSON error parsing, development-link display, and status rendering; no current-pass finding. |
| done | `src/geo_optimizer/web/templates/platform/index.html` | Reviewed authenticated Index UI, CSRF headers, manual evidence recording, SERP check, crawler-log import, and escaped server placeholders; no current-pass finding. |
| done | `src/geo_optimizer/web/templates/platform/landing.html` | Reviewed platform marketing/onboarding template, registration redirect, pricing toggle, typewriter/stat scripts, and links; no current-pass finding. |
| done | `src/geo_optimizer/web/templates/platform/login.html` | Reviewed login UX and non-JSON API error parsing; no current-pass finding. |
| done | `src/geo_optimizer/web/templates/platform/register.html` | Reviewed signup UX, domain query prefill, and non-JSON API error parsing; no current-pass finding beyond `CUR-004`. |
| done | `src/geo_optimizer/web/templates/platform/reset-password.html` | Reviewed reset-token capture, password reset request, and error/status rendering; no current-pass finding. |
| done | `src/geo_optimizer/web/templates/platform/site.css` | Reviewed platform stylesheet for source-level risk; no current-pass finding. |
| done | `src/geo_optimizer/web/templates/research.html` | Reviewed static research template, stats fetch, mobile nav, and target links; no current-pass finding. |
| done | `src/geo_optimizer/web/templates/roadmap.html` | Reviewed static roadmap template, stats fetch, mobile nav, and target links; no current-pass finding. |

</details>

<details open>
<summary>supabase/ (2)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `supabase/migrations/002_geo_platform.sql` | Reviewed production platform tables, indexes, RLS enablement, and service-role-only policy stance; no current-pass finding. |
| done | `supabase/migrations/003_weekly_evidence_runs.sql` | Reviewed weekly evidence run table, index, RLS enablement, and service-role-only policy stance; no current-pass finding. |

</details>

<details open>
<summary>tests/ (76)</summary>

| Status | File | Notes |
| --- | --- | --- |
| done | `tests/__init__.py` | Empty package marker; no current-pass finding. |
| done | `tests/test_action_intelligence.py` | Reviewed next-action mapping tests; no current-pass finding. |
| done | `tests/test_agent_endpoints.py` | Reviewed agent endpoint generator and CLI tests with mocked fetches; no current-pass finding. |
| done | `tests/test_ai_discovery.py` | Reviewed AI discovery audit tests; no current-pass finding. |
| done | `tests/test_ai_presence_definition_regex.py` | Reviewed definition regex tests; no current-pass finding. |
| done | `tests/test_ai_scraper_api_auth.py` | Reviewed secondary scraper API admin-auth tests; no current-pass finding. |
| done | `tests/test_async.py` | Reviewed async audit-path tests; no current-pass finding. |
| done | `tests/test_audit_aeo.py` | Reviewed AEO tests; no current-pass finding. |
| done | `tests/test_audit_indexnow.py` | Reviewed IndexNow audit tests; no current-pass finding. |
| done | `tests/test_audit_sxo.py` | Reviewed SXO audit tests; no current-pass finding. |
| done | `tests/test_badge.py` | Reviewed badge rendering/security tests; no current-pass finding. |
| done | `tests/test_batch_audit.py` | Reviewed batch audit tests; async parity gap covered by `CUR-007`. |
| done | `tests/test_benchmark.py` | Reviewed benchmark persistence/scoring/formatter tests; missing XSS/www regression coverage tied to `CUR-006`/`CUR-008`. |
| done | `tests/test_brand_entity_signals.py` | Reviewed brand/entity signal tests; no current-pass finding. |
| done | `tests/test_cdn_js_checks.py` | Reviewed CDN/JS rendering tests; no current-pass finding. |
| done | `tests/test_ci_formatter.py` | Reviewed CI formatter tests; no current-pass finding. |
| done | `tests/test_citability.py` | Reviewed citability test suite; no current-pass finding. |
| done | `tests/test_citation_attribution.py` | Reviewed citation attribution tests; no current-pass finding. |
| done | `tests/test_citation_map.py` | Reviewed citation map tests; no current-pass finding. |
| done | `tests/test_citation_quality.py` | Reviewed citation quality tests; no current-pass finding. |
| done | `tests/test_cli.py` | Reviewed Click CLI tests; no current-pass finding. |
| done | `tests/test_coherence.py` | Reviewed coherence tests; no current-pass finding. |
| done | `tests/test_collection.py` | Reviewed collection pipeline tests; no current-pass finding. |
| done | `tests/test_collection_adapters.py` | Reviewed collection adapter tests; no current-pass finding. |
| done | `tests/test_content_decay.py` | Reviewed content decay tests; no current-pass finding. |
| done | `tests/test_content_workflow.py` | Reviewed content workflow tests; no current-pass finding. |
| done | `tests/test_context_window.py` | Reviewed context-window tests; no current-pass finding. |
| done | `tests/test_core.py` | Reviewed core audit/scoring/parser tests; confirms central score bands for `CUR-020`. |
| done | `tests/test_core_contract_smoke.py` | Reviewed core contract smoke tests; no current-pass finding. |
| done | `tests/test_core_network_hardening.py` | Reviewed network hardening regression tests; no current-pass finding. |
| done | `tests/test_coverage_m1.py` | Reviewed broad coverage tests; no current-pass finding. |
| done | `tests/test_diff.py` | Reviewed diff audit tests; no current-pass finding. |
| done | `tests/test_embedding_proximity.py` | Reviewed optional embedding tests; no current-pass finding. |
| done | `tests/test_factual_accuracy.py` | Reviewed factual accuracy tests; no current-pass finding. |
| done | `tests/test_fix.py` | Reviewed fix/apply tests; no current-pass finding. |
| done | `tests/test_gap_analysis.py` | Reviewed gap analysis tests; no current-pass finding. |
| done | `tests/test_geosition_cmd.py` | Reviewed geosition command tests; no current-pass finding. |
| done | `tests/test_github_repo_audit.py` | Reviewed GitHub repo audit tests; no current-pass finding. |
| done | `tests/test_history.py` | Reviewed history tests; no current-pass finding. |
| done | `tests/test_http_async.py` | Reviewed async HTTP hardening tests; no current-pass finding. |
| done | `tests/test_instruction_readiness.py` | Reviewed instruction readiness tests; no current-pass finding. |
| done | `tests/test_link_graph.py` | Reviewed link graph tests; no current-pass finding. |
| done | `tests/test_llm_sentiment.py` | Reviewed LLM sentiment tests; no current-pass finding. |
| done | `tests/test_llms_v2_validation.py` | Reviewed llms.txt validation tests; no current-pass finding. |
| done | `tests/test_log_analyzer.py` | Reviewed log analyzer tests; no current-pass finding. |
| done | `tests/test_mcp.py` | Reviewed MCP tests; optional dependency skip is intentional. |
| done | `tests/test_monitor.py` | Reviewed monitor tests; no current-pass finding. |
| done | `tests/test_multi_turn.py` | Reviewed multi-turn tests; no current-pass finding. |
| done | `tests/test_negative_signals.py` | Reviewed negative signal tests; no current-pass finding. |
| done | `tests/test_p0_security_fixes.py` | Reviewed P0 security regression tests; no current-pass finding. |
| done | `tests/test_pdf.py` | Reviewed PDF tests; no current-pass finding. |
| done | `tests/test_performance_budget.py` | Reviewed performance budget tests; no current-pass finding. |
| done | `tests/test_platform_citation.py` | Reviewed platform citation tests; no current-pass finding. |
| done | `tests/test_platform_saas.py` | Reviewed platform auth/reset/domain/benchmark/API tests; Supabase duplicate-domain gap remains `CUR-004`. |
| done | `tests/test_playbook_and_pipeline.py` | Reviewed playbook/pipeline tests; no current-pass finding. |
| done | `tests/test_prompt_injection.py` | Reviewed prompt-injection tests; no current-pass finding. |
| done | `tests/test_prompt_library.py` | Reviewed prompt library tests; no current-pass finding. |
| done | `tests/test_rag_chunk.py` | Reviewed RAG chunk tests; no current-pass finding. |
| done | `tests/test_registry.py` | Reviewed registry/plugin tests; no current-pass finding. |
| done | `tests/test_ricerca_2025_2026.py` | Reviewed 2025/2026 research-signal tests; no current-pass finding. |
| done | `tests/test_schema_richness_394.py` | Reviewed schema richness tests; no current-pass finding. |
| done | `tests/test_security_critical.py` | Reviewed critical security tests; no current-pass finding. |
| done | `tests/test_security_m1.py` | Reviewed M1 security tests; no current-pass finding. |
| done | `tests/test_seo_intelligence.py` | Reviewed SEO intelligence tests; no current-pass finding. |
| done | `tests/test_site_integrator.py` | Reviewed site integrator smoke test; no current-pass finding. |
| done | `tests/test_skill_system.py` | Reviewed skill system tests; no current-pass finding. |
| done | `tests/test_snapshots.py` | Reviewed snapshot tests; no current-pass finding. |
| done | `tests/test_ssrf_hardening.py` | Reviewed SSRF hardening tests; no current-pass finding. |
| done | `tests/test_storage.py` | Reviewed storage/backend-selection tests; no current-pass finding. |
| done | `tests/test_trust_stack.py` | Reviewed trust stack tests; no current-pass finding. |
| done | `tests/test_v21_coverage.py` | Reviewed v2.1 coverage tests; no current-pass finding. |
| done | `tests/test_v2_remaining_fixes.py` | Reviewed remaining v2 fixes tests; no current-pass finding. |
| done | `tests/test_vertical_profile.py` | Reviewed vertical profile tests; no current-pass finding. |
| done | `tests/test_web_app.py` | Reviewed FastAPI web tests; no current-pass finding. |
| done | `tests/test_web_history.py` | Reviewed web history tests; optional web dependency skip is intentional. |
| done | `tests/test_webmcp.py` | Reviewed WebMCP tests; no current-pass finding. |

</details>

### Audit Order

1. Authentication, authorization, session, CSRF, storage, and API boundary modules: `src/geo_optimizer/web/`, `src/geo_optimizer/saas/`, `src/geo_optimizer/storage/`, `apps/ai-scraper-api/src/`, `apps/geo-aeo-tracker/app/api/`, `apps/geo-aeo-tracker/lib/server/`, `api/`.
2. Network, URL validation, SSRF, external provider, and file/path handling: `src/geo_optimizer/utils/`, `src/geo_optimizer/core/collection/`, `src/geo_optimizer/core/audit_*`, `src/geo_optimizer/core/site_integrator.py`, install scripts, and Next.js scraping/SERP routes.
3. CLI write paths and user-file operations: `src/geo_optimizer/cli/`, `scripts/`, `install.sh`, templates, generated-fix logic.
4. Core scoring/business logic, models, benchmark/citability modules, and migrations.
5. Frontend templates/React components, docs/config/tooling, tests, CI, and dependency manifests/lockfiles.

### Completion Summary

- Coverage: all 523 in-scope files are marked `done` or `skipped`; no `pending` rows remain.
- Skipped: 1 minified bundled renderer (`src/geo_optimizer/web/templates/platform/assets/cobe.esm.js`) because it is generated/vendor-style browser code.
- Current-pass findings (`CUR-001` through `CUR-024`): 24 total; all have been fixed in the 2026-06-14 fix pass.
- Severity summary: Critical 1, High 5, Medium 13, Low 5.
- Highest-risk fixed items: unauthenticated tracker service-role state API (`CUR-001`), unauthenticated paid provider routes (`CUR-002`), tracker SSRF/oversized fetch route (`CUR-003`), and Supabase same-domain signup partial state (`CUR-004`).
- Previous revalidation: `AUD-001` through `AUD-009` appear resolved in current code; details are recorded below.

### Additional Verification Notes

- Final fix verification:
  - `pytest tests/ -q`: 1550 passed, 2 skipped.
  - `ruff check src/geo_optimizer/ tests/`: all checks passed.
  - `PYTHONPYCACHEPREFIX=/private/tmp/geosition-pycache python3 -m compileall -q src/geo_optimizer`: passed.
  - `git diff --check`: passed.
  - `npm --prefix apps/geo-aeo-tracker audit --audit-level=moderate`: found 0 vulnerabilities.
  - `npm --prefix apps/geo-aeo-tracker run build`: passed. Next.js still warns that multiple lockfiles make workspace-root inference ambiguous; this is a build warning, not a failed check.
- Install and command-flow revalidation:
  - Reviewed the fresh-user flow from `pip install geosition` through `geo`, `geosition`, `geo-web`, `geo-mcp`, `install.sh`, `update.sh`, and `scripts/install-geosition.sh`.
  - Removed the broken generic `app` console script, which pointed at the FastAPI ASGI object instead of a CLI entrypoint.
  - Updated installer guidance to use the current `geosition[web]` package source and the one-shot first-run worker command: `geosition worker start --once --answers-file answers.json`.
  - Updated `geo-mcp` to fail with a clear optional-extra message when `mcp` is not installed: `pip install 'geosition[mcp]'`.
  - Added regression coverage in `tests/test_geosition_cmd.py`.
  - Verification: `pytest tests/ -q` now reports 1552 passed, 2 skipped; focused `pytest tests/test_geosition_cmd.py tests/test_mcp.py -q` reports 6 passed, 1 skipped; `ruff check src/geo_optimizer/ tests/`, `compileall`, `bash -n install.sh scripts/install-geosition.sh update.sh`, and `git diff --check` passed.
- Secret-pattern sweep: checked tracked env-like files and common API-key/private-key patterns. No committed live credential was found; hits were placeholders, environment variable names, docs, and tests.
- Raw network sweep: rechecked direct `requests.*`, `fetch(...)`, and `urllib.request.urlopen` call sites. User-controlled competitor/media flows remain covered by hardened fetch helpers; remaining fixed-target stats/search/provider calls are either already represented in tracker route findings or not elevated to a separate security finding.

## Findings

### CUR-001: Public Tracker State API Mutates Supabase KV With Service-Role Privileges

- Severity: Critical
- Confidence: High
- File path and lines: `apps/geo-aeo-tracker/app/api/state/route.ts:24-69`, `apps/geo-aeo-tracker/lib/server/kv-store.ts:13-45`, `apps/geo-aeo-tracker/lib/server/supabase.ts:14-29`
- What the problem is:
  - The Next.js tracker exposes `GET`, `PUT`, and `DELETE` handlers for `/api/state` without any authentication, workspace identity, tenant prefix, or CSRF protection.
  - Those handlers call `kvGet()`, `kvSet()`, and `kvDelete()`, which use `getServerSupabase()`.
  - `getServerSupabase()` constructs the Supabase client with `SUPABASE_SERVICE_ROLE_KEY`, and the file comment explicitly notes that this key bypasses RLS.
  - In a deployment with cloud storage configured, any internet client can read, overwrite, or delete arbitrary rows in the `kv_store` table by choosing the `key`.
- Concrete fix:
  ```ts
  function requireStateAdmin(req: NextRequest) {
    const configured = process.env.GEO_AEO_TRACKER_STATE_TOKEN;
    const provided = req.headers.get("authorization")?.replace(/^Bearer\s+/i, "");
    if (!configured || !provided || provided !== configured) {
      throw new Response(JSON.stringify({ error: "Unauthorized" }), { status: 401 });
    }
  }
  ```
  Add a server-side auth gate to every method before `kv*()` calls, namespace keys by authenticated user/workspace, and prefer a non-service-role client plus RLS policies for user-owned rows. If this route is only for local sync, disable it unless an explicit `ENABLE_CLOUD_STATE_API=1` flag is set.
- How I found this:
  - I started with the API boundary batch and searched the tracker app for `supabase`, `service_role`, `kvSet`, `kvDelete`, and `request.json`.
  - `app/api/state/route.ts` stood out because it has state-changing `PUT` and `DELETE` handlers but no auth dependency, session lookup, bearer-token check, or origin check.
  - I followed the calls into `lib/server/kv-store.ts` and then into `lib/server/supabase.ts`.
  - The Supabase helper uses `SUPABASE_SERVICE_ROLE_KEY`, and the in-file comment confirms the key bypasses RLS. That ruled out database policy enforcement as a compensating control.

### CUR-002: Tracker Provider Routes Expose Paid External API Calls Without Auth or Rate Limits

- Severity: High
- Confidence: High
- File path and lines: `apps/geo-aeo-tracker/app/api/scrape/route.ts:19-24`, `apps/geo-aeo-tracker/lib/server/brightdata-scraper.ts:390-397`, `apps/geo-aeo-tracker/app/api/brightdata-platforms/route.ts:16-35`, `apps/geo-aeo-tracker/lib/server/brightdata-platforms.ts:142-164`, `apps/geo-aeo-tracker/app/api/unlocker/route.ts:13-25`, `apps/geo-aeo-tracker/lib/server/unlocker.ts:44-70`, `apps/geo-aeo-tracker/app/api/bulk-sro/route.ts:23-112`
- What the problem is:
  - The tracker API routes accept arbitrary requests and immediately call Bright Data, Gemini, OpenRouter, or SERP-backed workflows using server-side environment keys.
  - There is no shared auth gate, no per-client rate limit, and no deployment-mode guard on the route handlers.
  - `/api/bulk-sro` accepts up to 20 items and can fan out into grounding, platform scraping, SERP, page scraping, competitor scraping, and OpenRouter analysis for every item.
  - A public deployment can burn provider credits, exhaust quotas, or create noisy third-party traffic without a valid platform account.
- Concrete fix:
  ```ts
  function requireInternalApiToken(req: NextRequest) {
    const expected = process.env.GEO_AEO_TRACKER_API_TOKEN;
    const got = req.headers.get("authorization")?.replace(/^Bearer\s+/i, "");
    if (!expected || got !== expected) {
      return NextResponse.json({ error: "Unauthorized" }, { status: 401 });
    }
    return null;
  }
  ```
  Apply one auth/rate-limit helper to every provider-backed route, fail closed when the token is absent in hosted environments, and add small request-size/concurrency limits around bulk routes.
- How I found this:
  - I scanned all `apps/geo-aeo-tracker/app/api/*/route.ts` files for `request.json`, `fetch`, provider env vars, and missing auth dependencies.
  - The route handlers parse request bodies and call provider helpers directly; none check a session, cookie, bearer token, or configured worker token.
  - I traced representative routes into `brightdata-scraper.ts`, `brightdata-platforms.ts`, and `unlocker.ts` and confirmed they attach server-side provider credentials to outgoing requests.
  - I checked for app-wide middleware or a route-level guard in the files under review and found none in this batch.

### CUR-003: Tracker Audit Route Fetches User URLs Without SSRF or Response-Size Controls

- Severity: High
- Confidence: High
- File path and lines: `apps/geo-aeo-tracker/app/api/audit/route.ts:4-5`, `apps/geo-aeo-tracker/app/api/audit/route.ts:26-33`, `apps/geo-aeo-tracker/app/api/audit/route.ts:40-60`
- What the problem is:
  - `/api/audit` validates only that `url` is syntactically a URL, then passes it to `fetch()`.
  - `tryFetch()` follows redirects automatically and has no public-IP validation, DNS pinning, timeout, redirect revalidation, or response-size cap.
  - The handler also derives `target.origin` from the user URL and fetches `/llms.txt`, `/llms-full.txt`, `/robots.txt`, and `/sitemap.xml` from the same origin.
  - This bypasses the hardened Python `geo_optimizer.utils.http.fetch_url()` flow and can make a hosted tracker request internal/private addresses or download oversized responses.
- Concrete fix:
  ```ts
  import { isIP } from "node:net";
  import dns from "node:dns/promises";

  async function assertPublicHttpUrl(raw: string) {
    const parsed = new URL(raw);
    if (!["http:", "https:"].includes(parsed.protocol)) throw new Error("Only HTTP(S) URLs are allowed");
    const addresses = await dns.lookup(parsed.hostname, { all: true, verbatim: true });
    if (addresses.some(({ address }) => isPrivateOrReserved(address))) {
      throw new Error("URL resolves to a non-public address");
    }
  }
  ```
  Use a shared safe-fetch helper for all tracker URL fetches: validate scheme/host, resolve DNS and block private/reserved IPs, disable automatic redirects, revalidate each redirect target, enforce timeout with `AbortController`, and cap bytes read.
- How I found this:
  - I searched the tracker API for user-controlled `url` fields and direct `fetch()` calls.
  - `audit/route.ts` was a direct contrast with the Python HTTP stack: the repo’s own `utils/http.py` documents manual redirects, DNS pinning, and max response size, while this route uses raw `fetch()` with `redirect: "follow"`.
  - I traced the route from schema validation through `tryFetch(url)` and the parallel origin fetches, confirming all targets are derived from the request body.
  - I ruled out the main FastAPI app’s SSRF protections as compensating controls because this is a separate Next.js submodule route.

### CUR-004: Supabase Registration Can Strand Same-Domain Users Without a Workspace

- Severity: High
- Confidence: High
- File path and lines: `src/geo_optimizer/saas/auth.py:79-85`, `src/geo_optimizer/saas/supabase_store.py:162-176`, `src/geo_optimizer/saas/store.py:300-321`, `supabase/migrations/002_geo_platform.sql:12-17`
- What the problem is:
  - Registration creates the user first, then creates an organization and membership.
  - The SQLite store handles duplicate organization slugs by appending a numeric suffix before insert.
  - The Supabase production store always posts `slug = _slugify(email_domain)` with no suffix retry, while the Supabase schema makes `geo_organizations.slug` unique.
  - If a second person signs up with the same work email domain, the Supabase organization insert can fail after the user row already exists. That leaves the account without a membership, so later login accepts the password but fails with "No workspace linked to this account."
- Concrete fix:
  ```python
  def create_organization(self, *, name: str, email_domain: str, owner_user_id: int) -> Organization:
      slug_base = _slugify(email_domain)
      last_error: RuntimeError | None = None
      for suffix in range(0, 25):
          slug = slug_base if suffix == 0 else f"{slug_base}-{suffix}"
          try:
              rows = self._request(
                  "POST",
                  _TABLE_ORGS,
                  json_body={"name": name, "email_domain": email_domain, "slug": slug},
              )
              break
          except RuntimeError as exc:
              last_error = exc
              if "duplicate" not in str(exc).lower() and "23505" not in str(exc):
                  raise
      else:
          raise last_error or RuntimeError("Could not create unique organization slug")
  ```
  Better still, move production registration into a Supabase RPC/database transaction that creates user, org, membership, and session atomically, or explicitly rolls back the user if any later registration step fails.
- How I found this:
  - I followed the user-facing signup path from `api_register()` into `PlatformService.register()` and `register_user()`.
  - `register_user()` calls `store.create_user()` before `store.create_organization()`, so any later store failure can leave durable partial state.
  - I compared the two store implementations. SQLite has a suffix loop around organization slugs; Supabase does not.
  - I checked the Supabase migration and confirmed `geo_organizations.slug` is unique, which makes the no-retry production path a real registration failure for same-domain signups rather than a harmless difference.

### CUR-005: Site Runbook Re-Parses User Arguments Through `bash -lc`

- Severity: Medium
- Confidence: High
- File path and lines: `scripts/run_geo_site.sh:14-18`, `scripts/run_geo_site.sh:58-70`, `scripts/run_geo_site.sh:81-90`
- What the problem is:
  - The runbook script accepts `DOMAIN_URL`, `SITE_NAME`, `SITE_DESC`, and `OUTPUT_DIR` from command-line arguments.
  - It then interpolates those values into command strings inside the `CMDS` array and executes each string with `bash -lc "$cmd"`.
  - A domain or site name containing shell metacharacters can break out of the intended quoting when the string is parsed a second time by `bash -lc`, causing arbitrary local shell commands to run as the user executing the script.
  - This is especially risky for a helper script that may be copied into automation or fed domains from a file/AI workflow.
- Concrete fix:
  ```bash
  run_cmd() {
    local name="$1"
    shift
    "$@" >"$stdout_file" 2>"$stderr_file"
    exit_code=$?
  }

  case "$name" in
    audit) python3 -m geo_optimizer.cli.main audit --url "$DOMAIN_URL" --format json ;;
    fix) python3 -m geo_optimizer.cli.main fix --url "$DOMAIN_URL" ;;
    llms) python3 -m geo_optimizer.cli.main llms --base-url "$DOMAIN_URL" --site-name "$SITE_NAME" --description "$SITE_DESC" --output "$OUTPUT_DIR/llms.txt" ;;
  esac
  ```
  Replace the string-based `CMDS` array with functions or arrays of arguments and execute commands directly without `bash -lc`. Keep user values as separate argv entries all the way to the Python CLI.
- How I found this:
  - I reviewed install/update and runbook shell scripts because they are command execution surfaces.
  - `scripts/run_geo_site.sh` stood out because it stores full command lines as strings with user-controlled values embedded.
  - I followed the loop and confirmed each string is later passed to `bash -lc`, which reparses quotes and metacharacters.
  - The script does quote values when initially building each string, but that does not protect against quotes already present in the user arguments once the command is parsed again by a shell.

### CUR-006: Benchmark Negotiation HTML Report Interpolates Untrusted Text Without Escaping

- Severity: Medium
- Confidence: High
- File path and lines: `src/geo_optimizer/cli/benchmark_formatter.py:180-234`
- What the problem is:
  - `format_negotiation_html()` builds a self-contained HTML report using f-strings.
  - Report fields such as `result.domain`, competitor domains, task names, task-gap recommendations, strongest/weakest page URLs, and `result.executive_summary` are inserted directly into HTML.
  - Several of those values can come from collected benchmark answers, provider output, imported JSON, or competitor/domain inputs. If any value contains HTML or script markup, the generated report will execute/render it when opened in a browser or shared internally.
  - The main audit HTML formatter already escapes dynamic values, so this is an inconsistent report-generation gap rather than an accepted formatting pattern.
- Concrete fix:
  ```python
  from html import escape

  def _h(value: object) -> str:
      return escape(str(value), quote=True)

  comp_headers = "".join(f"<th>{_h(domain)}</th>" for domain in result.competitor_matrix.competitor_domains)
  actions = "".join(f"<li>{_h(item)}</li>" for item in report.recommended_actions)
  gaps = "".join(f"<li><strong>{_h(g.task)}</strong>: {_h(g.recommendation)}</li>" for g in result.task_gaps)
  matrix_rows += f"<tr><td>{_h(row.task)}</td><td>{row.target_rate:.0%}</td>{comp_cells}</tr>"
  ```
  Apply escaping to every dynamic HTML text node and attribute in `format_negotiation_html()`. Keep numeric values formatted normally after validating they are numeric dataclass fields. Add a regression test with a task/recommendation like `"<img src=x onerror=alert(1)>"` and assert the raw tag is not present while the escaped text is.
- How I found this:
  - I reviewed all CLI formatters after the command sweep, looking for places where external audit/benchmark data becomes HTML, XML, JSON, SARIF, or terminal output.
  - `src/geo_optimizer/cli/html_formatter.py` stood out as using `_escape()` and `_json_for_html()`, so I compared the benchmark report formatter against that safer pattern.
  - In `benchmark_formatter.py`, the negotiation report constructs HTML rows, list items, headers, titles, paragraphs, and page lists via direct f-string interpolation without any equivalent escaping helper.
  - I traced the data model use back to benchmark answers/provider output and imported answer files, confirming the report can include text that is not fully controlled by trusted source code.

### CUR-007: Async/Batch Audits Omit Newer Checks That Sync Audits Run

- Severity: Medium
- Confidence: High
- File path and lines: `src/geo_optimizer/core/audit.py:841-908`, `src/geo_optimizer/core/audit.py:1017-1104`, `src/geo_optimizer/core/batch_audit.py:100-105`
- What the problem is:
  - `run_full_audit()` now runs and passes the v4.12/v4.14 and answer/search-experience checks: broken links, indexability conflicts, freshness, IndexNow, AEO, and SXO.
  - `run_full_audit_async()` stops after vertical profile and calls `_build_audit_result()` without those results, so the returned `AuditResult` gets default empty results for those fields.
  - Batch audits prefer the async path whenever `httpx` is installed, so `geo audit` and `geo batch` can disagree for the same URL. The batch/weekly evidence path can miss `nosnippet`/indexability conflicts, freshness conflicts, IndexNow readiness, AEO, SXO, and link findings.
  - The async path also calls `_audit_llms_from_response(r_llms, r_full=r_llms_full)` without `base_url`, while the sync path passes `base_url=base_url`; any llms.txt coverage logic that needs the target URL will be less complete in async mode.
- Concrete fix:
  ```python
  # After vertical_profile_result in run_full_audit_async()
  from geo_optimizer.core.audit_links import audit_links
  from geo_optimizer.core.audit_indexability import audit_indexability
  from geo_optimizer.core.audit_freshness import audit_freshness
  from geo_optimizer.core.audit_indexnow import audit_indexnow
  from geo_optimizer.core.audit_aeo import audit_aeo
  from geo_optimizer.core.audit_sxo import audit_sxo

  links_result = await asyncio.to_thread(audit_links, soup, base_url, False)
  indexability_result = audit_indexability(
      soup=soup,
      response_headers=resp_headers_async,
      robots_allowed=robots.citation_bots_ok,
  )
  freshness_result = audit_freshness(
      soup=soup,
      soup_clean=soup_clean,
      response_headers=resp_headers_async,
      schema_result=schema,
  )
  indexnow_result = audit_indexnow(soup=soup, base_url=base_url, response_headers=resp_headers_async)
  aeo_result = audit_aeo(soup=soup, schema_result=schema, brand_entity_result=brand_entity_result)
  sxo_result = audit_sxo(soup=soup, url=base_url)
  ```
  Pass those results into `_build_audit_result()` exactly like the sync path. Also change the async llms call to `_audit_llms_from_response(r_llms, r_full=r_llms_full, base_url=base_url)`. Add a regression test that patches sub-audit functions and asserts sync and async populate the same optional result fields.
- How I found this:
  - I compared the core `run_full_audit()` and `run_full_audit_async()` orchestration after seeing that `batch_audit.py` uses async when the runtime is available.
  - The sync path has an explicit block for v4.12/v4.14/AEO/SXO checks and passes those values into `_build_audit_result()`.
  - The async path has matching earlier checks but jumps from vertical profile straight to `_build_audit_result()` without the newer result objects.
  - I confirmed `_build_audit_result()` defaults missing optional results to empty dataclasses, so this omission does not crash; it silently produces less complete audit output.

### CUR-008: Benchmark Citation Share Splits `www` and Apex Domains

- Severity: Medium
- Confidence: High
- File path and lines: `src/geo_optimizer/core/benchmark/citation_share.py:15-19`, `src/geo_optimizer/core/benchmark/citation_share.py:48-79`, `src/geo_optimizer/core/benchmark/competitors.py:15-19`, `src/geo_optimizer/core/benchmark/competitors.py:46-64`, `src/geo_optimizer/core/snapshots.py:49-57`
- What the problem is:
  - Benchmark citation share and competitor mention matching compare domains as exact host strings.
  - `extract_citations()` stores citation domains as raw lowercase hostnames, so `https://www.example.com/page` becomes `www.example.com`.
  - `citation_share._normalize_domain()` and `competitors._normalize_domain()` do not strip a leading `www.` from configured target/competitor domains.
  - As a result, a benchmark for `example.com` can fail to count citations to `www.example.com` as target citations. The inverse is also true if the benchmark target is configured as `www.example.com` and answers cite the apex domain.
  - This makes citation share, cited-beside-target, cited-instead-of-target, competitor rates, and downstream benchmark score/economics disagree depending on host style. `citation_economics.py` already strips `www.`, confirming this is inconsistent normalization rather than an intentional distinction.
- Concrete fix:
  ```python
  def normalize_benchmark_domain(value: str) -> str:
      raw = (value or "").strip().lower()
      if raw.startswith(("http://", "https://")):
          raw = urlparse(raw).hostname or raw
      raw = raw.split("/")[0]
      return raw[4:] if raw.startswith("www.") else raw
  ```
  Put one shared helper in a benchmark utility module and use it in `snapshots.extract_citations()` or at every benchmark comparison boundary: `citation_share.py`, `competitors.py`, `citation_economics.py`, `runner.py`, and `store.py`. Add tests where `target_domain="example.com"` and cited URLs include both `https://example.com/a` and `https://www.example.com/b`; both must count as target citations.
- How I found this:
  - I followed the benchmark flow from `run_domain_benchmark()` into citation extraction, competitor mention extraction, task citation metrics, and citation economics.
  - `citation_economics.py` has a `_normalize_domain()` and `_host_from_url()` pair that explicitly removes `www.`.
  - The similarly named helpers in `citation_share.py` and `competitors.py` do not remove `www.`, and `snapshots._citation_from_url()` stores raw hostnames.
  - I checked the comparison lines and confirmed exact string equality is used for target/competitor matching, so the normalization difference changes benchmark results.

### CUR-009: Report and Action Ceilings Drift From Central Scoring Weights

- Severity: Low
- Confidence: High
- File path and lines: `src/geo_optimizer/models/config.py:465-506`, `src/geo_optimizer/core/action_intelligence.py:10-19`, `src/geo_optimizer/cli/html_formatter.py:64-68`, `src/geo_optimizer/cli/github_formatter.py:65-68`, `src/geo_optimizer/cli/rich_formatter.py:1110-1117`
- What the problem is:
  - The central `SCORING` config now gives meta tags 15 possible points and includes newer llms/content subchecks such as `llms_coverage`, `content_heading_ids`, and `content_definition_first`.
  - `core/action_intelligence.py` still hardcodes category ceilings in `CATEGORY_MAX`.
  - The HTML, GitHub, and Rich formatters still use hardcoded max values for at least robots, llms, meta, content, and several category cards even though nearby comments say max scores should be computed dynamically.
  - This can make reports show impossible fractions or understate/overstate gaps. For example, a fully passing meta category can score 15 while the HTML/GitHub check table displays a max of 14, and next-action gap ranking can be wrong when config weights change.
- Concrete fix:
  ```python
  def category_max(prefix: str) -> int:
      return sum(value for key, value in SCORING.items() if key.startswith(prefix))

  CATEGORY_MAX = {
      "robots": SCORING["robots_found"] + SCORING["robots_citation_ok"],
      "llms": category_max("llms_"),
      "schema": category_max("schema_"),
      "meta": category_max("meta_"),
      "content": category_max("content_"),
      "signals": category_max("signals_"),
      "ai_discovery": category_max("ai_discovery_"),
      "brand_entity": category_max("brand_"),
  }
  ```
  Put the shared helper next to scoring/config and import it from action intelligence and all formatters. Add a test that computes every displayed max from `SCORING` and fails if a formatter hardcodes a stale value.
- How I found this:
  - While reviewing pure scoring and formatter modules, I compared the scoring source of truth in `models/config.py` against action/report category ceilings.
  - The config comments and values show meta at 15 points and new llms/content subchecks.
  - `action_intelligence.py` has a fixed `CATEGORY_MAX` dictionary, while formatters include fixed tuples like `("Meta Tags", ..., 14, ...)`.
  - Because score helpers delegate to `core/scoring.py`, the numerator can change with `SCORING` while the displayed/action max remains stale.

### CUR-010: AEO Audit Reads Nonexistent Schema Fields in Production

- Severity: Medium
- Confidence: High
- File path and lines: `src/geo_optimizer/core/audit_aeo.py:116-127`, `src/geo_optimizer/core/audit_aeo.py:153-190`, `src/geo_optimizer/models/results/core.py:63-75`, `tests/test_audit_aeo.py:69-75`, `tests/test_audit_aeo.py:79-94`
- What the problem is:
  - The real `SchemaResult` dataclass stores parsed JSON-LD objects in `raw_schemas`.
  - `audit_aeo.py` tries to read `schema_result.schemas_found` and `schema_result.faq_item_count`, neither of which exists on the production `SchemaResult`.
  - As a result, production AEO audits miss FAQ schema item counts, Organization NAP consistency, authoritative `sameAs` links, and founder entity signals even when the schema audit successfully parsed those schemas.
  - Existing AEO tests pass because they use fake schema classes that define `schemas_found`, so the tests exercise a shape that production code does not produce.
- Concrete fix:
  ```python
  def _schema_objects(schema_result) -> list[dict]:
      schemas = getattr(schema_result, "raw_schemas", None)
      if schemas is None:
          schemas = getattr(schema_result, "schemas_found", [])
      return [item for item in schemas or [] if isinstance(item, dict)]

  # In _audit_paa()
  for schema in _schema_objects(schema_result):
      if schema.get("@type") == "FAQPage":
          faq_count = len(schema.get("mainEntity", []))
          break
  ```
  Use `raw_schemas` in all AEO schema checks, keep the fallback only for compatibility, and update tests to instantiate the real `SchemaResult(raw_schemas=[...])`.
- How I found this:
  - I was reviewing DOM-only audit helpers and noticed `audit_aeo.py` referencing `schemas_found`.
  - I searched the codebase and found `SchemaResult` defines `raw_schemas`, while `schemas_found` only appears in AEO tests and the AEO implementation.
  - I checked `audit_schema.py` and confirmed it appends parsed schema dicts to `result.raw_schemas`.
  - That means production data flows through a field AEO never reads, while tests pass by using fake objects with the wrong attribute.

### CUR-011: Marketing AI-Presence Robots Parser Misses Consecutive User-Agent Blocks

- Severity: Medium
- Confidence: High
- File path and lines: `src/geo_optimizer/core/audit_marketing/analysis.py:1207-1255`, `tests/test_core.py:171-176`
- What the problem is:
  - `_check_robots_txt()` implements its own robots parser for the marketing AI-presence report.
  - When it sees a `User-agent:` line, it replaces `current_agents` with a one-item list.
  - RFC-style robots groups commonly use consecutive `User-agent:` lines that share the following `Allow`/`Disallow` rules.
  - The main robots parser test suite already documents that consecutive agents should share rules, but this marketing-specific duplicate parser does not follow that behavior.
  - A robots file such as `User-agent: GPTBot`, `User-agent: ClaudeBot`, `Disallow: /` would only mark `ClaudeBot` as blocked in the marketing report, causing users to believe earlier AI crawlers are accessible when they are not.
- Concrete fix:
  ```python
  if lower.startswith("user-agent:"):
      agent = line[len("user-agent:"):].strip().lower()
      current_agents.append(agent)
      rules.setdefault(agent, [])
  ```
  Better, remove this duplicate parser and call the existing shared `parse_robots_txt()` logic used by `audit_robots.py`, then add a marketing test with consecutive `User-agent:` lines and an AI bot blocklist assertion.
- How I found this:
  - I read the marketing AI-presence helper because it fetches `/robots.txt` and directly affects the product's claim that AI crawlers can access a site.
  - The parser loop stood out because `current_agents = [agent]` resets the group on every `User-agent:` line.
  - I searched the tests and found `tests/test_core.py` already has `test_consecutive_agents_share_rules`, proving the repository expects consecutive agents to share a rule block.
  - Because the marketing helper reimplements parsing instead of using that tested parser, the main parser's coverage does not protect the marketing report.

### CUR-012: Marketing Report Emits Hardcoded Property-Management Guidance for Generic Sites

- Severity: Medium
- Confidence: High
- File path and lines: `src/geo_optimizer/core/audit_marketing/analysis.py:231-249`, `src/geo_optimizer/core/audit_marketing/analysis.py:424-465`, `src/geo_optimizer/core/audit_marketing/analysis.py:607-683`, `src/geo_optimizer/core/audit_marketing/analysis.py:891-902`
- What the problem is:
  - `audit_marketing()` defaults `vertical` to `"auto"` / `"generic"`, but several heuristics and recommendations are hardcoded for property management, Quebec locations, and the `Gestion Velora` example.
  - H2 quality checks suggest "Gestion de syndicat de copropriété à Montréal", "Gestion Airbnb Montréal", and "Pourquoi choisir Gestion Velora ?" even for unrelated SaaS, ecommerce, health, legal, or restaurant sites.
  - Image keyword scoring uses a property-management-specific regex, so non-real-estate sites can be penalized for not having filenames or alt text containing condo/property/rental terms.
  - LocalBusiness schema suggestions include a concrete `Gestion Velora` JSON-LD example in a generic audit path.
  - This makes the generated HTML/marketing report less ready for an AI assistant to execute because the action list can contain wrong vertical, city, and brand assumptions.
- Concrete fix:
  ```python
  @dataclass(frozen=True)
  class MarketingVerticalProfile:
      h2_keywords: tuple[str, ...]
      image_keywords: tuple[str, ...]
      example_h2s: tuple[str, ...]
      schema_example_name: str

  profile = get_marketing_vertical_profile(vertical, page_keyword=page_keyword, brand=brand)
  ```
  Move vertical-specific keywords and example copy into `models/config.py` or a dedicated vertical profile module. Use generic examples when the vertical is unknown, and only emit property-management examples when `vertical == "real-estate-proptech"` or a classifier confidently selects it. Add snapshot/unit tests that run `audit_marketing(..., vertical="saas")` and assert the output does not mention property-management examples or `Gestion Velora`.
- How I found this:
  - I reviewed the marketing analyzer after the user previously flagged that reports were not ready for AI to run the suggestions.
  - The module imports a vertical parameter and even defines `_MEMBERSHIP_BY_VERTICAL`, so hardcoded single-industry guidance in the generic paths stood out.
  - I followed the copywriting, image, and content-strategy results into the action planner and confirmed these strings become user-facing `issues`, `suggestions`, and `MarketingAction` content.
  - The code does not gate those examples on the real-estate vertical, so the issue is not just wording; it affects scoring and generated actions for every non-real-estate audit.

### CUR-013: Inverted Citability Checks Produce Wrong Top Improvements

- Severity: Medium
- Confidence: High
- File path and lines: `src/geo_optimizer/core/citability/__init__.py:310-324`, `src/geo_optimizer/core/citability/signals.py:321-394`, `src/geo_optimizer/core/citability/signals.py:513-565`, `src/geo_optimizer/core/citability/freshness.py:181-249`, `src/geo_optimizer/core/citability/freshness.py:255-309`
- What the problem is:
  - Citability improvement selection assumes `detected=False` means a desirable feature is missing, so it adds the matching recommendation to `top_improvements`.
  - Several "negative" checks use the opposite semantics: `detected=True` means the bad condition is present, while `detected=False` means the page is clean.
  - `keyword_stuffing` is special-cased correctly, but `no_negative_signals`, `no_content_decay`, and `no_stale_data` are not.
  - Clean pages with no negative signals, no content decay, or no stale data can therefore receive recommendations telling users to remove negative signals or update stale data that the audit did not find.
  - Pages with actual negative/stale problems may also fail to surface those fixes in the top-three recommendation list because `detected=True` suppresses the generic "undetected method" path.
- Concrete fix:
  ```python
  NEGATIVE_METHODS = {"keyword_stuffing", "no_negative_signals", "no_content_decay", "no_stale_data"}

  for method_name in _METHOD_ORDER:
      method = next((m for m in methods if m.name == method_name), None)
      if not method or method_name not in _IMPROVEMENT_SUGGESTIONS:
          continue
      needs_improvement = method.detected if method_name in NEGATIVE_METHODS else not method.detected
      if needs_improvement:
          improvements.append(_IMPROVEMENT_SUGGESTIONS[method_name])
  ```
  A cleaner longer-term fix is to add an explicit field such as `needs_improvement` or `polarity` to `MethodScore` so result aggregation does not infer recommendation semantics from `detected`. Add tests for clean and problematic pages covering `no_negative_signals`, `no_content_decay`, and `no_stale_data`.
- How I found this:
  - I reviewed the citability aggregator after the helper sweep because `top_improvements` is a user-facing report field.
  - The improvement loop at `citability/__init__.py:310-324` only special-cases `keyword_stuffing`, then treats every other `detected=False` method as missing.
  - I traced the negative-quality methods and confirmed `detect_negative_signals()`, `detect_content_decay()`, and `detect_stale_data()` intentionally compute high scores when clean but set `detected=True` only when penalties are present.
  - The mismatch is therefore in aggregation semantics, not in any one detector's score calculation.

### CUR-014: Citability JSON-LD Detectors Miss Common `@graph` Schemas

- Severity: Medium
- Confidence: High
- File path and lines: `src/geo_optimizer/core/citability/platform.py:150-165`, `src/geo_optimizer/core/citability/platform.py:226-241`, `src/geo_optimizer/core/citability/platform.py:326-338`, `src/geo_optimizer/core/citability/platform.py:365-385`, `src/geo_optimizer/core/citability/platform.py:540-553`, `src/geo_optimizer/core/citability/structure.py:100-121`, `src/geo_optimizer/core/citability/structure.py:1007-1041`, `src/geo_optimizer/core/citability/sources.py:240-254`, `src/geo_optimizer/core/audit_schema.py:30-37`
- What the problem is:
  - The main schema audit already recognizes `@graph` JSON-LD because popular SEO plugins such as Yoast and RankMath wrap schemas that way.
  - `citability/structure.py` also defines `_iter_jsonld_items()` that expands nested `@graph` entries.
  - Several newer citability detectors still parse JSON-LD directly as `data if list else [data]` and inspect only the top-level dict.
  - Product, ChatGPT Shopping, speakable, `sameAs`, `inLanguage`, blog article, and aggregate-rating social-proof signals are missed when the schema lives under `{"@graph": [...]}`.
  - That creates false negatives in exactly the schema format the rest of the project already treats as normal.
- Concrete fix:
  ```python
  from geo_optimizer.core.citability.structure import _iter_jsonld_items, _jsonld_types

  for item in _iter_jsonld_items(soup):
      if "Product" in _jsonld_types(item):
          product_schema = item
          break
  ```
  Move the JSON-LD iterator to `citability/_helpers.py` to avoid structure-to-platform coupling, then update all direct JSON-LD loops in `platform.py`, `sources.py`, and `detect_blog_structure()` to use it. Add regression tests with a Yoast-style `{"@context": "...", "@graph": [...]}` payload for Product, Article/BlogPosting, sameAs, speakable, inLanguage, and AggregateRating.
- How I found this:
  - While auditing citability modules, I searched for JSON-LD parsing and compared each detector against the main `audit_schema.py` behavior.
  - `audit_schema.py` explicitly unpacks `@graph`, and `citability/structure.py` has a local `_iter_jsonld_items()` helper that does the same.
  - The platform, source, and blog-structure detectors cited above use a direct top-level parse pattern instead.
  - Because these detectors return `detected=False` when no schema is found, the missed `@graph` entries flow directly into lower scores and incorrect recommendations.

### CUR-015: Schema Validator Rejects Common `@graph` JSON-LD Bundles

- Severity: Low
- Confidence: High
- File path and lines: `src/geo_optimizer/core/schema_validator.py:14-50`, `src/geo_optimizer/core/schema_validator.py:90-101`, `src/geo_optimizer/mcp/server.py:300-327`, `src/geo_optimizer/core/audit_schema.py:30-37`, `tests/test_core.py:750-918`
- What the problem is:
  - `validate_jsonld()` requires the top-level JSON object to include `@context` and `@type`.
  - Yoast/RankMath-style JSON-LD often uses a top-level object with `@context` and `@graph`, where each graph node has its own `@type`.
  - The main audit parser already accepts this format, but the reusable schema validator and MCP `geo_schema_validate` tool call it directly and therefore return `Missing required field: @type` for valid graph bundles.
  - Existing validator tests cover direct objects, type arrays, invalid JSON, and strict URL checks, but they do not cover `@graph` or top-level JSON-LD arrays.
  - Users and agents using the MCP validator can be told valid schema is invalid, while the audit itself reports schema successfully.
- Concrete fix:
  ```python
  def _iter_schema_nodes(data: object) -> list[dict]:
      pending = data if isinstance(data, list) else [data]
      nodes: list[dict] = []
      while pending:
          item = pending.pop(0)
          if not isinstance(item, dict):
              continue
          graph = item.get("@graph")
          if isinstance(graph, list):
              pending.extend(graph)
          if item.get("@type"):
              nodes.append(item)
      return nodes
  ```
  Have `validate_jsonld_string()` and `validate_jsonld()` accept graph/list payloads, validate the matching requested type when `schema_type` is provided, and report a clear aggregate error when no matching node exists. Add tests for top-level `@graph` with `WebSite` and `FAQPage` nodes and a JSON-LD array with multiple schema types.
- How I found this:
  - After finding direct JSON-LD parse gaps in citability, I checked whether the standalone validator shared the same `@graph` support as `audit_schema.py`.
  - `schema_validator.py` checks only the top-level `@type`, while `audit_schema.py` explicitly expands `@graph`.
  - I followed the validator into `mcp/server.py` and confirmed it powers the public `geo_schema_validate` tool.
  - I reviewed the validator tests and found no `@graph` regression case, explaining why the mismatch can persist even though `audit_schema.py` handles the format.

### CUR-016: Platform 500 Handlers Expose Internal Exception Text

- Severity: Medium
- Confidence: High
- File path and lines: `src/geo_optimizer/web/platform_routes.py:44-53`, `src/geo_optimizer/web/platform_routes.py:675-704`, `src/geo_optimizer/web/platform_routes.py:788-806`, `src/geo_optimizer/web/platform_routes.py:895-919`, `src/geo_optimizer/web/platform_routes.py:930-937`, `src/geo_optimizer/web/platform_routes.py:967-987`
- What the problem is:
  - Auth endpoints now translate unexpected failures into generic messages such as `"Login failed. Try again soon."`, and storage runtime errors go through `_platform_service_http_error()`.
  - Several non-auth platform endpoints still catch broad `Exception` and return `HTTPException(status_code=500, detail=str(exc))`.
  - These routes cover weekly evidence reports, hosted collection queue/run, SERP checks, and benchmark runs.
  - A production exception from provider setup, artifact storage, Lighthouse/PageSpeed, SQLite/Supabase, JSON normalization, or filesystem paths can therefore be returned to the browser as API JSON.
  - That creates avoidable information disclosure and inconsistent UX; users may see stack-adjacent provider or storage details instead of a stable, actionable failure message.
- Concrete fix:
  ```python
  except Exception as exc:
      _logger.exception("Platform benchmark run failed")
      raise HTTPException(status_code=500, detail="Benchmark run failed. Try again soon.") from exc
  ```
  Apply the same pattern to weekly report, hosted collection, worker collection, and SERP-check endpoints. Keep `ValueError` as user-correctable 400s, route known storage `RuntimeError`s through `_platform_service_http_error()`, and add API tests that monkeypatch each service call to raise `RuntimeError("secret/path/provider detail")` or `Exception("internal detail")` and assert the response does not include the internal string.
- How I found this:
  - While reviewing the platform templates, I followed their `fetch('/api/v1/...')` calls back to the route handlers.
  - The auth routes had recently been hardened to avoid raw `"Internal Server Error"` / non-JSON client failures, so the remaining broad `detail=str(exc)` handlers stood out as inconsistent.
  - I searched the web routes for `raise HTTPException(status_code=500, detail=str(exc))` and found five still-exposed paths.
  - I checked the app-level body-size middleware and confirmed these are not a request-size issue; the problem is specifically error-detail disclosure on unexpected failures.

### CUR-017: Composite Action Deletes the JSON Report Before Warning Enforcement

- Severity: Low
- Confidence: High
- File path and lines: `action.yml:90-111`, `action.yml:139-151`
- What the problem is:
  - The composite GitHub Action always generates `geo-score-tmp.json` first, then `Extract score and band` reads it and deletes it with `rm -f geo-score-tmp.json`.
  - The later `Check warnings` step reads `${{ steps.audit.outputs.report_path }}` only for `format=json`; for `sarif`, `junit`, or `text`, it tries to read `geo-score-tmp.json` after that file has already been deleted.
  - Because the warning counter redirects Python errors to `/dev/null` and falls back to `echo "0"`, `fail-on-warning: true` silently becomes ineffective for non-JSON output formats.
- Concrete fix:
  ```yaml
  - name: Extract score and band
    id: extract
    shell: bash
    run: |
      SCORE=$(python3 -c "import json; d=json.load(open('geo-score-tmp.json')); print(d.get('score', 0))")
      BAND=$(python3 -c "import json; d=json.load(open('geo-score-tmp.json')); print(d.get('band', 'critical'))")
      echo "score=${SCORE}" >> "$GITHUB_OUTPUT"
      echo "band=${BAND}" >> "$GITHUB_OUTPUT"

  - name: Check warnings
    if: inputs.fail-on-warning == 'true'
    shell: bash
    run: |
      WARNINGS=$(python3 -c "import json; d=json.load(open('geo-score-tmp.json')); print(len([c for c in d.get('checks', []) if c.get('severity') == 'warning' and c.get('passed') is False]))")
      if [ "${WARNINGS}" -gt 0 ]; then
        echo "::error::Found ${WARNINGS} warnings (fail-on-warning is enabled)"
        exit 1
      fi

  - name: Cleanup temporary JSON
    if: always()
    shell: bash
    run: rm -f geo-score-tmp.json
  ```
  Alternatively, write a separate `json-report-path` output and make all later JSON consumers read that path without deleting it until the end.
- How I found this:
  - While auditing root configuration and CI surfaces, I read the composite action as executable code rather than treating it as docs.
  - The action intentionally creates a JSON report even for SARIF/JUnit/text output so later steps can extract structured fields.
  - The `rm -f geo-score-tmp.json` cleanup occurs immediately after score extraction, but warning enforcement is a later step and still depends on that temp file for non-JSON formats.
  - The `2>/dev/null || echo "0"` fallback confirmed the failure mode is silent success instead of an obvious action failure.

### CUR-018: Static Site Agent-Facing Docs Still Advertise Older MCP/Method Counts

- Severity: Low
- Confidence: High
- File path and lines: `site/_layouts/default.html:187`, `site/llms.txt:21`, `site/ai/faq.json:16-17`, plus current references in `README.md:268-273`, `site/index.md:45`, `docs/mcp-server.md:3`, `docs/geo-methods.md:8`
- What the problem is:
  - The current README, packaged docs, and site index describe GEOSITION as having 12 MCP tools and 47 GEO methods.
  - The Jekyll sidebar still labels the methods page as `42 Methods`, and crawler/agent-facing files still say the MCP server has 10 tools.
  - This creates inconsistent guidance for users and AI crawlers consuming `/llms.txt` or `/ai/faq.json`; they may understate available capabilities or suspect the docs are stale.
- Concrete fix:
  ```text
  site/_layouts/default.html: change "42 Methods" to "47 Methods"
  site/llms.txt: change "10 tools and 5 resources" to "12 tools and 5 resources"
  site/ai/faq.json: change "MCP server with 10 tools" to "MCP server with 12 tools"
  ```
  Add these static-site files to the same docs-count update checklist used when MCP tools or citability method counts change.
- How I found this:
  - While auditing `site/`, I compared static site copy against the already-reviewed current README and packaged web docs.
  - `README.md` and `docs/mcp-server.md` now agree on 12 MCP tools, while `site/llms.txt` and `site/ai/faq.json` still state 10.
  - `docs/geo-methods.md` and `site/index.md` correctly state 47 methods, while the site layout navigation still says 42.
  - I ruled out runtime scoring impact because these are static docs/crawler assets, not code paths used by audit execution.

### CUR-019: Installer and Getting-Started Docs Still Point at the Old Package/Install Model

- Severity: Medium
- Confidence: High
- File path and lines: `install.sh:5-7`, `install.sh:28-32`, `update.sh:18`, `docs/getting-started.md:34-64`, `docs/getting-started.md:141-147`, `src/geo_optimizer/web/docs/getting-started.md:27-57`, `pyproject.toml:5-7`, `README.md:38-44`
- What the problem is:
  - The project package is now `geosition`, and the README quick start tells users to run `pip install geosition`.
  - `install.sh` and `update.sh` still install/upgrade `geo-optimizer-skill`.
  - The getting-started docs describe an older installer that clones the repository, creates `~/geosition/.venv`, creates a `./geo` wrapper, supports `--dir`, and later pulls commits while preserving that wrapper.
  - The current `install.sh` does none of those things; it only checks Python, runs `pip install geo-optimizer-skill`, verifies `geo --version`, and prints `geosition init/start/worker` commands.
  - New users can therefore install the wrong package, follow non-existent installer flags/paths, or expect wrapper/update behavior that will not exist on their machine.
- Concrete fix:
  ```bash
  # install.sh / update.sh
  python3 -m pip install --upgrade geosition
  geo --version
  ```
  Then rewrite both `docs/getting-started.md` and `src/geo_optimizer/web/docs/getting-started.md` so the recommended path is `pip install geosition` or the real installer behavior. Remove the `--dir`, wrapper, and `git pull` claims unless the scripts are reworked to implement them. Also ensure the printed quick-start commands in `install.sh` match real `geo`/`geosition` commands that are tested in CI.
- How I found this:
  - While scanning docs and root scripts, I compared the user-facing install paths against `pyproject.toml`, which declares the current package name as `geosition`.
  - `README.md` already uses the new package name, but `install.sh` and `update.sh` still call `geo-optimizer-skill`.
  - The docs claim clone/venv/wrapper behavior, so I opened `install.sh` and verified the script contains no clone, venv creation, wrapper creation, or argument parsing.
  - I checked the packaged web copy of getting-started and confirmed it repeats the same stale installer instructions, making this a live web-docs issue as well as repository-doc drift.

### CUR-020: `geo full` Classifies GEO Scores With Hard-Coded Bands That Drift From Central Config

- Severity: Low
- Confidence: High
- File path and lines: `src/geo_optimizer/cli/fullaudit_cmd.py:65-77`, `src/geo_optimizer/cli/fullaudit_cmd.py:392-397`, `src/geo_optimizer/cli/fullaudit_cmd.py:1269-1271`, `src/geo_optimizer/cli/fullaudit_cmd.py:1497-1504`, `src/geo_optimizer/models/config.py:697-701`
- What the problem is:
  - Central scoring bands define `excellent=86-100`, `good=68-85`, `foundation=36-67`, and `critical=0-35`.
  - The `geo full` report helper instead uses `80/60/30` thresholds in `_score_color()` and `_band()`.
  - `geo full` applies those helpers to `result.score`, so a GEO score of 80 is shown as "excellent" in the full audit report even though the canonical audit band is "good".
  - This creates conflicting user-facing guidance between `geo audit` and `geo full`, and it can make the AI-generated strategic analysis/report summary overstate readiness.
- Concrete fix:
  ```python
  from geo_optimizer.core.scoring import get_score_band

  def _band(score: int) -> tuple[str, str]:
      band_key = get_score_band(score)
      return band_key, "moderate" if band_key == "foundation" else band_key
  ```
  Use `SCORE_BANDS` or `get_score_band()` for the GEO score path. If marketing/CRO/performance scores intentionally use different thresholds, split those into clearly named helpers such as `_marketing_band()` so GEO reporting cannot drift silently.
- How I found this:
  - While reviewing the AI-context score-band docs, I checked the live source of truth in `models/config.py` and then searched for hard-coded band thresholds.
  - `fullaudit_cmd.py` stood out because other formatters import `SCORE_BANDS`, but `geo full` defines local `80/60/30` helpers.
  - I followed `_band()` and `_score_color()` into the report rendering and markdown export paths and confirmed they are applied to `result.score`, not only separate marketing metrics.
  - I ruled out this being a stale comment by reading the current line-numbered source and the central config values in the same pass.

### CUR-021: Tracker Cloud Sync Drops Local Save Fallback When Supabase Writes Fail

- Severity: Medium
- Confidence: High
- File path and lines: `apps/geo-aeo-tracker/lib/client/cloud-mode.ts:22-45`, `apps/geo-aeo-tracker/lib/client/sovereign-store.ts:53-73`, `apps/geo-aeo-tracker/lib/client/sovereign-store.ts:97-110`, `apps/geo-aeo-tracker/components/sovereign-dashboard.tsx:380-383`, `apps/geo-aeo-tracker/README.md:131-132`, `apps/geo-aeo-tracker/README.md:234-236`
- What the problem is:
  - Cloud sync defaults on whenever `NEXT_PUBLIC_CLOUD_STORAGE_ENABLED=true` and the user has not opted out.
  - Reads are resilient: `loadSovereignValue()` catches cloud failures and falls back to IndexedDB.
  - Writes are not resilient: `saveSovereignValue()` awaits `cloudPut()` before mirroring to IndexedDB. If `/api/state` fails because Supabase is paused, misconfigured, rate-limited, or unavailable, the local mirror never happens.
  - The dashboard calls `saveSovereignValue(...)` inside an effect without awaiting or catching the promise, so users get neither a visible error nor a durable local copy of edits made during the outage.
  - The README explicitly warns that free Supabase projects can pause after inactivity and claims IndexedDB is the fallback when cloud fails, which makes this a likely production/data-integrity issue for the advertised free setup.
- Concrete fix:
  ```ts
  export async function saveSovereignValue<T>(key: string, value: T): Promise<void> {
    await set(key, value);
    try {
      window.localStorage.setItem(key, JSON.stringify(value));
    } catch {
      // IndexedDB remains the durable local fallback.
    }
    if (isCloudActive()) {
      await cloudPut(key, value);
    }
  }
  ```
  Persist to IndexedDB before attempting cloud writes, return/report cloud sync status separately from local durability, and have dashboard callers catch failures so users see "saved locally, cloud sync failed" rather than silently losing data.
- How I found this:
  - I audited the tracker client after the server/API route pass and followed the persistence abstraction from `cloud-mode.ts` into `sovereign-store.ts`.
  - The read path had an explicit cloud-failure fallback, so I checked whether the write path had the same guarantee.
  - The write path awaits `cloudPut()` before any IndexedDB write, and the dashboard effect invokes the async save without error handling. That confirms a cloud failure prevents local persistence.
  - I compared this behavior with the README and changelog cloud-sync claims, plus the documented Supabase free-tier pause caveat, to confirm the failure mode is not purely theoretical.

### CUR-022: Tracker Locks Vulnerable Next.js and Runtime Transitive Packages

- Severity: High
- Confidence: High
- File path and lines: `apps/geo-aeo-tracker/package.json:17`, `apps/geo-aeo-tracker/package.json:29`, `apps/geo-aeo-tracker/package-lock.json:14`, `apps/geo-aeo-tracker/package-lock.json:469`, `apps/geo-aeo-tracker/package-lock.json:5783-5789`, `apps/geo-aeo-tracker/package-lock.json:6260-6262`, `apps/geo-aeo-tracker/lib/server/gemini-grounding.ts:40-45`, `apps/geo-aeo-tracker/app/api/bulk-sro/route.ts:1-7`, `.github/workflows/ci.yml:107-111`
- What the problem is:
  - `apps/geo-aeo-tracker` pins the public Next.js runtime to `next@16.1.6` and `eslint-config-next@16.1.6`.
  - A live `npm --prefix apps/geo-aeo-tracker audit --audit-level=high --json` reports 10 advisories: 1 critical, 4 high, and 5 moderate.
  - The direct `next` package is flagged high with a non-major fix available at `next@16.2.9`; advisories include Server Components denial-of-service, middleware/proxy bypass, WebSocket-upgrade SSRF, and related App Router/runtime issues.
  - The installed `@google/genai` dependency brings in `protobufjs@7.5.4`, which the audit flags critical/high for code-injection and denial-of-service classes. This dependency is reachable from the server-side Gemini grounding path used by the bulk SRO API.
  - CI installs and builds the tracker submodule but does not run `npm audit`, so new high/critical JavaScript advisories can merge even though the Python job already runs `pip-audit`.
- Concrete fix:
  ```bash
  cd apps/geo-aeo-tracker
  npm install next@16.2.9 eslint-config-next@16.2.9
  npm update @google/genai protobufjs flatted minimatch picomatch ws postcss ajv brace-expansion
  npm audit --audit-level=high
  npm run build
  ```
  Commit the updated `package.json` and `package-lock.json`, then add an npm dependency-audit step to the `geo-aeo-tracker` CI job after `npm ci` and before `npm run build`. If any advisory remains because an upstream package has not released a fix, document the reachability analysis and a temporary ignore with an expiry date.
- How I found this:
  - After completing source-file coverage, I moved to dependency verification because the scan log already identified lockfiles as in scope while vendored dependency directories were excluded.
  - I first ran `npm --prefix apps/geo-aeo-tracker audit --audit-level=high --json` in the sandbox; it failed with DNS resolution for `registry.npmjs.org`, so I reran the same command with network escalation to get the current advisory feed.
  - I then tied the audit output back to checked-in evidence: `package.json` and `package-lock.json` pin `next@16.1.6`, the lockfile shows `@google/genai` depends on `protobufjs`, and `gemini-grounding.ts` dynamically imports `@google/genai` from a server-side route path.
  - I checked `.github/workflows/ci.yml` and found the tracker job runs `npm ci` plus `npm run build`, but no `npm audit` equivalent. That confirms the repository has a Python dependency audit gate but not a JavaScript one for this deployed surface.

### CUR-023: Password Reset Links Trust Host-Derived Base URLs While Python Runtime Dependencies Resolve Vulnerable Packages

- Severity: High
- Confidence: High
- File path and lines: `pyproject.toml:31-36`, `apps/ai-scraper-api/requirements.txt:1-2`, `src/geo_optimizer/web/app.py:155-167`, `src/geo_optimizer/web/platform_routes.py:692-699`, `src/geo_optimizer/saas/service.py:60-69`, `src/geo_optimizer/utils/http.py:142-164`, `src/geo_optimizer/utils/http.py:233-241`
- What the problem is:
  - A live `pip-audit` run against the root project resolved 5 known vulnerabilities in 4 packages; the AI scraper requirements resolved 2 known vulnerabilities in 2 packages.
  - The highest-confidence reachable issue is the FastAPI/Starlette runtime: the audit resolved vulnerable `starlette==0.49.3`, and the platform password-reset route passes `str(request.base_url)` into reset URL construction.
  - The app adds custom body/security middleware and CORS middleware, but no `TrustedHostMiddleware` or configured canonical platform URL guard. That leaves reset-link generation dependent on the inbound Host/proxy URL interpretation.
  - `request_password_reset()` embeds that base URL directly into `/platform/reset-password?token=...` and sends it through Plunk, webhook, or SMTP when configured. A poisoned Host/base URL can therefore produce reset emails with the right token on the wrong origin.
  - The same audit also resolved vulnerable `urllib3==2.6.3` while the secure fetch stack streams untrusted external responses with `requests`/`urllib3`. The existing size counter is valuable, but the advisory is specifically about decompression behavior before the fixed `urllib3` release.
- Concrete fix:
  ```python
  from starlette.middleware.trustedhost import TrustedHostMiddleware

  _ALLOWED_HOSTS = [h for h in os.environ.get("GEOSITION_ALLOWED_HOSTS", "").split(",") if h]
  if _ALLOWED_HOSTS:
      app.add_middleware(TrustedHostMiddleware, allowed_hosts=_ALLOWED_HOSTS)
  ```
  Add a required production `GEOSITION_PUBLIC_BASE_URL`/canonical URL setting for password reset links and stop deriving reset-email origins from `request.base_url`. Then constrain dependency ranges so current installs resolve patched packages, and add CI coverage for `pip-audit -r apps/ai-scraper-api/requirements.txt` in addition to the root package audit. Regression tests should send forgot-password requests with hostile Host headers and assert outbound reset links still use the canonical configured origin.
- How I found this:
  - After adding the tracker npm finding, I installed `pip-audit` into a throwaway `/private/tmp` venv and ran `pip-audit --cache-dir /private/tmp/geo-pip-audit-cache --progress-spinner off --format json .` plus the same command with `-r apps/ai-scraper-api/requirements.txt`.
  - I did not treat every advisory as a finding. I searched for the specific vulnerable helper calls and URL-construction patterns: no use of `requests.utils.extract_zipped_paths()`, no `dotenv.set_key()`/`unset_key()` calls, and no explicit trusted-host middleware.
  - The Starlette advisory matched a real application path because `api_forgot_password()` supplies `request.base_url`, and `request_password_reset()` puts that value into externally delivered reset links.
  - I also checked the HTTP stack and confirmed untrusted audit targets are read via streaming `requests` responses, making the `urllib3` resource-consumption advisory worth tracking alongside the reset-link issue rather than ignoring the Python audit result as CI-only noise.

### CUR-024: Tracker SRO Tab Never Collects Gemini Grounding Data

- Severity: Medium
- Confidence: High
- File path and lines: `apps/geo-aeo-tracker/components/dashboard/tabs/sro-analysis-tab.tsx:53-60`, `apps/geo-aeo-tracker/components/dashboard/tabs/sro-analysis-tab.tsx:161-188`, `apps/geo-aeo-tracker/components/dashboard/tabs/sro-analysis-tab.tsx:267-283`, `apps/geo-aeo-tracker/components/dashboard/tabs/sro-analysis-tab.tsx:366-385`, `apps/geo-aeo-tracker/app/api/bulk-sro/route.ts:59-66`, `apps/geo-aeo-tracker/app/api/bulk-sro/route.ts:101-124`, `apps/geo-aeo-tracker/app/api/sro-analyze/route.ts:28-36`
- What the problem is:
  - The SRO tab tells users the first stage is "Running Gemini Grounding..." and has UI to display Gemini grounding selection rate, target-source snippets, and source counts.
  - The actual client flow initializes `grounding` to `null`, calls `/api/analyze` with a prompt asking an LLM to "Call the /api/sro-analyze endpoint", ignores the response, and then leaves `grounding` as `null`.
  - The final `/api/sro-analyze` request therefore sends `grounding: null`, so the report is generated without the selection-rate evidence that the UI promises.
  - The bulk SRO route already has the correct server-side pattern: it calls `analyzeGrounding(item.keyword, item.url)`, passes the resulting grounding object into `analyzeSRO()`, and includes it in the streamed result.
  - Users running the single-page SRO tab can get weaker, less evidence-backed recommendations than bulk analysis for the same URL and keyword.
- Concrete fix:
  ```ts
  const resp = await fetch("/api/grounding", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ keyword: s.keyword, targetUrl: s.targetUrl }),
  });
  if (resp.ok) {
    grounding = await resp.json();
  }
  ```
  Add a dedicated authenticated/server-side grounding API route that wraps `analyzeGrounding()` with the same schema/rate-limit/error behavior as the other SRO routes, or refactor the tab to use the existing `/api/bulk-sro` pipeline for single-item runs. Then assert in a component or route test that a successful grounding response is passed into `/api/sro-analyze` and renders the Gemini Grounding panel.
- How I found this:
  - I ran a TODO/FIXME/temporary-marker sweep after the dependency and secret scans.
  - The comment in `sro-analysis-tab.tsx` said grounding is skipped because there is no dedicated grounding route, which contradicted the visible stage label and the existing grounding summary UI.
  - I traced the state variable through the single-page SRO flow and confirmed the `/api/analyze` response is assigned to `void resp`, never parsed into `grounding`.
  - I compared the single-tab flow with `app/api/bulk-sro/route.ts`, where the server correctly calls `analyzeGrounding()` and passes its result into `analyzeSRO()`. That made the defect high-confidence and gave a clear local implementation pattern.

## Current Pass Revalidation Notes

- `AUD-001` appears resolved in current code: `src/geo_optimizer/saas/domain_verify.py` now unpacks `validate_public_url()` as two values and checks `response is None` after `fetch_url()`.
- `AUD-002` appears resolved in current code: `apps/ai-scraper-api/src/auth.py` now rejects empty or placeholder admin keys before comparing bearer tokens.
- `AUD-003` appears resolved in current code for the previously cited user-controlled flows: Bing redirect resolution and competitor URL fetching now use `fetch_url()`, and media HEAD requests validate DNS and disable redirects.
- `AUD-004` appears resolved in current code: `src/geo_optimizer/utils/http.py` now has `_pinning_ctx`, and `_pinned_getaddrinfo()` reads context-local pinning before thread-local pinning.
- `AUD-005` appears resolved in current code: `src/geo_optimizer/core/collection/store.py` sanitizes run, provider, prompt, and suffix segments before writing raw/rendered artifacts.
- `AUD-006` appears resolved in current code: `src/geo_optimizer/storage/artifacts.py` now resolves artifact keys under `base_dir` and rejects escaped `file://` reads.
- `AUD-007` appears resolved in current code: `src/geo_optimizer/core/site_integrator.py` and `src/geo_optimizer/cli/fix_cmd.py` both route generated file names through `resolve_fix_target()`.
- `AUD-008` appears resolved in current code: `src/geo_optimizer/core/collection/adapters/brightdata_browser.py` validates configured tracker URLs and rejects non-public targets, while explicitly allowing localhost development.
- `AUD-009` appears resolved in current code: `src/geo_optimizer/storage/paths.py` sanitizes S3 org/category/run/filename segments independently.

## Previous Findings Pending Revalidation

### AUD-001: HTTPS Domain Verification Crashes Before Fetch

- Severity: Medium
- Confidence: High
- File path and lines: `src/geo_optimizer/saas/domain_verify.py:54-67`
- What the problem is:
  - `verify_https_file()` calls `validate_public_url(target)` and unpacks it as `ok, err, _ips`, but `validate_public_url()` returns only `(ok, err)`. Any HTTPS verification attempt raises `ValueError: not enough values to unpack` before the verification file is fetched.
  - The same block also assumes `fetch_url()` always returns a response; if the secure fetch returns `(None, error)`, `response.text` would raise an attribute error and obscure the real network/validation failure.
- Concrete fix:
  ```python
  ok, err = validate_public_url(target)
  if not ok:
      return False, err or "Invalid verification URL"

  response, fetch_error = fetch_url(target, timeout=15)
  if response is None:
      return False, fetch_error or "Could not fetch verification file"
  body = (response.text or "")[:2000]
  ```
- How I found this:
  - I started with the highest-risk boundary modules and read `src/geo_optimizer/saas/domain_verify.py` after scanning for direct network calls.
  - The import list showed both `validate_public_url` and `fetch_url`, so I checked their return contracts in `src/geo_optimizer/utils/validators.py` and `src/geo_optimizer/utils/http.py`.
  - `validate_public_url()` delegates to `resolve_and_validate_url()` but returns only two values. That made the three-target assignment in `verify_https_file()` an immediate, deterministic crash.
  - I ruled out a test-only mismatch by confirming the function definition rather than relying on call-site assumptions.

### AUD-002: Scraper API Admin Auth Uses a Known Default Secret

- Severity: High
- Confidence: High
- File path and lines: `apps/ai-scraper-api/src/config.py:18-22`, `apps/ai-scraper-api/src/auth.py:22-28`
- What the problem is:
  - The secondary scraper API defaults `admin_key` to `change-me-in-production`.
  - Admin routes create and delete API keys. If the service is deployed without setting `ADMIN_KEY`, anyone who knows or guesses the documented placeholder can authenticate as admin.
- Concrete fix:
  ```python
  _PLACEHOLDER_ADMIN_KEYS = {"", "change-me-in-production"}

  if settings.admin_key.strip() in _PLACEHOLDER_ADMIN_KEYS:
      raise HTTPException(
          status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
          detail="Admin key is not configured",
      )
  ```
- How I found this:
  - While reading all `apps/ai-scraper-api/src/*` files, I traced admin-only routes in `main.py` to the `require_admin()` dependency in `auth.py`.
  - `require_admin()` compares the bearer token directly against `settings.admin_key`, so I opened `config.py` to verify how the value is sourced.
  - The default was a known placeholder string. Because `/v1/keys` mints new API keys and `/v1/keys` DELETE removes them, this is a real authorization failure when configuration is missed.
  - I ruled out compensating controls in the same app: CORS is configurable but defaults to `*`, and there is no startup failure or admin-route fail-closed check for the placeholder.

### AUD-003: Core Competitor and Media Fetches Bypass SSRF Protections

- Severity: High
- Confidence: High
- File path and lines: `src/geo_optimizer/core/audit_serp.py:226-240`, `src/geo_optimizer/core/audit_serp.py:271-288`, `src/geo_optimizer/core/audit_media.py:45-55`
- What the problem is:
  - `audit_serp` fetches Bing redirect URLs and competitor URLs with raw `requests.head/get(... allow_redirects=True)`.
  - `rival_urls` can be supplied by users/CLI, and automated SERP result URLs are untrusted external data. Following redirects without revalidation can reach private or cloud metadata addresses.
  - `audit_media` extracts media URLs from audited HTML and performs raw HEAD requests with redirects. A page owner can point media tags at internal addresses and make the server request them.
- Concrete fix:
  ```python
  response, err = fetch_url(url, timeout=10)
  if err or response is None or response.status_code != 200:
      return comp
  ```
  For media HEAD checks, validate and DNS-pin first, then issue a non-redirecting HEAD request through the pinned session.
- How I found this:
  - I ran a risky-pattern sweep over `src/geo_optimizer/core` for `requests.*`, `allow_redirects=True`, subprocess, and file operations.
  - I then read `audit_serp.py` and traced `rival_urls` from `audit_serp()` into `_analyze_competitor()`, confirming user-provided/manual URLs reach raw `requests.get`.
  - I checked `audit_media.py` and confirmed media URLs are resolved from page-controlled `<video>`, `<audio>`, and `<a>` attributes before raw HEAD requests.
  - I compared those flows with the hardened HTTP contract in `utils/http.py`, which provides DNS pinning, redirect revalidation, and response-size caps. These call sites bypassed that contract.

### AUD-004: Async DNS Pinning Uses Shared Thread-Local State

- Severity: High
- Confidence: High
- File path and lines: `src/geo_optimizer/utils/http.py:87-101`, `src/geo_optimizer/utils/http_async.py:25-29`, `src/geo_optimizer/utils/http_async.py:75-88`, `src/geo_optimizer/utils/http_async.py:137-141`
- What the problem is:
  - `http_async.py` defines a context variable for per-coroutine DNS pinning, but the global patched resolver in `http.py` only reads `_pinning_local`.
  - In asyncio, multiple fetches share one thread, so one coroutine can overwrite another coroutine's thread-local pin before DNS resolution occurs.
  - Redirect targets are revalidated, but `_redir_ips` is discarded and the active pin is not updated before the next `client.get(current_url)`.
- Concrete fix:
  ```python
  _pinning_ctx = contextvars.ContextVar("_pinning_ctx", default=None)

  def _active_pin():
      return _pinning_ctx.get() or getattr(_pinning_local, "pin", None)
  ```
  Then set the context pin for each async request and update it with redirect IPs before the next request.
- How I found this:
  - While reading the boundary modules, the comment in `http_async.py` explicitly claimed contextvars fixed async pinning.
  - I compared that with `_pinned_getaddrinfo()` in `http.py`, which is the actual monkey-patched resolver used by both sync requests and httpx.
  - The resolver ignored the async context variable entirely. I then followed the redirect loop and saw `_redir_ips` was validated but never assigned to the active pin.
  - This is high-confidence because the code paths are deterministic and the shared-thread async model makes thread-local state the wrong isolation primitive.

### AUD-005: Collection Artifact Filenames Allow Path Traversal

- Severity: Medium
- Confidence: High
- File path and lines: `src/geo_optimizer/core/collection/store.py:42-60`, `src/geo_optimizer/core/collection/store.py:77-82`
- What the problem is:
  - `CollectionArtifactStore.save_raw()` and `save_rendered_html()` concatenate `provider` and `prompt_id` directly into filenames.
  - Prompt IDs can come from imported prompt JSON. A value containing path separators, such as `../../outside`, can make the resulting path escape the intended run directory.
- Concrete fix:
  ```python
  safe_provider = _safe_segment(provider, fallback="provider")
  safe_id = _safe_segment(prompt_id, fallback="prompt")
  filename = f"{safe_provider}_{safe_id}.{safe_suffix}"
  path = directory / filename
  path.relative_to(directory)
  ```
- How I found this:
  - I read the collection pipeline and store after the risky-pattern sweep flagged raw artifact writes.
  - `load_prompt_specs()` accepts prompt IDs from JSON and `collect_and_normalize()` passes them through to `save_raw()`.
  - `save_raw()` used the prompt ID inside a path without `Path(...).name`, character filtering, or a `relative_to()` containment check.
  - I ruled out provider registry protection as sufficient because the prompt ID alone can introduce `../` path segments.

### AUD-006: Local Artifact Store Allows Escaped File Writes and Reads

- Severity: Medium
- Confidence: High
- File path and lines: `src/geo_optimizer/storage/artifacts.py:53-95`
- What the problem is:
  - `LocalArtifactStore.save_text()` previously wrote `self.base_dir / key` directly, and `read_text()` accepted both relative keys and `file://` paths without checking that the resolved path remained inside the artifact root.
  - Any caller that passed a user-derived artifact key or URI could write outside the configured collection directory or read arbitrary local text files available to the process.
- Concrete fix:
  ```python
  def _resolve_under_base(self, key: str) -> Path:
      relative = Path(key)
      if relative.is_absolute() or ".." in relative.parts:
          raise ValueError("Artifact key must be a relative path inside the artifact store")
      path = (self.base_dir / relative).resolve()
      path.relative_to(self.base_dir.resolve())
      return path
  ```
  `save_json()`, `save_text()`, and relative `read_text()` now use the containment helper, and `file://` reads are rejected unless the target is under `base_dir`.
- How I found this:
  - While finishing the already-marked storage area, I read `src/geo_optimizer/storage/artifacts.py` instead of relying on the prior collection-store fix.
  - The earlier `AUD-005` path traversal pattern made me inspect all artifact key construction and local filesystem operations.
  - `_path_for_key()` partially protected `save_json(run_id=...)` by using `Path(key).name`, but `save_text()` bypassed `_path_for_key()` and `read_text()` trusted `file://` paths outright.
  - I confirmed the issue with targeted tests that attempt `../outside.txt` writes, relative escaped reads, and escaped `file://` reads; the fixed store raises `ValueError` and leaves the outside file absent.

### AUD-007: Generated Fix Filenames Can Escape Output and Repository Roots

- Severity: Medium
- Confidence: High
- File path and lines: `src/geo_optimizer/core/site_integrator.py:42-80`, `src/geo_optimizer/cli/fix_cmd.py:148-164`
- What the problem is:
  - `apply_fix_plan_to_repo()` previously wrote `public_root / item.file_name`, and `geo fix --apply` wrote `output_path / fix_item.file_name` directly.
  - Built-in fix generators currently emit safe names, but `FixItem` is a cross-layer data contract and can be produced by future generators, tests, plugins, or refactors. An unsafe filename such as `../outside.txt` would write outside the selected output directory or repository public root.
- Concrete fix:
  ```python
  def resolve_fix_target(base_dir: Path, file_name: str) -> Path:
      relative = Path(file_name)
      if relative.is_absolute() or ".." in relative.parts:
          raise ValueError(f"Unsafe fix file path: {file_name}")
      target = (base_dir / relative).resolve()
      target.relative_to(base_dir.resolve())
      return target
  ```
  The repository integrator now skips unsafe fix items, and the CLI apply path aborts before writing when a generated filename is unsafe.
- How I found this:
  - I moved from network-facing modules to local file mutation modules and read `schema_injector.py`, `site_integrator.py`, `fix_cmd.py`, and `apply_cmd.py`.
  - `schema_injector.py` already validates local HTML paths, but `site_integrator.py` and `fix_cmd.py` joined generated filenames directly into filesystem paths.
  - I traced `FixItem.file_name` definitions in `core/fixer.py`; the current built-in names are safe, which lowered the exploitability, but the write boundary still lacked a defensive check.
  - I confirmed the fix with tests that pass a crafted `FixItem(file_name="../outside.txt")` through both `apply_fix_plan_to_repo()` and `geo fix --apply`; neither path creates the outside file.

### AUD-008: Browser Collection Tracker URL Can Target Private/Internal Hosts

- Severity: Medium
- Confidence: High
- File path and lines: `src/geo_optimizer/core/collection/adapters/brightdata_browser.py:30-42`, `src/geo_optimizer/core/collection/adapters/brightdata_browser.py:77-83`, `src/geo_optimizer/core/collection/adapters/brightdata_browser.py:112-118`
- What the problem is:
  - `BrightDataBrowserAdapter` accepts `tracker_base_url` from `--tracker-url` or `GEO_AEO_TRACKER_URL` and posted to `{tracker_base_url}/api/scrape` directly.
  - The intended target is a local `geo-aeo-tracker` instance, but a supplied URL such as `http://169.254.169.254/latest` would make GEOSITION send a server-side request to a metadata/private target.
- Concrete fix:
  ```python
  def _validate_tracker_url(base_url: str) -> None:
      parsed = urlparse(base_url)
      if parsed.scheme not in {"http", "https"} or not parsed.hostname:
          raise ValueError("Tracker URL must be an http(s) URL")
      if parsed.hostname.lower() in {"localhost", "127.0.0.1", "::1"}:
          return
      ok, reason = validate_public_url(f"{base_url.rstrip('/')}/api/scrape")
      if not ok:
          raise ValueError(f"Unsafe tracker URL: {reason}")
  ```
  Both `collect()` and `collect_with_raw()` call the validator before making the POST.
- How I found this:
  - After finishing file-write boundaries, I read the collection provider adapters because they handle external API traffic and secrets.
  - Perplexity and Gemini post to fixed vendor endpoints, but the Bright Data browser lane builds the request URL from user/config input.
  - I traced the CLI options in `collect_cmd.py` and confirmed `--tracker-url` flows into `BrightDataBrowserAdapter(tracker_base_url=...)`.
  - I added tests proving a metadata IP tracker URL is rejected before `requests.post()` is called, while `http://127.0.0.1:3000` remains allowed for the intended local tracker workflow.

### AUD-009: S3 Artifact Keys Do Not Sanitize Tenant and Filename Segments

- Severity: Low
- Confidence: High
- File path and lines: `src/geo_optimizer/storage/paths.py:64-82`
- What the problem is:
  - `s3_object_key()` previously only lowercased/replaced spaces in `org_slug`, replaced slashes in `run_id`, and appended `filename` unchanged.
  - S3 does not have filesystem traversal, so this is not a local file escape. The risk is namespace integrity: slashes or `..` in tenant/category/filename inputs can create unexpected object prefixes outside the intended `orgs/{org}/{category}/{run}/{filename}` shape.
- Concrete fix:
  ```python
  def _safe_s3_segment(value: str, *, fallback: str) -> str:
      cleaned = _S3_SEGMENT_RE.sub("-", value.strip()).strip(".-_/")
      return cleaned[:120] or fallback
  ```
  `s3_object_key()` now sanitizes org, category, run, and filename as individual key segments and uses `Path(filename).name` for the final object name.
- How I found this:
  - While reviewing `storage/artifacts.py`, I followed `save_raw_collection()` into `storage/paths.py` to inspect S3 key construction.
  - The local artifact path had just been hardened, so I checked whether the production S3 path had an equivalent namespace boundary.
  - The helper returned a string key and never touched the local filesystem, which ruled out path traversal severity, but unsanitized prefixes still matter for tenant/object organization.
  - I added a test for `org_slug="../Acme/Team"`, `category="../raw"`, `run_id="../run/one"`, and `filename="../secret.json"` to confirm the key is normalized to `orgs/acme-team/raw/run-one/secret.json`.
