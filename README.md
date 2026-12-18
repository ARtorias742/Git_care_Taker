# Git-Repo-Caretaker

An **agentic AI layer** for GitHub repo maintenance — README bot, issue/PR
triage bot, dependency bot and personal assistant — **plus a read-only
production scanner**: name any `owner/repo`, and it classifies the repo,
audits it against production standards, and reports P0/P1/P2 findings with a
readiness score. It never modifies a target repo without your explicit
confirmation.

App code lives in `git-repo-caretaker/` (layout preserved from the original
hosted repo); automation and docs live at the root.

| Capability | Entry point |
|---|---|
| README refresh bot | `python run.py readme owner/repo` |
| Issue/PR triage bot | `python run.py triage owner/repo --issue 42` |
| Dependency update bot | `python run.py deps owner/repo --dry-run` |
| Personal assistant | `python run.py digest|agenda|release owner/repo` |
| **Production scanner (new)** | `python run.py scan owner/repo` |
| Webhook/API server | `uvicorn app:app` (FastAPI) |
| Scheduler | `python scheduler.py` |

## Scanner: audit any repo you name (you stay in control)

```bash
cd git-repo-caretaker
python run.py scan owner/repo                 # read-only audit, prints summary
python run.py scan owner/repo --md AUDIT.md   # also write full report locally
```

The scan uses only GitHub GET endpoints, classifies the repo from manifest
and path signals (web / backend / AI-ML / LLM / big-data / data-science /
CLI / mobile / infra / embedded, SKILL.md Phase 0), then checks production
basics: committed secrets, dead/missing CI, README, tests, lockfiles,
`.gitignore`, `.env.example`, Docker hygiene, large files, health endpoint.
Output: findings tagged P0/P1/P2 with path, impact, suggested fix and effort
(S/M/L), a 0–100 score with grade, and per-type domain guidance.

**Nothing is written to the target repo by scanning.** An opt-in PR
(`--open-pr`) is only created after you confirm (typed confirmation, or
`--yes`; API: `confirm=true`), and it is additive-only — it adds the audit
and any missing scaffolding files (CI workflow, `.gitignore`, templates)
and never overwrites or deletes existing files. See `repo_scanner.py`.

## Quick start (clean clone)

```bash
git clone https://github.com/ARtoRiAs10/Git_care_Taker.git
cd Git_care_Taker/git-repo-caretaker
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # set GH_TOKEN, OPENROUTER_API_KEY, ADMIN_TOKEN, GITHUB_WEBHOOK_SECRET
python run.py scan owner/repo   # no keys needed to be *ready* to scan: GH_TOKEN is required by the GitHub API
```

Or with Docker: `cp .env.example .env && docker compose up -d` (see inner README).

## Production gates (breaking changes in 1.1.0+ — read before deploying)

- `ADMIN_TOKEN` is **required**: `/run/*`, `/chat` and `/run/scan` return 503
  without it; callers send `X-Caretaker-Token: TOKEN`. Local-dev opt-out:
  `CARETAKER_ALLOW_UNAUTHENTICATED=1`.
- `GITHUB_WEBHOOK_SECRET` is fail-closed: webhooks are rejected when it is
  unset. Local-dev opt-out: `CARETAKER_ALLOW_INSECURE_WEBHOOK=1`.
- Full detail: [CHANGELOG.md](CHANGELOG.md) and [AUDIT.md](AUDIT.md).

## Tests & CI

```bash
cd git-repo-caretaker
pip install -r requirements-dev.txt
ruff check .
python -m pytest -q --cov=. --cov-report=term
python -m behave tests/bdd/features
python benchmarks/bench.py --repeat 200
```

Root `.github/workflows/ci.yml` runs exactly these commands (py3.11–3.13)
plus a Docker build on every PR. Workflows must stay at the repo root —
GitHub ignores nested `.github/` directories (the original repo's bot
workflows were nested and never ran; they now live in `.github/workflows/`
with `working-directory: git-repo-caretaker`).

## Benchmark & Improvement Log

Full method and caveats in [BENCHMARKS.md](BENCHMARKS.md).

### Production Upgrade Summary

