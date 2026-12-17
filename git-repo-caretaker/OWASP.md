# OWASP Top 10 (2021) Compliance Checklist

Git-Repo-Caretaker is a **read-mostly** GitHub automation service (FastAPI + APScheduler).
It receives webhooks, calls GitHub REST and OpenRouter LLM APIs, and stores only
a small SQLite DB for idempotency. No user PII, payments, or file uploads.

| ID | Category | Status | Evidence / Mitigation |
|----|----------|--------|-----------------------|
| **A01** | Broken Access Control | ✅ | Admin-gated endpoints (`/run/*`, `/chat`, `/run/scan`) require `X-Caretaker-Token` header matching `ADMIN_TOKEN`. Fail-closed (503) when unset. Webhook HMAC verified fail-closed. |
| **A02** | Cryptographic Failures | ✅ | TLS enforced by platform (Fly.io / Railway / Cloudflare). No custom crypto. HMAC uses `hmac.compare_digest` (constant-time). Secrets never logged (ready endpoint redacts). |
| **A03** | Injection | ✅ | No SQL (sqlite-utils parameterised). No shell commands (`subprocess` never used). LLM prompts are template strings, never user-controlled code. GitHub API params passed via `requests` params/json. |
| **A04** | Insecure Design | ✅ | **Security-by-default**: rate limiting (sliding window), request-size cap (413), secure headers on every response, fail-closed auth/webhook. No "debug" endpoints in prod. Threat model documented in `SECURITY.md`. |
| **A05** | Security Misconfiguration | ✅ | Non-root container user (`UID 1000`). `.dockerignore` excludes `.env`, `.git`, venv. Multi-stage build pins base digest. Health/ready endpoints leak no secrets. Dependabot + `pip-audit` in CI. |
| **A06** | Vulnerable/Outdated Components | ✅ | `requirements.txt` pinned; `pip-audit` runs in CI; Dependabot weekly; `trivy fs` scans image in CI. Free-tier models only (`:free` suffix) — no paid model surprise. |
| **A07** | Identification & Authentication Failures | ✅ | GitHub webhook HMAC-SHA256 verification. Admin endpoints: bearer-token gate (`X-Caretaker-Token`). No session cookies, no passwords stored. |
| **A08** | Software & Data Integrity Failures | ✅ | GitHub webhook signature guarantees payload integrity. CI builds from locked `requirements.txt`. Container image built from `Dockerfile` (reproducible). Supply-chain: `pip-audit`, `trivy`, signed commits recommended. |
| **A09** | Security Logging & Monitoring Failures | ✅ | Structured JSON logs (loguru) with `X-Request-ID` correlation. Every request/response logged at DEBUG. `/ready` exposes config presence (not values). Webhook verify logs acceptance/rejection. |
| **A10** | Server-Side Request Forgery (SSRF) | ✅ | Outbound calls only to allow-listed hosts: `api.github.com`, `openrouter.ai`. No user-supplied URLs ever fetched. Timeout (30 s) on every request. |

## Additional hardening present

- **Content-Security-Policy**: `default-src 'none'` (API-only service).
- **Permissions-Policy**: sensors/payments disabled.
- **HSTS**: `max-age=31536000; includeSubDomains`.
- **Rate limit**: per-client (X-Forwarded-For) sliding window, `429 + Retry-After`.
- **Body size cap**: `MAX_BODY_BYTES` (default 1 MB) → `413` before body read.
- **Fail-closed defaults**: webhook secret, admin token required unless explicit dev opt-in.
- **Secrets hygiene**: `.env.example` with placeholders; `.gitignore` blocks `.env`; `gitleaks` in pre-commit.

## Not applicable / out of scope

- No user registration, password reset, MFA (service-to-service only).
- No file upload, avatar, rich text → XSS surface near-zero.
- No third-party OAuth (GitHub PAT + OpenRouter key are the only secrets).
- No payments, so PCI DSS not relevant.

---

**Verification**: run the BDD feature suite (`behave tests/bdd/features`) — it exercises every row above as executable specifications.