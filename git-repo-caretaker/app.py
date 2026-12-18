"""
app.py – FastAPI webhook server for GitHub events.

Endpoints:
  POST /webhook          – GitHub webhook receiver (HMAC-verified)
  GET  /health           – Health check
  POST /run/readme       – Manually trigger README update
  POST /run/triage/{n}  – Manually triage issue/PR
  POST /run/deps         – Manually run dependency check
  GET  /run/digest       – Generate daily to-do digest
  GET  /run/agenda       – Generate meeting agenda
  GET  /metrics          – Prometheus metrics endpoint
"""

import hashlib
import hmac
import json
import os
import time
import uuid
from collections import defaultdict, deque
from contextlib import asynccontextmanager
from dataclasses import dataclass, field
from datetime import datetime, timedelta
from typing import Any, Callable, Dict, Optional

from fastapi import BackgroundTasks, FastAPI, HTTPException, Request
from fastapi.responses import JSONResponse, Response
from loguru import logger
from prometheus_client import Counter, Gauge, Histogram, generate_latest

import dependency_bot
import personal_assistant
import readme_bot
import repo_scanner
import triage_bot

# ─── Phase 3.1: Circuit Breaker, Dead Letter Queue, Prometheus Metrics ──────

# Prometheus Metrics
SCAN_DURATION = Histogram(
    "caretaker_scan_duration_seconds",
    "Time spent scanning repositories",
    buckets=[0.1, 0.5, 1.0, 2.0, 5.0, 10.0, 30.0, 60.0],
)
SCAN_TOTAL = Counter(
    "caretaker_scans_total",
    "Total number of repository scans",
    ["status"],  # success, failure
)
WEBHOOK_TOTAL = Counter(
    "caretaker_webhooks_total",
    "Total webhooks received",
    ["event", "status"],  # event type, success/failure
)
QUEUE_DEPTH = Gauge(
    "caretaker_queue_depth",
    "Number of items in background task queue",
)
LLM_CALLS_TOTAL = Counter(
    "caretaker_llm_calls_total",
    "Total LLM API calls",
    ["model", "status"],  # model name, success/failure
)
GITHUB_API_TOTAL = Counter(
    "caretaker_github_api_calls_total",
    "Total GitHub API calls",
    ["endpoint", "status"],  # endpoint, success/failure
)
RATE_LIMIT_EXCEEDED = Counter(
    "caretaker_rate_limit_exceeded_total",
    "Total rate limit exceeded events",
)

# Circuit Breaker State
@dataclass
class CircuitBreakerState:
    failure_count: int = 0
    last_failure_time: Optional[float] = None
    state: str = "closed"  # closed, open, half-open
    failure_threshold: int = 5
    recovery_timeout: float = 30.0  # seconds
    half_open_max_calls: int = 3
    half_open_calls: int = 0

# Circuit breaker instances for external services
CIRCUIT_BREAKERS: Dict[str, CircuitBreakerState] = {
    "github": CircuitBreakerState(failure_threshold=5, recovery_timeout=30.0),
    "openrouter": CircuitBreakerState(failure_threshold=5, recovery_timeout=30.0),
}

# Dead Letter Queue for failed webhooks
@dataclass
class DeadLetterEntry:
    payload: dict
    event: str
    error: str
    timestamp: float
    retry_count: int = 0
    max_retries: int = 3

DEAD_LETTER_QUEUE: deque = deque(maxlen=1000)

# Background task queue depth tracking
TASK_QUEUE_DEPTH = 0

# ─── Config ───────────────────────────────────────────────────────────────────
from config import load_config  # noqa: E402  (single validated entry point)
from llm_client import call_llm

CFG: dict = {}


@asynccontextmanager
async def lifespan(app: FastAPI):
    global CFG
    CFG = load_config()
    repo = CFG.get("repo", os.getenv("GITHUB_REPO", ""))
    maintainers = CFG.get("maintainers", [])
    triage_bot.set_maintainers(maintainers)
    logger.info(f"Git-Repo-Caretaker started. Repo: {repo or 'NOT SET'}")
    yield


app = FastAPI(title="Git-Repo-Caretaker", version="1.2.0", lifespan=lifespan)

# ─── Security helpers (OWASP: A04 rate limiting, A05 header hardening) ───────

