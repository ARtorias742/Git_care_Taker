# Runbook — Git-Repo-Caretaker

> Operational procedures for deploying, monitoring, and incident response.

## Quick Reference

| Item | Value |
|------|-------|
| **Service Name** | git-repo-caretaker |
| **Port** | 8000 (HTTP) |
| **Health** | `GET /health` |
| **Readiness** | `GET /ready` |
| **Metrics** | Structured JSON logs (no Prometheus endpoint yet) |
| **Primary Deploy** | Fly.io / Railway / Render (Docker) |
| **Config** | Environment variables + `git-repo-caretaker/config.yaml` |
| **Secrets** | `GH_TOKEN`, `OPENROUTER_API_KEY`, `ADMIN_TOKEN`, `GITHUB_WEBHOOK_SECRET` |
| **Data** | SQLite at `/data/caretaker.db` (persisted volume) |
| **Logs** | JSON to stdout (Loguru) |

---

## Deployment

### Prerequisites

- Docker image built and pushed (CI does this)
- Platform account (Fly.io, Railway, Render, or any Docker host)
- GitHub Personal Access Token (fine-grained, `repo`, `workflow`, `read:org`)
- OpenRouter API Key (free tier)
- Generated `ADMIN_TOKEN` (secure random: `openssl rand -hex 32`)
- Generated `GITHUB_WEBHOOK_SECRET` (secure random: `openssl rand -hex 32`)

### Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `GH_TOKEN` | ✅ | GitHub PAT for API access |
| `OPENROUTER_API_KEY` | ✅ | OpenRouter key for LLM calls |
| `ADMIN_TOKEN` | ✅ | Bearer token for `/run/*`, `/chat`, `/run/scan` |
| `GITHUB_WEBHOOK_SECRET` | ✅ | HMAC secret for webhook verification |
| `GITHUB_REPO` | ✅ | Target repo (owner/name) for bots |
| `OPENROUTER_MODEL` | ❌ | Override default free model |
| `DEFAULT_BRANCH` | ❌ | Default branch (default: `main`) |
| `RATE_LIMIT_PER_MIN` | ❌ | Rate limit per IP (default: 60) |
| `MAX_BODY_BYTES` | ❌ | Max request body (default: 1MB) |
| `SMTP_*` | ❌ | Email config for digests |

### Deploy to Fly.io (Recommended)

```bash
# 1. Install flyctl
curl -L https://fly.io/install.sh | sh

# 2. Launch (first time)
fly launch --name git-repo-caretaker --region iad --no-deploy

# 3. Set secrets
fly secrets set GH_TOKEN=... OPENROUTER_API_KEY=... \
  ADMIN_TOKEN=... GITHUB_WEBHOOK_SECRET=... \
  GITHUB_REPO=owner/repo

# 4. Deploy
fly deploy

# 5. Verify
fly status
curl https://git-repo-caretaker.fly.dev/health
```

### Deploy to Railway

```bash
# 1. Connect GitHub repo to Railway
# 2. Add environment variables in Railway dashboard
# 3. Deploy automatically on push
```

### Deploy to Render

```bash
# 1. Create Web Service from GitHub repo
# 2. Build Command: `cd git-repo-caretaker && pip install -r requirements.txt`
# 3. Start Command: `cd git-repo-caretaker && uvicorn app:app --host 0.0.0.0 --port $PORT`
# 4. Add environment variables
# 5. Add persistent disk for `/data`
```

### Docker Compose (Self-Hosted)

```bash
# 1. Copy and fill .env
cp git-repo-caretaker/.env.example .env
# Edit .env with all required secrets

# 2. Start
docker compose up -d

# 3. Verify
curl http://localhost:8000/health
docker compose logs -f
```

---

## Configuration

### config.yaml (in `git-repo-caretaker/`)