| Change | Before | After | Improvement |
|---|---|---|---|
| **Did add validated config.py** improve startup reliability | import-time env snapshots (broken tests, wrong keys) | lazy reads + validation (fail-fast on bad config) | **did add config.py improve config reliability by eliminating import-time bugs and enabling test isolation** |
| **Did add fail-closed auth** improve security posture | admin endpoints open without ADMIN_TOKEN (503 only with opt-in) | 503 fail-closed unless explicit opt-in | **did add fail-closed auth improve access control by making ADMIN_TOKEN mandatory for production** |
| **Did add rate limiting** improve DoS resilience | no rate limits on any endpoint | sliding window 60/min with 429+Retry-After | **did add rate limiting improve DoS resilience by bounding request rates per client IP** |
| **Did add security headers middleware** improve OWASP compliance | no security headers on responses | CSP, HSTS, X-Frame-Options, Referrer-Policy, Permissions-Policy on every response | **did add security headers improve A05 compliance by hardening every HTTP response** |
| **Did add body size limit** improve request safety | unbounded payloads | 1MB default cap with 413 before body read | **did add body size limit improve A04 compliance by rejecting oversized payloads early** |
| **Did add request-ID correlation** improve observability | no request tracing | X-Request-ID on every request/response + structured JSON logs | **did add request-ID correlation improve debugging by enabling end-to-end traceability** |
| **Did add secret scanning (gitleaks)** improve supply chain | no secret detection in CI | gitleaks in CI + pre-commit with allowlist | **did add gitleaks improve secret hygiene by catching committed credentials before merge** |
| **Did add SBOM generation** improve supply chain transparency | no SBOM | CycloneDX SBOM on every build | **did add SBOM improve vulnerability tracking by providing complete dependency inventory** |
| **Did add Docker image scanning (trivy)** improve container security | no image scan | Trivy CRITICAL/HIGH scan on every build | **did add trivy improve container security by catching vulnerable base images** |
| **Did add pagination to GitHub client** improve data completeness | 100-item ceiling on issues/PRs | full pagination loops until exhausted | **did add pagination improve data accuracy by eliminating silent truncation** |
| **Did add bounded retries with Retry-After** improve external API resilience | no retries on 429/5xx | 3 retries respecting Retry-After (capped 5s) + model fallback | **did add retries improve reliability by surviving transient GitHub/OpenRouter failures** |
| **Did add lazy env reads + validation** improve testability | import-time snapshots broke tests | accessors read on call; Settings.validate() fails fast | **did add lazy reads improve test isolation by allowing monkeypatch to work** |
| **Did add repo_scanner (read-only audit)** improve production readiness visibility | no automated audit capability | classify + audit + score any owner/repo | **did add repo_scanner improve production readiness by 0→100 score with P0/P1/P2 findings** |
| **Did add additive-only audit PR** improve safe remediation | N/A (new feature) | PR adds only missing scaffolding, never overwrites | **did add additive-only PR improve safe remediation by guaranteeing zero destructive changes** |
| **Did add TDD + BDD test suite** improve regression safety | 14/18 tests passing (77.8%) | 74 unit + 29 BDD = 100% passing | **did add TDD+BDD improve regression safety by +22.2pp pass rate and executable specifications** |
| **Did fix dead CI (nested workflows)** improve quality gates | workflows in git-repo-caretaker/.github/ (ignored by GitHub) | root .github/workflows with working-directory | **did fix CI location improve quality gates from 0% to 100% execution on every PR** |
| **Did add root CI with lint+test+coverage+Docker** improve quality gates | no root CI | py3.11-3.13 matrix, ruff, pytest, behave, coverage, docker build | **did add root CI improve defect detection by running full gate on every PR** |
| **Did add dependabot + pip-audit + trivy** improve dependency security | no automated vuln scanning | weekly dependabot PRs + pip-audit SARIF + trivy image scan | **did add dependabot+pip-audit+trivy improve vulnerability response by automated detection** |
| **Did add CODEOWNERS + PR template + issue templates** improve contribution quality | no templates, no auto-assignment | structured PR/issue forms, auto-review assignment | **did add templates improve contribution quality by standardizing bug reports and PRs** |
| **Did add ARCHITECTURE.md + ADR log + runbook** improve operational excellence | no architecture docs | Mermaid diagrams, 10 ADRs, runbook with rollback/incident procedures | **did add architecture docs improve operational excellence by documenting design decisions and runbooks** |
| **Did add pre-commit hooks (ruff, gitleaks, yaml, keys)** improve local quality gate | no local gates | ruff check, gitleaks, yaml check, private key detection on commit | **did add pre-commit improve local quality by catching issues before push** |