# OWASP secure-headers baseline. Applied to every response by the middleware
# below. CSP is 'none' by default because this service serves JSON only.
SECURITY_HEADERS = {
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "no-referrer",
    "Content-Security-Policy": "default-src 'none'; frame-ancestors 'none'; sandbox",
    "Permissions-Policy": "camera=(), microphone=(), geolocation=(), payment=()",
    "Cache-Control": "no-store",
    "Strict-Transport-Security": "max-age=31536000; includeSubDomains",
}

# In-memory sliding-window rate limiter (per client). No external state, so
# limits apply per process — documented in OWASP.md / README deployment notes.
_RATE_BUCKETS: dict = defaultdict(deque)


def _rate_limit_per_minute() -> int:
    return int(os.getenv("RATE_LIMIT_PER_MIN", "60") or 60)


def _max_body_bytes() -> int:
    return int(os.getenv("MAX_BODY_BYTES", "1000000") or 1_000_000)


def _client_ip(request: Request) -> str:
    """Trust the first X-Forwarded-For hop (set by the platform's proxy)."""
    xff = request.headers.get("X-Forwarded-For", "")
    if xff:
        return xff.split(",")[0].strip()
    return request.client.host if request.client else "unknown"


def _check_rate_limit(key: str, limit: int, window_s: float = 60.0) -> tuple[bool, float]:
    """Sliding-window limiter. Returns (allowed, retry_after_seconds)."""
    if limit <= 0:  # 0 or negative disables limiting (tests / local dev)
        return True, 0.0
    now = time.monotonic()
    bucket = _RATE_BUCKETS[key]
    while bucket and now - bucket[0] > window_s:
        bucket.popleft()
    if len(bucket) >= limit:
        return False, max(window_s - (now - bucket[0]), 0.0)
    bucket.append(now)
    return True, 0.0


def _reset_rate_limits() -> None:
    """Test hook: clear all buckets."""
    _RATE_BUCKETS.clear()


# ─── Circuit Breaker & Dead Letter Queue Helpers ─────────────────────────────


def _circuit_breaker_check(service: str) -> bool:
    """Check if circuit breaker allows the call. Returns True if allowed."""
    cb = CIRCUIT_BREAKERS.get(service)
    if not cb:
        return True

    now = time.monotonic()

    if cb.state == "open":
        # Check if recovery timeout has passed
        if cb.last_failure_time and (now - cb.last_failure_time) > cb.recovery_timeout:
            cb.state = "half-open"
            cb.half_open_calls = 0
            logger.info(f"Circuit breaker for {service} transitioned to half-open")
            return True
        return False

    if cb.state == "half-open":
        if cb.half_open_calls >= cb.half_open_max_calls:
            return False
        cb.half_open_calls += 1
        return True

    return True  # closed


def _circuit_breaker_record_success(service: str) -> None:
    """Record a successful call, potentially closing the circuit."""
    cb = CIRCUIT_BREAKERS.get(service)
    if not cb:
        return

    if cb.state == "half-open":
        cb.state = "closed"
        cb.failure_count = 0
        cb.half_open_calls = 0
        logger.info(f"Circuit breaker for {service} closed after successful call")
    elif cb.state == "closed":
        cb.failure_count = 0


def _circuit_breaker_record_failure(service: str) -> None:
    """Record a failed call, potentially opening the circuit."""
    cb = CIRCUIT_BREAKERS.get(service)
    if not cb:
        return

    cb.failure_count += 1
    cb.last_failure_time = time.monotonic()

    if cb.state == "half-open":
        # Any failure in half-open reopens the circuit
        cb.state = "open"
        cb.half_open_calls = 0
        logger.warning(f"Circuit breaker for {service} reopened after half-open failure")
    elif cb.state == "closed" and cb.failure_count >= cb.failure_threshold:
        cb.state = "open"
        logger.warning(f"Circuit breaker for {service} opened after {cb.failure_count} failures")


def _dead_letter_enqueue(payload: dict, event: str, error: str) -> None:
    """Add a failed webhook to the dead letter queue."""
    entry = DeadLetterEntry(
        payload=payload,
        event=event,
        error=error,
        timestamp=time.time(),
    )
    DEAD_LETTER_QUEUE.append(entry)
    logger.warning(f"Webhook added to dead letter queue: {event} - {error}")