```yaml
repo: "owner/your-repo"
branch: "main"
maintainers:
  - alice
  - bob
llm:
  model: "meta-llama/llama-3.3-70b-instruct:free"
readme:
  similarity_threshold: 0.85
  auto_on_push: false
dependencies:
  max_prs_per_run: 5
  check_python: true
  check_node: true
schedule:
  readme_cron: "0 6 * * *"
  triage_cron: "0 * * * *"
  deps_cron: "0 9 * * 1"
  digest_cron: "0 8 * * *"
  backup_cron: "0 23 * * *"
backup:
  enabled: false
  local_dir: "~/notebooks"
  github_repo: "owner/backups"
```

### Updating Config

1. Edit `git-repo-caretaker/config.yaml`
2. Restart service: `fly apps restart git-repo-caretaker` or `docker compose restart`
3. Verify `/ready` shows `config_loaded: true`

---

## Operations

### Health Checks

```bash
# Liveness (process alive)
curl https://your-app/health
# {"status":"ok","repo":"owner/repo","version":"1.2.0"}

# Readiness (config + secrets present)
curl https://your-app/ready
# {"status":"ready","checks":{"config_loaded":true,"github_token_configured":true,...}}
```

### Manual Bot Triggers

All require `X-Caretaker-Token: <ADMIN_TOKEN>` header:

```bash
# README refresh
curl -X POST -H "X-Caretaker-Token: $ADMIN_TOKEN" \
  https://your-app/run/readme

# Triage all open issues
curl -X POST -H "X-Caretaker-Token: $ADMIN_TOKEN" \
  https://your-app/run/triage-all

# Dependency check (dry run)
curl -X POST -H "X-Caretaker-Token: $ADMIN_TOKEN" \
  "https://your-app/run/deps?dry_run=true"

# Daily digest for user
curl -H "X-Caretaker-Token: $ADMIN_TOKEN" \
  "https://your-app/run/digest?assignee=alice"

# Meeting agenda
curl -H "X-Caretaker-Token: $ADMIN_TOKEN" \
  https://your-app/run/agenda

# Release summary
curl -H "X-Caretaker-Token: $ADMIN_TOKEN" \
  https://your-app/run/release-summary

# Scan any repo (read-only)
curl -X POST -H "X-Caretaker-Token: $ADMIN_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"repo": "owner/name"}' \
  https://your-app/run/scan
```

### CLI Usage (Local)

```bash
cd git-repo-caretaker
source .venv/bin/activate

# Scan any repo
python run.py scan owner/repo
python run.py scan owner/repo --md AUDIT.md
python run.py scan owner/repo --open-pr --yes  # additive-only PR

# README
python run.py readme owner/repo --force

# Triage
python run.py triage owner/repo --all
python run.py triage owner/repo --issue 42

# Dependencies
python run.py deps owner/repo --dry-run

# Personal assistant
python run.py digest owner/repo --assignee alice
python run.py agenda owner/repo
python run.py release owner/repo
```

---

## Monitoring & Alerting

### Log Patterns to Watch

```bash
# Failed webhook verification (potential attack)
grep "Invalid webhook signature" logs

# Admin auth failures
grep "Invalid or missing X-Caretaker-Token" logs

# Rate limit hits
grep "Rate limit exceeded" logs

# LLM failures (quota, model down)
grep "All models failed" logs

# GitHub API errors
grep "HTTP error" logs
```

### Key Metrics (from logs)

| Metric | Query | Alert Threshold |
|--------|-------|-----------------|
| Webhook success rate | `count(status=200) / count(*)` | < 99% |
| Admin auth failures | `count("Invalid or missing X-Caretaker-Token")` | > 10/min |
| LLM fallback rate | `count("Trying next")` | > 5/min |
| Rate limit 429s | `count("429 Too Many Requests")` | > 20/min |
| GitHub API 5xx | `count("HTTP error.*5[0-9][0-9]")` | > 5/min |

### Recommended Alerts (Prometheus/Log-based)

