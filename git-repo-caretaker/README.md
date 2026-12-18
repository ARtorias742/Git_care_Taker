# 🤖 Git-Repo-Caretaker

An **agentic AI layer** that sits on top of your GitHub repo and handles repetitive
maintenance tasks — powered by free LLMs via [OpenRouter](https://openrouter.ai).

| Feature | What it does |
|---|---|
| 📝 **README Bot** | Auto-generates/refreshes README from code, configs, badges |
| 🏷️ **Triage Bot** | Labels new issues, detects duplicates, posts first-response comments |
| ⬆️ **Dependency Bot** | Detects outdated packages and opens update PRs |
| 📋 **Personal Assistant** | Release summaries, daily digests, meeting agendas, notebook backups |
| 🔎 **Repo Scanner (new)** | Read-only production audit of ANY `owner/repo` you name — classification, P0/P1/P2 findings, score; writes nothing without your explicit confirmation |

---

## ⚡ Quick Start (5 minutes)

### 1. Get your API keys

| Key | Where to get it |
|---|---|
| `GH_TOKEN` | [github.com/settings/tokens](https://github.com/settings/tokens) – scopes: `repo`, `workflow`, `read:org` |
| `OPENROUTER_API_KEY` | [openrouter.ai/keys](https://openrouter.ai/keys) – free account, no credit card |

### 2. Clone & configure

```bash
git clone https://github.com/yourname/git-repo-caretaker
cd git-repo-caretaker

# Copy and fill in the env file
cp .env.example .env
# Edit .env: set GH_TOKEN and OPENROUTER_API_KEY

# Edit config.yaml: set your repo name and maintainers
nano config.yaml
```

### 3. Install Python dependencies

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 4. Run your first task

```bash
# Refresh the README for your repo
python run.py readme  username/my-repo

# Triage all open issues
python run.py triage  username/my-repo --all

# Check for outdated dependencies (dry run)
python run.py deps    username/my-repo --dry-run

# Generate a meeting agenda
python run.py agenda  username/my-repo
```

---

## 🛠️ All CLI Commands

```
python run.py readme  owner/repo [--branch main] [--force]
python run.py triage  owner/repo --issue 42
python run.py triage  owner/repo --pr 17
python run.py triage  owner/repo --all
python run.py deps    owner/repo [--branch main] [--dry-run]
python run.py digest  owner/repo --assignee alice [--email]
python run.py agenda  owner/repo
python run.py release owner/repo
python run.py backup  --dir ~/notebooks --backup-repo owner/backups
python run.py scan    owner/my-repo            # read-only audit (default)
python run.py scan    owner/my-repo --md AUDIT.md
python run.py scan    owner/my-repo --open-pr  # asks first; --yes skips the prompt
```

---

## 🌐 Running the Webhook Server

The webhook server receives real-time GitHub events (new issue → auto-triage instantly).

```bash
# Start the server
uvicorn app:app --host 0.0.0.0 --port 8000 --reload

# Expose it to GitHub (for local development)
npx localtunnel --port 8000
# or
ngrok http 8000
```

Set the tunnel URL as a webhook in your GitHub repo:
> Settings → Webhooks → Add webhook
> Payload URL: `https://your-tunnel-url/webhook`
> Content type: `application/json`
> Secret: same value as `GITHUB_WEBHOOK_SECRET` in `.env`
> Events: Issues, Pull requests, Pushes, Releases

### API Endpoints

| Method | Path | Description |
|---|---|---|
| `GET` | `/health` | Health check |
| `POST` | `/webhook` | GitHub event receiver |
| `POST` | `/run/readme?force=false` | Trigger README update |
| `POST` | `/run/triage/{number}?kind=issue` | Triage single issue/PR |
| `POST` | `/run/triage-all` | Triage all open issues |
| `POST` | `/run/deps?dry_run=false` | Run dependency check |
| `GET` | `/run/digest?assignee=alice` | Generate to-do digest |
| `GET` | `/run/agenda` | Generate meeting agenda |
| `GET` | `/run/release-summary` | Generate release summary |

---

## 🐳 Docker Deployment

```bash
# Build and start both webhook server + scheduler
cp .env.example .env        # fill in your keys
docker compose up -d

# View logs
docker compose logs -f

# Stop
docker compose down
```

---

## ⚙️ GitHub Actions (no server needed)

> Workflows live at the **repo root** `.github/workflows/` (GitHub ignores nested ones) with `working-directory: git-repo-caretaker`. Root `ci.yml` runs lint+tests+Docker on every PR.

The `.github/workflows/` directory contains three workflows that run entirely
inside GitHub's free CI — no server required:

| Workflow | Trigger | What it does |
|---|---|---|
| `readme_update.yml` | Daily 06:00 UTC + every push | Refreshes README |
| `dependency_check.yml` | Every Monday 09:00 UTC | Opens dep-update PRs |
| `triage.yml` | New issue / new PR | Labels + comments |

**To enable them in your own repo:**

```bash
# Copy the workflows into your target repo
cp -r .github/workflows/ /path/to/your-repo/.github/workflows/
```

Then add these **repository secrets** (Settings → Secrets → Actions):
- `GH_TOKEN` – your GitHub token
- `OPENROUTER_API_KEY` – your OpenRouter key

---

## 🧠 Free LLM Models (OpenRouter)

The project defaults to `meta-llama/llama-3.3-70b-instruct:free`.
Edit `OPENROUTER_MODEL` in `.env` or `config.yaml` to switch:

| Model | Quality | Notes |
|---|---|---|
| `meta-llama/llama-3.3-70b-instruct:free` | ⭐⭐⭐⭐ | Best free option |
| `google/gemma-3-27b-it:free` | ⭐⭐⭐⭐ | Fast, good JSON |
| `mistralai/mistral-7b-instruct:free` | ⭐⭐⭐ | Lightweight |
| `meta-llama/llama-3.1-8b-instruct:free` | ⭐⭐ | Fastest |

The client automatically falls back through this list if a model is unavailable.

---

## 🧪 Tests

```bash
pytest tests/ -v
```

---

## 📁 Project Structure

```
git-repo-caretaker/
├── app.py                  # FastAPI webhook server
├── run.py                  # CLI entry point
├── scheduler.py            # APScheduler cron runner
├── llm_client.py           # OpenRouter LLM wrapper (with fallback)
├── github_client.py        # GitHub REST API wrapper
├── readme_bot.py           # README auto-generator
├── triage_bot.py           # Issue & PR triage
├── dependency_bot.py       # Dependency update checker
├── personal_assistant.py   # Release notes, digests, backups, agendas
├── config.yaml             # Main configuration
├── .env.example            # Environment variable template
├── requirements.txt
├── requirements-dev.txt      # pytest/ruff (CI)
├── config.py                 # validated config (single entry point)
├── repo_scanner.py           # read-only audit of any repo you name
├── Dockerfile
├── docker-compose.yml
├── tests/
│   └── test_all.py
└── .github/
    └── workflows/
        ├── readme_update.yml
        ├── dependency_check.yml
        └── triage.yml
```

---

## 🧪 Tests & Benchmarks

```bash
# Unit tests
pytest tests/ -v --cov=. --cov-report=term-missing

# BDD acceptance tests
behave tests/bdd/features

# Micro-benchmarks (200 reps, no network)
python benchmarks/bench.py --repeat 200
```

### Benchmark & Improvement Log

| Change | Before | After | Improvement |
|---|---|---|---|
| **Did add validated config.py** improve startup reliability | import-time env snapshots (broken tests, wrong keys) | lazy reads + validation (fail-fast on bad config) | **did add config.py improve config reliability by eliminating import-time bugs and enabling test isolation** |
| **Did add fail-closed auth** improve security posture | admin endpoints open without ADMIN_TOKEN (503 only with opt-in) | 503 fail-closed unless explicit opt-in | **did add fail-closed auth improve access control by making ADMIN_TOKEN mandatory for production** |
| **Did add rate limiting** improve DoS resilience | no rate limits on any endpoint | sliding window 60/min with 429+Retry-After | **did add rate limiting improve DoS resilience by bounding request rates per client IP** |
| **Did add security headers middleware** improve OWASP compliance | no security headers on responses | CSP, HSTS, X-Frame-Options, Referrer-Policy, Permissions-Policy on every response | **did add security headers improve A05 compliance by hardening every HTTP response** |
| **Did add body size limit** improve request safety | unbounded payloads | 1MB default cap with 413 before body read | **did add body size limit improve A04 compliance by rejecting oversized payloads early** |
| **Did add request-ID correlation** improve observability | no request tracing | X-Request-ID on every request/response + structured JSON logs | **did add request-ID correlation improve debugging by enabling end-to-end traceability** |
| **Did add pagination to GitHub client** improve data completeness | 100-item ceiling on issues/PRs | full pagination loops until exhausted | **did add pagination improve data accuracy by eliminating silent truncation** |
| **Did add bounded retries with Retry-After** improve external API resilience | no retries on 429/5xx | 3 retries respecting Retry-After (capped 5s) + model fallback | **did add retries improve reliability by surviving transient GitHub/OpenRouter failures** |
| **Did add repo_scanner (read-only audit)** improve production readiness visibility | no automated audit capability | classify + audit + score any owner/repo | **did add repo_scanner improve production readiness by 0→100 score with P0/P1/P2 findings** |
| **Did add additive-only audit PR** improve safe remediation | N/A (new feature) | PR adds only missing scaffolding, never overwrites | **did add additive-only PR improve safe remediation by guaranteeing zero destructive changes** |
| **Did add TDD + BDD test suite** improve regression safety | 14/18 tests passing (77.8%) | 74 unit + 29 BDD = 103 total, 100% passing | **did add TDD+BDD improve regression safety by +22.2pp pass rate and executable specifications** |
| **Did fix dead CI (nested workflows)** improve quality gates | workflows in git-repo-caretaker/.github/ (ignored by GitHub) | root .github/workflows with working-directory | **did fix CI location improve quality gates from 0% to 100% execution on every PR** |
| **Did add root CI with lint+test+coverage+Docker** improve quality gates | no root CI | py3.11-3.13 matrix, ruff, pytest, behave, coverage, docker build | **did add root CI improve defect detection by running full gate on every PR** |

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

---

## 🔒 Security Notes

- **Never** commit `.env` to git — it's in `.gitignore`.
- Use a **fine-grained GitHub token** scoped to just the target repo.
- Set `GITHUB_WEBHOOK_SECRET` so the server rejects unsigned payloads (fail-closed if unset; `CARETAKER_ALLOW_INSECURE_WEBHOOK=1` for local dev only).
- Set `ADMIN_TOKEN` — `/run/*`, `/chat` and `/run/scan` require it (`X-Caretaker-Token` header) and fail closed (503) without it.
- Run the Docker container as a non-root user (already configured).

---

## 📄 License

GPL-3.0-or-later — see the root LICENSE.