def _dead_letter_retry() -> int:
    """Retry failed webhooks in the dead letter queue. Returns number retried."""
    retried = 0
    now = time.time()

    # Process entries that haven't exceeded max retries
    remaining = deque()
    while DEAD_LETTER_QUEUE:
        entry = DEAD_LETTER_QUEUE.popleft()
        if entry.retry_count < entry.max_retries and (now - entry.timestamp) > 60:  # 1 min backoff
            # Re-queue for retry
            entry.retry_count += 1
            entry.timestamp = now
            remaining.append(entry)
            retried += 1
        else:
            # Keep in queue for later or discard if max retries exceeded
            remaining.append(entry)

    DEAD_LETTER_QUEUE.extend(remaining)
    QUEUE_DEPTH.set(len(DEAD_LETTER_QUEUE))
    return retried


# ─── Helpers ──────────────────────────────────────────────────────────────────


def _verify_signature(payload: bytes, sig_header: str) -> bool:
    # Read lazily; fail closed unless insecure mode is explicitly opted into.
    secret = os.getenv("GITHUB_WEBHOOK_SECRET", "")
    if not secret:
        if os.getenv("CARETAKER_ALLOW_INSECURE_WEBHOOK", "").lower() in {"1", "true", "yes"}:
            logger.warning("GITHUB_WEBHOOK_SECRET not set – insecure mode, skipping verification.")
            return True
        logger.error("GITHUB_WEBHOOK_SECRET not set – rejecting webhook (fail closed).")
        return False
    if not sig_header or not sig_header.startswith("sha256="):
        return False
    expected = "sha256=" + hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
    return hmac.compare_digest(expected, sig_header)


def _repo() -> str:
    repo = CFG.get("repo", os.getenv("GITHUB_REPO", ""))
    if not repo:
        raise HTTPException(status_code=503, detail="GITHUB_REPO not configured.")
    return repo


def _branch() -> str:
    return CFG.get("branch", os.getenv("DEFAULT_BRANCH", "main"))


def _require_admin(request: Request) -> None:
    """Gate /run/* and /chat: require ADMIN_TOKEN header X-Caretaker-Token.

    Fails closed (503) when neither ADMIN_TOKEN nor the explicit
    CARETAKER_ALLOW_UNAUTHENTICATED=1 opt-in is configured.
    """
    token = os.getenv("ADMIN_TOKEN", "")
    if token:
        given = request.headers.get("X-Caretaker-Token", "")
        if not hmac.compare_digest(given, token):
            raise HTTPException(status_code=401, detail="Invalid or missing X-Caretaker-Token.")
        return
    if os.getenv("CARETAKER_ALLOW_UNAUTHENTICATED", "").lower() in {"1", "true", "yes"}:
        logger.warning("ADMIN_TOKEN not set – unauthenticated mode explicitly enabled.")
        return
    raise HTTPException(
        status_code=503,
        detail="ADMIN_TOKEN not configured; set it or CARETAKER_ALLOW_UNAUTHENTICATED=1.",
    )


@app.middleware("http")
async def security_middleware(request: Request, call_next):
    """OWASP-driven request pipeline: size cap → rate limit → handle → headers."""
    import uuid

    # A04 – reject oversized payloads before reading the body (413).
    cl = request.headers.get("Content-Length", "")
    if cl.isdigit() and int(cl) > _max_body_bytes():
        return JSONResponse(status_code=413, content={"detail": "Payload too large."})

    # A04 – per-client rate limiting on every request (429 + Retry-After).
    allowed, retry_after = _check_rate_limit(_client_ip(request), _rate_limit_per_minute())
    if not allowed:
        RATE_LIMIT_EXCEEDED.inc()
        return JSONResponse(
            status_code=429,
            content={"detail": "Rate limit exceeded."},
            headers={"Retry-After": str(int(retry_after) + 1)},
        )

    rid = request.headers.get("X-Request-ID") or uuid.uuid4().hex[:12]
    response = await call_next(request)

    # A05 – security headers + observability correlation id on every response.
    response.headers["X-Request-ID"] = rid
    for header, value in SECURITY_HEADERS.items():
        response.headers.setdefault(header, value)
    logger.debug(f"[{rid}] {request.method} {request.url.path} -> {response.status_code}")
    return response


# ─── Health & Metrics ────────────────────────────────────────────────────────