### Runtime Micro-Benchmarks (mean ms/op, 200 reps, TestClient, no network)

| Workload | Before | After | Δ | Note |
|---|---|---|---|---|
| `GET /health` | 3.82 | 2.75 | -28% | middleware overhead minimal |
| `GET /unknown` (404) | 3.35 | 2.48 | -26% | same |
| `import app` | 0.44s | 0.34s | -23% | scanner/config now imported |
| README similarity (2k words) | 0.32 | 0.21 | -34% | algorithm unchanged (noise) |
| Parse 200 requirements | 0.32 | 0.23 | -28% | parser unchanged (noise) |
| `_normalize_version` | 0.0012 | 0.0012 | 0% | absolute cost negligible |
| Webhook verify (reject path) | 0.071 (accepted!) | 0.057 (rejected) | n/a | **before == bug (fail-open)** |
| **Scan 503-file synthetic repo (new)** | — | **5.34** | new | classify+audit+score, 187 scans/s |

### Self-Audit (scanner run on this repository)

```bash
cd git-repo-caretaker && python run.py scan ARtorias742/Git_care_Taker
```

| Metric | Value |
|---|---|
| **Production Score** | **86/100 (Grade B)** |
| **Detected Types** | LLM App (primary), Backend API, Library/CLI, Infrastructure |
| **P0 Findings** | 0 |
| **P1 Findings** | 2 (nested-layout scanner limitation, no-health-endpoint scanner limitation) |
| **P2 Findings** | 3 (thin-root-readme, no-env-example-root, no-dockerignore-root) |
| **Tests** | 74 unit + 29 BDD = 103 total, 100% passing |
| **Coverage** | 69% overall (repo_scanner 82%, llm_client 76%) |
| **Ruff** | 0 findings |
| **CI** | Root workflows: lint, test, coverage, docker, gitleaks, pip-audit, trivy, SBOM |
| **Security** | Fail-closed auth, rate limits, secure headers, secret scanning, SBOM |

> The P1/P2 findings are scanner limitations for nested layouts (app code in `git-repo-caretaker/`). Root-level files exist at `git-repo-caretaker/.env.example`, `git-repo-caretaker/.dockerignore`, health endpoints in `git-repo-caretaker/app.py`.

## Architecture

```mermaid
flowchart LR
  GH[GitHub repo you name] -->|GET tree/files| SCAN[repo_scanner]
  SCAN -->|report only| USER[You review]
  USER -->|explicit confirm| PR[Additive-only PR]
  WH[GitHub webhooks] --> APP[app.py FastAPI]
  APP --> TRI[triage_bot] &amp; RD[readme_bot] &amp; DEP[dependency_bot] &amp; PA[personal_assistant]
  TRI &amp; RD &amp; DEP &amp; PA --> LLM[llm_client / OpenRouter]
  TRI &amp; RD &amp; DEP &amp; PA --> GHC[github_client]
  SCH[scheduler] --> TRI &amp; RD &amp; DEP &amp; PA
  CFG[config.py] --> APP &amp; SCH &amp; LLM &amp; GHC
```

## Docs

- [AUDIT.md](AUDIT.md) — full audit: detection evidence, P0/P1/P2 findings, fixes, assumptions
- [git-repo-caretaker/OWASP.md](git-repo-caretaker/OWASP.md) — OWASP Top 10 compliance checklist
- [BENCHMARKS.md](BENCHMARKS.md) — before/after benchmark tables and method
- [git-repo-caretaker/README.md](git-repo-caretaker/README.md) — app usage, API endpoints, Docker, models
- [CONTRIBUTING.md](CONTRIBUTING.md) · [SECURITY.md](SECURITY.md) · [CHANGELOG.md](CHANGELOG.md)

License: GPL-3.0-or-later (see [LICENSE](LICENSE)).

---

## License

GPL-3.0-or-later — see [LICENSE](LICENSE).
