"""GEOSITION Platform API and HTML routes (/platform, /api/v1)."""

from __future__ import annotations

import json
from html import escape
from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse, Response
from pydantic import BaseModel, Field

from geo_optimizer.saas.domain_verify import dns_verify_hostname, https_verify_url
from geo_optimizer.saas.service import PlatformService

router = APIRouter(tags=["platform"])
_TEMPLATES = Path(__file__).parent / "templates" / "platform"
_PLATFORM_ASSETS = _TEMPLATES / "assets"
_service: PlatformService | None = None


def _get_service() -> PlatformService:
    global _service
    if _service is None:
        _service = PlatformService()
    return _service

# Larger body limit for answers upload (parent app middleware allows 4KB globally)
_PLATFORM_MAX_BODY = 2 * 1024 * 1024


class RegisterBody(BaseModel):
    email: str
    password: str = Field(min_length=8)
    org_name: str = ""


class LoginBody(BaseModel):
    email: str
    password: str


class DomainBody(BaseModel):
    domain: str


class VerifyBody(BaseModel):
    method: str = "dns"


class CompetitorBody(BaseModel):
    domain: str


class PromptBody(BaseModel):
    query_text: str
    external_id: str = ""
    query_class: str = ""
    keyword_topic: str = ""


def _read_template(name: str) -> str:
    return (_TEMPLATES / name).read_text(encoding="utf-8")


def _nonce_attr(request: Request) -> str:
    """Build the `nonce="..."` attribute for inline <script> tags (CSP fix #75)."""
    nonce = getattr(request.state, "csp_nonce", "")
    return f' nonce="{nonce}"' if nonce else ""


def _render_template(request: Request, name: str) -> str:
    """Read a template and inject the CSP nonce into `__NONCE_ATTR__` placeholders."""
    return _read_template(name).replace("__NONCE_ATTR__", _nonce_attr(request))


def _html(value: object) -> str:
    """Escape user-controlled values before injecting them into server templates."""
    return escape(str(value), quote=True)


def _domain_list_item(domain) -> str:
    """Render a dashboard domain row with verification instructions when pending."""
    domain_name = _html(domain.domain)
    status = _html(domain.status)
    if domain.status == "verified":
        return f'<li class="domain-row"><strong>{domain_name}</strong> · verified</li>'

    dns_host = _html(dns_verify_hostname(domain.domain))
    verify_value = _html(f"geo-verify={domain.verify_token}")
    https_url = _html(https_verify_url(domain.domain))
    domain_id = int(domain.domain_id)
    return (
        f'<li class="domain-row domain-row-pending"><strong>{domain_name}</strong> · {status}'
        '<div class="domain-verify-inline">'
        f'<div><span>DNS TXT</span><code>{dns_host}</code><em>=</em><code>{verify_value}</code></div>'
        f'<div><span>HTTPS file</span><code>{https_url}</code><em>containing</em><code>{verify_value}</code></div>'
        '<div class="verify-actions">'
        f'<button data-domain-id="{domain_id}" data-method="dns" class="verify-btn" type="button">Check DNS</button>'
        f'<button data-domain-id="{domain_id}" data-method="https" class="verify-btn" type="button">Check HTTPS file</button>'
        "</div></div></li>"
    )


def _run_list_item(run) -> str:
    """Render a concise platform run row for the dashboard."""
    score = "--" if run.score is None else f"{run.score}/100"
    detail = run.result_summary or run.error or run.status
    return (
        '<li class="platform-run-row">'
        f'<span><strong>{_html(run.kind.title())}</strong> · {_html(run.domain)}</span>'
        f'<span class="run-status run-status-{_html(run.status)}">{_html(run.status)}</span>'
        f'<span>{_html(score)}</span>'
        f'<small>{_html(detail)}</small>'
        "</li>"
    )


@router.get("/platform/assets/site.css")
async def platform_site_css() -> Response:
    """Shared stylesheet for platform marketing and auth pages."""
    css = (_TEMPLATES / "site.css").read_text(encoding="utf-8")
    return Response(content=css, media_type="text/css")