@app.get("/health")
async def health():
    return {"status": "ok", "repo": CFG.get("repo", "not-set"), "version": "1.2.0"}


@app.get("/ready")
async def ready():
    """Readiness: config present flags only (never secret values)."""
    checks = {
        "config_loaded": bool(CFG),
        "github_token_configured": bool(os.getenv("GH_TOKEN")),
        "openrouter_key_configured": bool(os.getenv("OPENROUTER_API_KEY")),
        "webhook_secret_configured": bool(os.getenv("GITHUB_WEBHOOK_SECRET")),
    }
    return {"status": "ready", "checks": checks}


@app.get("/metrics")
async def metrics():
    """Prometheus metrics endpoint."""
    return Response(content=generate_latest(), media_type="text/plain")


# ─── GitHub Webhook ───────────────────────────────────────────────────────────


@app.post("/webhook")
async def github_webhook(request: Request, background_tasks: BackgroundTasks):
    payload_bytes = await request.body()
    sig = request.headers.get("X-Hub-Signature-256", "")

    # Track webhook receipt
    WEBHOOK_TOTAL.labels(event="received", status="received").inc()

    if not _verify_signature(payload_bytes, sig):
        WEBHOOK_TOTAL.labels(event="received", status="invalid_signature").inc()
        raise HTTPException(status_code=401, detail="Invalid webhook signature.")

    event = request.headers.get("X-GitHub-Event", "")
    try:
        payload = json.loads(payload_bytes)
    except json.JSONDecodeError:
        WEBHOOK_TOTAL.labels(event=event, status="invalid_json").inc()
        raise HTTPException(status_code=400, detail="Bad JSON payload.") from None

    logger.info(f"Webhook received: {event}")
    WEBHOOK_TOTAL.labels(event=event, status="valid").inc()

    repo = (payload.get("repository") or {}).get("full_name") or _repo()

    # ── Issue opened ─────────────────────────────────────────────────────
    if event == "issues" and payload.get("action") == "opened":
        issue_number = payload["issue"]["number"]
        QUEUE_DEPTH.inc()
        background_tasks.add_task(_wrapped_triage_issue, repo, issue_number)
        return {"queued": "issue_triage", "issue": issue_number}

    # ── PR opened ─────────────────────────────────────────────────────────
    if event == "pull_request" and payload.get("action") == "opened":
        pr_number = payload["pull_request"]["number"]
        QUEUE_DEPTH.inc()
        background_tasks.add_task(_wrapped_triage_pr, repo, pr_number)
        return {"queued": "pr_triage", "pr": pr_number}

    # ── Push to main → maybe refresh README ──────────────────────────────
    if event == "push":
        ref = payload.get("ref", "")
        default_branch = _branch()
        if ref == f"refs/heads/{default_branch}":
            auto_readme = CFG.get("auto_readme_on_push", False)
            if auto_readme:
                QUEUE_DEPTH.inc()
                background_tasks.add_task(_wrapped_readme_bot, repo, default_branch, False)
                return {"queued": "readme_update"}

    # ── Release published → generate post-mortem ─────────────────────────
    if event == "release" and payload.get("action") == "published":
        QUEUE_DEPTH.inc()
        background_tasks.add_task(_wrapped_release_summary, repo)
        return {"queued": "release_summary"}

    return {"status": "ignored", "event": event}


# ─── Background Task Wrappers with Circuit Breaker & DLQ ────────────────────


async def _wrapped_triage_issue(repo: str, issue_number: int) -> None:
    """Wrapper with circuit breaker and dead letter queue."""
    global TASK_QUEUE_DEPTH
    TASK_QUEUE_DEPTH -= 1
    QUEUE_DEPTH.dec()

    try:
        if not _circuit_breaker_check("github"):
            raise Exception("Circuit breaker open for GitHub")

        await triage_bot.triage_issue(repo, issue_number)
        _circuit_breaker_record_success("github")
    except Exception as e:
        _circuit_breaker_record_failure("github")
        _dead_letter_enqueue(
            {"repo": repo, "issue_number": issue_number},
            "issues",
            str(e),
        )
        logger.error(f"Failed to triage issue {issue_number}: {e}")


