# Defensive Security and Quality Audit

## Scan Log / Coverage Checklist

Status values: `pending`, `in progress`, `done`, `skipped`.

### Project Understanding

- Project root: `/Users/cno/GEOoptimization`
- Primary project: Python 3.9+ package `geosition` / `geo_optimizer`
- Main frameworks/tools: Click CLI, FastAPI web app, MCP server, SQLite storage, optional Supabase/S3 integrations, pytest, Ruff, setuptools
- Secondary app: `apps/ai-scraper-api`, a FastAPI service using Pydantic settings, httpx, and aiosqlite
- Node tooling: TypeScript SEO artifact verifier via `scripts/verify-seo-artifacts.ts`; package tooling in `package.json`
- Entrypoints:
  - CLI: `geo_optimizer.cli.main:cli`, `geo_optimizer.cli.geosition_cmd:geosition`
  - Web: `geo_optimizer.web.app:app`, `geo_optimizer.web.cli:main`
  - MCP: `geo_optimizer.mcp.server:main`
  - Serverless shim: `api/index.py`
  - AI scraper API: `apps/ai-scraper-api/src/main.py`
- Main untrusted input surfaces:
  - CLI URL/path/options passed to audit/fix/schema/benchmark/collection commands
  - FastAPI query/form/JSON parameters in `src/geo_optimizer/web/*` and `apps/ai-scraper-api/src/*`
  - MCP tool arguments
  - HTTP fetching utilities and async adapters
  - YAML skill catalog loading and validation
  - SQLite/Supabase storage calls that derive filters from user/workspace/domain data
  - Template-rendered web output and static/docs rendering

### Exclusions

- `node_modules/`: vendored Node dependencies.
- `apps/ai-scraper-api/.venv/`: vendored Python virtualenv dependencies.
- `apps/geo-aeo-tracker/`: separate Next.js submodule/dependency tree; not part of the primary Python package audit in this pass.
- `build/`, `dist/`, `*.egg-info/`, `__pycache__/`, `*.pyc`: generated build/cache artifacts.
- `data/`, `runs/`, `tmp/`, `out/`, coverage outputs: runtime/generated audit artifacts.
- Binary images/fonts and compiled translation `.mo` files: non-source assets.

### In-Scope Inventory

Total in-scope source/config/template/test files: 291.

| Status | Files | Area |
| --- | ---: | --- |
| done | 1 | `api/` |
| done | 11 | `apps/ai-scraper-api/` |
| pending | 2 | `scripts/` |
| in progress | 37 | `src/geo_optimizer/cli/` |
| in progress | 103 | `src/geo_optimizer/core/` |
| pending | 1 | `src/geo_optimizer/i18n/` |
| done | 2 | `src/geo_optimizer/mcp/` |
| pending | 14 | `src/geo_optimizer/models/` |
| pending | 1 | `src/geo_optimizer/root package files` |
| done | 7 | `src/geo_optimizer/saas/` |
| pending | 12 | `src/geo_optimizer/skills/` |
| done | 4 | `src/geo_optimizer/storage/` |
| done | 7 | `src/geo_optimizer/utils/` |
| in progress | 17 | `src/geo_optimizer/web/` |
| pending | 1 | `supabase/` |
| pending | 71 | `tests/` |

### Audit Order

1. Highest-risk request/auth/input/data boundaries: `utils`, `web`, `saas`, `storage`, `mcp`, `apps/ai-scraper-api`, `api`.
2. Core network/LLM/file/database logic: `core/collection`, `core/benchmark`, `core/audit*`, fixer/schema/history/log modules.
3. CLI presentation and file-writing commands.
4. Models/config/skills/scripts/templates/migrations.
5. Tests, to confirm intended behavior and identify missing regression coverage.

## Findings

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