@router.get("/platform/assets/cobe.esm.js")
async def platform_cobe_js() -> Response:
    """Self-hosted COBE globe renderer for the platform landing page."""
    path = _PLATFORM_ASSETS / "cobe.esm.js"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Not found")
    return Response(content=path.read_text(encoding="utf-8"), media_type="text/javascript")


@router.get("/platform/assets/hero-bg.png")
async def platform_hero_bg() -> Response:
    """Hero background stipple mountain art."""
    path = _PLATFORM_ASSETS / "hero-bg.png"
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Not found")
    return Response(content=path.read_bytes(), media_type="image/png")


_ASSET_MEDIA_TYPES = {
    ".ico": "image/x-icon",
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".svg": "image/svg+xml",
}


@router.get("/platform/assets/{asset_name:path}")
async def platform_asset(asset_name: str) -> Response:
    """Static images and other platform marketing assets."""
    suffix = Path(asset_name).suffix.lower()
    if suffix not in _ASSET_MEDIA_TYPES:
        raise HTTPException(status_code=404, detail="Not found")
    path = (_PLATFORM_ASSETS / asset_name).resolve()
    try:
        path.relative_to(_PLATFORM_ASSETS.resolve())
    except ValueError as exc:
        raise HTTPException(status_code=404, detail="Not found") from exc
    if not path.is_file():
        raise HTTPException(status_code=404, detail="Not found")
    return Response(content=path.read_bytes(), media_type=_ASSET_MEDIA_TYPES[suffix])


def _session_token(request: Request) -> str | None:
    auth = request.headers.get("Authorization", "")
    if auth.startswith("Bearer "):
        return auth[7:].strip()
    return request.cookies.get("geo_session")


def require_token(request: Request) -> str:
    token = _session_token(request)
    if not token:
        raise HTTPException(status_code=401, detail="Not authenticated")
    try:
        _get_service().require_session(token)
    except PermissionError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc
    return token


# ─── HTML pages ───────────────────────────────────────────────────────────────


@router.get("/platform", response_class=HTMLResponse)
async def platform_home(request: Request):
    """Platform marketing landing; signed-in users go to dashboard."""
    token = _session_token(request)
    if token:
        try:
            _get_service().require_session(token)
            return RedirectResponse("/platform/dashboard", status_code=302)
        except PermissionError:
            pass
    return HTMLResponse(_render_template(request, "landing.html"))


@router.get("/platform/register", response_class=HTMLResponse)
async def platform_register_page(request: Request):
    return HTMLResponse(_render_template(request, "register.html"))


@router.get("/platform/login", response_class=HTMLResponse)
async def platform_login_page(request: Request):
    return HTMLResponse(_render_template(request, "login.html"))


@router.get("/platform/dashboard", response_class=HTMLResponse)
async def platform_dashboard_page(request: Request):
    token = _session_token(request)
    if not token:
        return RedirectResponse("/platform/login", status_code=302)
    try:
        dash = _get_service().dashboard(token)
    except PermissionError:
        return RedirectResponse("/platform/login", status_code=302)
    html = _render_template(request, "dashboard.html")
    html = html.replace("{{ORG_NAME}}", _html(dash.organization.name))
    html = html.replace("{{EMAIL}}", _html(dash.user.email))
    html = html.replace("{{EMAIL_DOMAIN}}", _html(dash.organization.email_domain))
    domains_html = ""
    for domain in dash.domains:
        domains_html += _domain_list_item(domain)
    if not domains_html:
        domains_html = "<li>No website added yet.</li>"
    html = html.replace("{{DOMAINS}}", domains_html)
    benchmarks_html = ""
    for run in dash.recent_benchmarks:
        benchmarks_html += (
            f"<li>#{run.benchmark_run_id} {_html(run.domain)} · "
            f"{run.benchmark_score}/100 ({_html(run.band)})</li>"
        )
    if not benchmarks_html:
        benchmarks_html = "<li>No benchmark runs yet.</li>"
    html = html.replace("{{BENCHMARKS}}", benchmarks_html)
    runs_html = ""
    for run in dash.recent_runs:
        runs_html += _run_list_item(run)
    if not runs_html:
        runs_html = "<li>No platform runs yet.</li>"
    html = html.replace("{{RUNS}}", runs_html)
    return HTMLResponse(html)