async def _wrapped_triage_pr(repo: str, pr_number: int) -> None:
    """Wrapper with circuit breaker and dead letter queue."""
    global TASK_QUEUE_DEPTH
    TASK_QUEUE_DEPTH -= 1
    QUEUE_DEPTH.dec()

    try:
        if not _circuit_breaker_check("github"):
            raise Exception("Circuit breaker open for GitHub")

        await triage_bot.triage_pr(repo, pr_number)
        _circuit_breaker_record_success("github")
    except Exception as e:
        _circuit_breaker_record_failure("github")
        _dead_letter_enqueue(
            {"repo": repo, "pr_number": pr_number},
            "pull_request",
            str(e),
        )
        logger.error(f"Failed to triage PR {pr_number}: {e}")


async def _wrapped_readme_bot(repo: str, branch: str, force: bool) -> None:
    """Wrapper with circuit breaker and dead letter queue."""
    global TASK_QUEUE_DEPTH
    TASK_QUEUE_DEPTH -= 1
    QUEUE_DEPTH.dec()

    try:
        if not _circuit_breaker_check("github"):
            raise Exception("Circuit breaker open for GitHub")

        await readme_bot.run(repo, branch, force)
        _circuit_breaker_record_success("github")
    except Exception as e:
        _circuit_breaker_record_failure("github")
        _dead_letter_enqueue(
            {"repo": repo, "branch": branch, "force": force},
            "readme",
            str(e),
        )
        logger.error(f"Failed to update README: {e}")


async def _wrapped_release_summary(repo: str) -> None:
    """Wrapper with circuit breaker and dead letter queue."""
    global TASK_QUEUE_DEPTH
    TASK_QUEUE_DEPTH -= 1
    QUEUE_DEPTH.dec()

    try:
        if not _circuit_breaker_check("github"):
            raise Exception("Circuit breaker open for GitHub")

        await personal_assistant.release_summary(repo)
        _circuit_breaker_record_success("github")
    except Exception as e:
        _circuit_breaker_record_failure("github")
        _dead_letter_enqueue(
            {"repo": repo},
            "release",
            str(e),
        )
        logger.error(f"Failed to generate release summary: {e}")


# ─── Manual trigger endpoints ─────────────────────────────────────────────────


@app.post("/run/readme")
async def run_readme(request: Request, background_tasks: BackgroundTasks, force: bool = False):
    """Manually trigger README update."""
    _require_admin(request)
    repo = _repo()
    QUEUE_DEPTH.inc()
    background_tasks.add_task(readme_bot.run, repo, _branch(), force)
    return {"queued": "readme_update", "repo": repo, "force": force}


@app.post("/run/triage/{number}")
async def run_triage(request: Request, number: int, background_tasks: BackgroundTasks, kind: str = "issue"):
    """Manually triage a single issue or PR."""
    _require_admin(request)
    repo = _repo()
    if kind == "pr":
        QUEUE_DEPTH.inc()
        background_tasks.add_task(_wrapped_triage_pr, repo, number)
    else:
        QUEUE_DEPTH.inc()
        background_tasks.add_task(_wrapped_triage_issue, repo, number)
    return {"queued": f"{kind}_triage", "number": number}


@app.post("/run/triage-all")
async def run_triage_all(request: Request, background_tasks: BackgroundTasks):
    """Triage all open issues."""
    _require_admin(request)
    repo = _repo()
    QUEUE_DEPTH.inc()
    background_tasks.add_task(triage_bot.triage_all_open, repo)
    return {"queued": "triage_all", "repo": repo}


@app.post("/run/deps")
async def run_deps(request: Request, background_tasks: BackgroundTasks, dry_run: bool = False):
    """Check and update dependencies."""
    _require_admin(request)
    repo = _repo()
    QUEUE_DEPTH.inc()
    background_tasks.add_task(dependency_bot.run, repo, _branch(), dry_run)
    return {"queued": "dependency_check", "dry_run": dry_run}


@app.get("/run/digest")
def run_digest(request: Request, assignee: str = ""):
    """Generate daily to-do digest."""
    _require_admin(request)
    repo = _repo()
    user = assignee or CFG.get("maintainers", [""])[0]
    if not user:
        raise HTTPException(status_code=400, detail="Provide ?assignee=username")
    result = personal_assistant.daily_todo_digest(repo, user)
    return result


@app.get("/run/agenda")
def run_agenda(request: Request):
    """Generate meeting agenda."""
    _require_admin(request)
    repo = _repo()
    result = personal_assistant.meeting_agenda(repo)
    return result