```yaml
# Example Prometheus rules (if metrics endpoint added)
groups:
- name: caretaker
  rules:
  - alert: CaretakerWebhookFailureRate
    expr: rate(http_requests_total{path="/webhook",status=~"5.."}[5m]) > 0.01
    for: 2m
    labels: {severity: critical}
    annotations:
      summary: "High webhook failure rate"
  - alert: CaretakerAdminAuthFailures
    expr: rate(log_messages_total{message=~".*Invalid.*X-Caretaker-Token.*"}[5m]) > 0.1
    for: 1m
    labels: {severity: warning}
    annotations:
      summary: "Admin auth failures spike"
```

---

## Incident Response

### Common Incidents

#### 1. Webhook Verification Failing (401)

**Symptoms**: GitHub webhook deliveries show 401; logs show "Invalid webhook signature"

**Diagnosis**:
- Check `GITHUB_WEBHOOK_SECRET` matches GitHub webhook settings
- Verify `X-Hub-Signature-256` header present
- Check for encoding issues (payload must be raw body)

**Resolution**:
```bash
# Verify secret matches
fly secrets list | grep GITHUB_WEBHOOK_SECRET
# Compare with GitHub Settings → Webhooks → Secret
# Rotate if needed:
fly secrets set GITHUB_WEBHOOK_SECRET=$(openssl rand -hex 32)
# Update GitHub webhook secret to match
```

#### 2. Admin Endpoints Returning 503

**Symptoms**: `/run/*`, `/chat`, `/run/scan` return 503

**Diagnosis**:
- `ADMIN_TOKEN` not set in environment
- `CARETAKER_ALLOW_UNAUTHENTICATED` not set (should not be in prod)

**Resolution**:
```bash
# Set ADMIN_TOKEN
fly secrets set ADMIN_TOKEN=$(openssl rand -hex 32)
# Restart
fly apps restart git-repo-caretaker
```

#### 3. LLM Calls Failing (All Models)

**Symptoms**: Logs show "All models failed"; bots return errors

**Diagnosis**:
- `OPENROUTER_API_KEY` invalid or expired
- OpenRouter service down
- Free tier quota exhausted

**Resolution**:
```bash
# Verify key
curl -H "Authorization: Bearer $OPENROUTER_API_KEY" \
  https://openrouter.ai/api/v1/auth/key
# Rotate key at openrouter.ai/keys
fly secrets set OPENROUTER_API_KEY=new_key
```

#### 4. GitHub API Rate Limited (429)

**Symptoms**: Logs show "HTTP error with 429"; bots slow/stall

**Diagnosis**:
- `GH_TOKEN` hitting rate limit (5000/hr for PAT)
- Multiple instances sharing token

**Resolution**:
- Use fine-grained token per instance
- Reduce scheduler frequency (`config.yaml` cron)
- Wait for reset (check `X-RateLimit-Reset` header)

#### 5. Container OOM / Restart Loop

**Symptoms**: `fly status` shows restarts; `docker stats` shows memory growth

**Diagnosis**:
- Memory leak in application
- SQLite DB growing unbounded
- Log buffer not flushing

**Resolution**:
- Check `fly logs` for OOM killer messages
- Add memory limit: `fly scale memory 512` (or 1024)
- Investigate SQLite: `PRAGMA journal_mode=WAL; VACUUM;`

---

## Backup & Restore

### SQLite Database

The scheduler stores idempotency keys in `/data/caretaker.db`.

**Backup** (automated via platform or manual):
```bash
# Fly.io
fly ssh console -C "sqlite3 /data/caretaker.db .backup /data/caretaker.db.bak"
fly ssh sftp get /data/caretaker.db.bak ./caretaker-$(date +%F).db

# Docker
docker compose exec webhook sqlite3 /data/caretaker.db .backup /data/caretaker.db.bak
docker cp $(docker compose ps -q webhook):/data/caretaker.db.bak ./caretaker-$(date +%F).db
```