# ─── JSON API ─────────────────────────────────────────────────────────────────


@router.post("/api/v1/auth/register")
async def api_register(body: RegisterBody):
    try:
        return _get_service().register(email=body.email, password=body.password, org_name=body.org_name)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/api/v1/auth/login")
async def api_login(body: LoginBody):
    try:
        return _get_service().login(email=body.email, password=body.password)
    except ValueError as exc:
        raise HTTPException(status_code=401, detail=str(exc)) from exc


@router.post("/api/v1/auth/logout")
async def api_logout(token: str = Depends(require_token)):
    _get_service().logout(token)
    return {"ok": True}


@router.get("/api/v1/me")
async def api_me(token: str = Depends(require_token)):
    dash = _get_service().dashboard(token)
    return {
        "user": {
            "email": dash.user.email,
            "email_domain": dash.user.email_domain,
        },
        "organization": {
            "name": dash.organization.name,
            "email_domain": dash.organization.email_domain,
            "slug": dash.organization.slug,
        },
        "primary_verified_domain": dash.primary_verified_domain,
    }


@router.get("/api/v1/dashboard")
async def api_dashboard(token: str = Depends(require_token)):
    dash = _get_service().dashboard(token)
    from dataclasses import asdict

    return {
        "organization": asdict(dash.organization),
        "user": asdict(dash.user),
        "domains": [asdict(d) for d in dash.domains],
        "primary_verified_domain": dash.primary_verified_domain,
        "competitors": [asdict(c) for c in dash.competitors],
        "prompts": [asdict(p) for p in dash.prompts],
        "recent_benchmarks": [asdict(b) for b in dash.recent_benchmarks],
        "recent_runs": [asdict(r) for r in dash.recent_runs],
    }


@router.get("/api/v1/runs")
async def api_platform_runs(kind: str = "", token: str = Depends(require_token)):
    return _get_service().list_runs(token, kind=kind.strip().lower())


@router.post("/api/v1/domains")
async def api_add_domain(body: DomainBody, token: str = Depends(require_token)):
    try:
        return _get_service().add_website_domain(token, body.domain)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/api/v1/domains/{domain_id}/verify")
async def api_verify_domain(domain_id: int, body: VerifyBody, token: str = Depends(require_token)):
    try:
        return _get_service().check_domain_verification(token, domain_id, method=body.method)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/api/v1/competitors")
async def api_add_competitor(body: CompetitorBody, token: str = Depends(require_token)):
    return _get_service().add_competitor(token, body.domain)


@router.post("/api/v1/prompts")
async def api_add_prompt(body: PromptBody, token: str = Depends(require_token)):
    return _get_service().add_prompt(
        token,
        query_text=body.query_text,
        external_id=body.external_id,
        query_class=body.query_class,
        keyword_topic=body.keyword_topic,
    )


@router.post("/api/v1/audit")
async def api_audit(body: DomainBody, token: str = Depends(require_token)):
    try:
        return _get_service().run_site_audit(token, body.domain)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.get("/api/v1/visibility/summary")
async def api_visibility_summary(domain: str = "", token: str = Depends(require_token)):
    try:
        return _get_service().citation_share_summary(token, domain=domain)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.post("/api/v1/benchmark/run")
async def api_benchmark_run(request: Request, token: str = Depends(require_token)):
    """Run benchmark; body may be large (answers JSON)."""
    raw = await request.body()
    if len(raw) > _PLATFORM_MAX_BODY:
        raise HTTPException(status_code=413, detail="Payload too large")
    try:
        payload = json.loads(raw.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise HTTPException(status_code=400, detail="Invalid JSON body") from exc

    domain = str(payload.get("domain", "")).strip()
    answers = payload.get("answers", payload)
    if not domain:
        raise HTTPException(status_code=400, detail="domain is required")
    try:
        return _get_service().run_benchmark(token, domain=domain, answers_payload=answers)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