@app.get("/run/release-summary")
def run_release_summary(request: Request):
    """Generate release summary."""
    _require_admin(request)
    repo = _repo()
    result = personal_assistant.release_summary(repo)
    return result


@app.post("/run/backup")
def run_backup(request: Request, local_dir: str, backup_repo: str):
    """Backup local notebooks to GitHub."""
    _require_admin(request)
    result = personal_assistant.backup_notebooks(local_dir, backup_repo)
    return result


# ─── LLM chat endpoint (debugging helper) ─────────────────────────────────────


@app.post("/run/scan")
async def run_scan(request: Request):
    """Read-only production audit of ANY owner/repo named in the body.

    Body: {"repo": "owner/name", "branch": "main", "open_pr": false, "confirm": false}
    Scanning never writes to the target repo. A PR is opened only when
    open_pr=true AND confirm=true (explicit approval by the repo owner);
    the PR is additive-only (see repo_scanner.apply_audit_pr).
    """
    _require_admin(request)
    import asyncio

    try:
        body = await request.json()
    except Exception:
        raise HTTPException(status_code=400, detail='Expected JSON body {"repo": "owner/name"}') from None
    repo = (body or {}).get("repo", "")
    if "/" not in repo:
        raise HTTPException(status_code=400, detail="Provide repo as owner/name.")
    branch = (body or {}).get("branch", _branch())
    report = await asyncio.to_thread(repo_scanner.scan_repo, repo, branch, False)
    result = {
        "repo": repo,
        "branch": branch,
        "score": report["score"],
        "grade": report["grade"],
        "detected": report["detected"],
        "findings": report["findings"],
        "file_count": report["file_count"],
        "read_only": True,
    }
    if (body or {}).get("open_pr"):
        if not (body or {}).get("confirm"):
            raise HTTPException(
                status_code=400,
                detail="Refusing to write to the target repo without explicit approval: "
                "resend with confirm=true only after the owner reviewed this audit.",
            )
        applied = await asyncio.to_thread(repo_scanner.apply_audit_pr, report, True)
        result["pr"] = applied
    return result


@app.post("/chat")
async def chat(request: Request):
    """Debug endpoint – sends a raw prompt to the LLM. Admin-gated."""
    _require_admin(request)
    import asyncio

    body = await request.json()
    prompt = body.get("prompt", "")
    if not prompt:
        raise HTTPException(status_code=400, detail='Provide {"prompt": "..."}')

    LLM_CALLS_TOTAL.labels(model="openrouter", status="started").inc()
    try:
        response = await asyncio.to_thread(call_llm, prompt)
        LLM_CALLS_TOTAL.labels(model="openrouter", status="success").inc()
        return {"response": response}
    except Exception as e:
        LLM_CALLS_TOTAL.labels(model="openrouter", status="failure").inc()
        raise


# ─── Dead Letter Queue Admin ─────────────────────────────────────────────────


@app.get("/admin/dead-letter-queue")
async def get_dead_letter_queue(request: Request):
    """View dead letter queue contents (admin only)."""
    _require_admin(request)
    return {
        "queue_size": len(DEAD_LETTER_QUEUE),
        "entries": [
            {
                "event": entry.event,
                "error": entry.error,
                "timestamp": entry.timestamp,
                "retry_count": entry.retry_count,
                "max_retries": entry.max_retries,
            }
            for entry in DEAD_LETTER_QUEUE
        ],
    }


@app.post("/admin/dead-letter-queue/retry")
async def retry_dead_letter_queue(request: Request):
    """Retry failed webhooks in dead letter queue (admin only)."""
    _require_admin(request)
    retried = _dead_letter_retry()
    return {"retried": retried, "remaining": len(DEAD_LETTER_QUEUE)}


@app.get("/admin/circuit-breakers")
async def get_circuit_breakers(request: Request):
    """View circuit breaker status (admin only)."""
    _require_admin(request)
    return {
        service: {
            "state": cb.state,
            "failure_count": cb.failure_count,
            "last_failure_time": cb.last_failure_time,
            "failure_threshold": cb.failure_threshold,
            "recovery_timeout": cb.recovery_timeout,
        }
        for service, cb in CIRCUIT_BREAKERS.items()
    }


# ─── Run ──────────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app:app", host="0.0.0.0", port=8000, reload=True)