**Restore**:
```bash
# Fly.io
fly ssh sftp put ./caretaker-2024-12-15.db /data/caretaker.db
fly apps restart git-repo-caretaker

# Docker
docker cp ./caretaker-2024-12-15.db $(docker compose ps -q webhook):/data/caretaker.db
docker compose restart webhook
```

### Configuration Backup

```bash
# Git-tracked: config.yaml, .env.example, docker-compose.yml
# Secrets: store in password manager (1Password, Bitwarden) or platform secret store
```

---

## Rollback Procedure

### Fly.io
```bash
# List releases
fly releases

# Rollback to previous
fly releases rollback -v <version>

# Or rollback to specific image
fly deploy -i registry.fly.io/git-repo-caretaker:<tag>
```

### Docker Compose
```bash
# Pull previous image tag
docker pull ghcr.io/owner/git-repo-caretaker:v1.1.0

# Update docker-compose.yml image tag
# Restart
docker compose up -d
```

### Git Rollback (Code)
```bash
# Revert problematic commit
git revert <commit-sha>
git push origin main
# CI/CD will deploy reverted version
```

---

## Security Procedures

### Secret Rotation (Quarterly)

```bash
# 1. Generate new secrets
ADMIN_TOKEN=$(openssl rand -hex 32)
GITHUB_WEBHOOK_SECRET=$(openssl rand -hex 32)
GH_TOKEN=<new-fine-grained-pat>
OPENROUTER_API_KEY=<new-openrouter-key>

# 2. Update platform secrets
fly secrets set ADMIN_TOKEN=$ADMIN_TOKEN \
  GITHUB_WEBHOOK_SECRET=$GITHUB_WEBHOOK_SECRET \
  GH_TOKEN=$GH_TOKEN \
  OPENROUTER_API_KEY=$OPENROUTER_API_KEY

# 3. Update GitHub webhook secret to match GITHUB_WEBHOOK_SECRET

# 4. Restart
fly apps restart git-repo-caretaker

# 5. Verify
curl -H "X-Caretaker-Token: $ADMIN_TOKEN" https://app/run/deps
```

### Vulnerability Response

1. **CI detects vuln** (pip-audit, trivy, gitleaks) → PR auto-created by dependabot
2. **Review PR** → merge if tests pass
3. **Deploy** → CI/CD auto-deploys on merge to main
4. **Verify** → check `/health`, run manual bot triggers

### Secret Exposure

If any secret appears in logs, git history, or PR:
1. **Immediately rotate** the exposed secret (see Secret Rotation)
2. **Remove from history** if in git: `git filter-repo --invert-paths --path .env` or BFG
3. **Audit access** — check GitHub audit log for unusual activity
4. **Document** in security incident log

---

## Maintenance Windows

| Task | Frequency | Window |
|------|-----------|--------|
| Dependency updates | Weekly (Dependabot) | Auto-merge patch; manual minor/major |
| Security scans | On every PR + weekly | CI |
| Log review | Daily | Automated alerts |
| Secret rotation | Quarterly | Scheduled |
| DB vacuum | Monthly | Low traffic |
| Platform updates | As needed | Announced |

---

## Contacts

| Role | Contact |
|------|---------|
| Primary Maintainer | @ARtorias742 |
| Security Reports | security@artorias.dev (or GitHub Security Advisory) |
| Platform Support | Fly.io / Railway / Render support |

---

## Appendix: Useful Commands

```bash
# View logs
fly logs -a git-repo-caretaker
docker compose logs -f webhook

# SSH into container
fly ssh console -a git-repo-caretaker
docker compose exec webhook bash

# Check config
fly ssh console -C "cat /app/git-repo-caretaker/config.yaml"

# Test webhook locally
ngrok http 8000
# Update GitHub webhook URL to ngrok URL

# Run scanner locally
cd git-repo-caretaker && python run.py scan owner/repo --md AUDIT.md

# Check SQLite
fly ssh console -C "sqlite3 /data/caretaker.db '.tables'"
fly ssh console -C "sqlite3 /data/caretaker.db 'SELECT * FROM idempotency_keys'"
```