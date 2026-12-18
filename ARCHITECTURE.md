# Architecture Overview

## System Context

```mermaid
flowchart TB
    subgraph "External Systems"
        GH[GitHub API]
        OR[OpenRouter LLM API]
        SMTP[SMTP Server]
    end

    subgraph "Git-Repo-Caretaker"
        APP[app.py FastAPI Server]
        SCH[scheduler.py APScheduler]
        CLI[run.py CLI]
        SCAN[repo_scanner.py]
    end

    subgraph "Core Modules"
        LLM[llm_client.py]
        GHC[github_client.py]
        CFG[config.py]
    end

    subgraph "Bots"
        RB[readme_bot.py]
        TB[triage_bot.py]
        DB[dependency_bot.py]
        PA[personal_assistant.py]
    end

    GH -->|Webhooks| APP
    GH -->|REST API| GHC
    OR -->|Chat Completions| LLM
    SMTP -->|Email| PA
    APP --> LLM
    APP --> GHC
    APP --> RB
    APP --> TB
    APP --> DB
    APP --> PA
    SCH --> RB
    SCH --> TB
    SCH --> DB
    SCH --> PA
    CLI --> RB
    CLI --> TB
    CLI --> DB
    CLI --> PA
    CLI --> SCAN
    SCAN --> GHC
    SCAN --> LLM
    CFG -.->|Config| APP
    CFG -.->|Config| SCH
    CFG -.->|Config| CLI
    CFG -.->|Config| LLM
    CFG -.->|Config| GHC
```

## Component Diagram

```mermaid
flowchart LR
    subgraph "Entry Points"
        WS[Webhook Server\n:8000]
        CRON[Cron Scheduler]
        CLIENT[CLI Runner]
        SCANNER[Repo Scanner]
    end

    subgraph "Configuration Layer"
        CONFIG[config.py\nValidated Settings]
        ENV[Environment Variables\n.env file]
    end

    subgraph "External Adapters"
        GH_CLIENT[GitHub Client\nREST + Retries]
        LLM_CLIENT[LLM Client\nOpenRouter + Fallback]
        EMAIL[Email Sender\nSMTP]
    end

    subgraph "Bot Implementations"
        README_BOT[README Bot\nGenerate/Update]
        TRIAGE_BOT[Triage Bot\nLabel/Assign/Comment]
        DEP_BOT[Dependency Bot\nCheck/Update PRs]
        PERS_ASST[Personal Assistant\nDigest/Agenda/Backup]
        SCAN_BOT[Scanner\nClassify/Audit/Score]
    end

    subgraph "Infrastructure"
        LOG[Loguru\nStructured Logs]
        RATE[Rate Limiter\nSliding Window]
        AUTH[Admin Auth\nBearer Token]
        HB[Health/Ready\nEndpoints]
    end

    ENV --> CONFIG
    CONFIG --> WS
    CONFIG --> CRON
    CONFIG --> CLIENT
    CONFIG --> SCANNER
    CONFIG --> GH_CLIENT
    CONFIG --> LLM_CLIENT

    WS --> RATE
    WS --> AUTH
    WS --> LOG
    WS --> HB
    WS --> TRIAGE_BOT
    WS --> README_BOT
    WS --> DEP_BOT
    WS --> PERS_ASST
    WS --> SCAN_BOT

    CRON --> README_BOT
    CRON --> TRIAGE_BOT
    CRON --> DEP_BOT
    CRON --> PERS_ASST

    CLIENT --> README_BOT
    CLIENT --> TRIAGE_BOT
    CLIENT --> DEP_BOT
    CLIENT --> PERS_ASST
    CLIENT --> SCAN_BOT

    SCANNER --> GH_CLIENT
    SCANNER --> LLM_CLIENT
    SCAN_BOT --> GH_CLIENT

    GH_CLIENT --> GH_API
    LLM_CLIENT --> OR_API
    EMAIL --> SMTP
```

## Data Flow: Webhook Processing

```mermaid
sequenceDiagram
    participant GitHub
    participant Middleware
    participant App
    participant TriBot
    participant LLM
    participant GH_API

    GitHub->>Middleware: POST /webhook (HMAC signed)
    Middleware->>Middleware: Check body size (413 if over)
    Middleware->>Middleware: Check rate limit (429 if exceeded)
    Middleware->>App: Forward request
    App->>App: Verify HMAC (fail-closed)
    App->>App: Parse event type
    alt Issue Opened
        App->>TriBot: triage_issue(repo, number)
        TriBot->>LLM: classify_issue(title, body)
        LLM-->>TriBot: ["bug", "enhancement"]
        TriBot->>GH_API: add_labels
        TriBot->>LLM: draft_comment(...)
        TriBot->>GH_API: post_comment
    else PR Opened
        App->>TriBot: triage_pr(repo, number)
        TriBot->>GH_API: get_changed_files
        TriBot->>LLM: draft_pr_comment(...)
        TriBot->>GH_API: post_review_comment
    else Push to Main
        App->>README_BOT: run(repo, branch, force)
        README_BOT->>GH_API: get_repo_tree + file contents
        README_BOT->>LLM: generate_readme(metadata)
        README_BOT->>GH_API: create_branch + update_file + create_pr
    end
```

## Data Flow: Repo Scanner

```mermaid
sequenceDiagram
    participant User
    participant CLI/API
    participant Scanner
    participant GH_API
    participant LLM

    User->>CLI/API: scan owner/repo [--open-pr --yes]
    CLI/API->>Scanner: scan_repo(repo, branch)
    Scanner->>GH_API: get_repo_tree (recursive)
    Scanner->>GH_API: get_file_content (manifests, samples)
    Scanner->>Scanner: classify(paths, manifests)
    Scanner->>Scanner: audit(entries, manifests, samples, readme)
    Scanner->>Scanner: score(findings)
    Scanner->>LLM: executive_summary(findings) [optional]
    Scanner-->>CLI/API: Report {score, grade, findings, detected}
    alt --open-pr --yes / confirm=true
        User->>CLI/API: Confirm (typed/API)
        CLI/API->>Scanner: apply_audit_pr(report, confirm=True)
        Scanner->>GH_API: create_branch
        Scanner->>GH_API: update_file (scaffold files only)
        Scanner->>GH_API: create_pr (additive-only)
    end
```

## Security Boundaries

```mermaid
flowchart TB
    subgraph "Public Internet"
        ATTACKER[Attacker]
    end

    subgraph "DMZ / Platform Edge"
        TLS[TLS Termination]
        WAF[WAF / Rate Limit]
    end

    subgraph "Application Network"
        APP[FastAPI App]
        MIDDLEWARE[Security Middleware]
    end

    subgraph "Trusted Services"
        GH_API[GitHub API]
        OR_API[OpenRouter API]
        SMTP[SMTP]
    end

    subgraph "Secrets Store"
        ENV[Environment Variables]
        ADMIN[ADMIN_TOKEN]
        WH_SEC[WEBHOOK_SECRET]
        GH_TOK[GH_TOKEN]
        OR_KEY[OPENROUTER_KEY]
    end

    ATTACKER -.->|Blocked| TLS
    TLS --> WAF
    WAF --> MIDDLEWARE
    MIDDLEWARE -->|Body Size Check| APP
    MIDDLEWARE -->|Rate Limit| APP
    MIDDLEWARE -->|Security Headers| APP
    MIDDLEWARE -->|Auth Gate| APP

    APP -.->|Never logs| ENV
    APP -->|HMAC Verify| WH_SEC
    APP -->|Bearer Check| ADMIN
    APP -->|REST Calls| GH_API
    APP -->|LLM Calls| OR_API
    APP -->|Email| SMTP

    classDef secret fill:#ffcccc,stroke:#ff0000;
    class ENV,ADMIN,WH_SEC,GH_TOK,OR_KEY secret;
```

## Deployment Architecture

```mermaid
flowchart TB
    subgraph "Development"
        LOCAL[Local Dev\nuvicorn + reload]
        TEST[TestClient\npytest + behave]
    end

    subgraph "CI/CD Pipeline"
        GHA[GitHub Actions]
        LINT[Ruff Lint]
        TYPE[Compile Check]
        UNIT[Unit Tests]
        BDD[BDD Tests]
        COV[Coverage]
        SEC[Secret Scan]
        VULN[Vuln Scan]
        SBOM[SBOM Gen]
        DOCKER[Docker Build]
        TRIVY[Image Scan]
    end

    subgraph "Production (Free Tier)"
        PLATFORM[Fly.io / Railway / Render]
        CONTAINER[Docker Container\nNon-root UID 1000]
        VOLUME[Persistent Volume\n/data for SQLite]
        HEALTH[Health Checks\n/health /ready]
        LOGS[Structured Logs\nJSON + Request-ID]
    end

    LOCAL --> GHA
    TEST --> GHA
    GHA --> LINT
    GHA --> TYPE
    GHA --> UNIT
    GHA --> BDD
    GHA --> COV
    GHA --> SEC
    GHA --> VULN
    GHA --> SBOM
    GHA --> DOCKER
    GHA --> TRIVY
    DOCKER --> PLATFORM
    PLATFORM --> CONTAINER
    CONTAINER --> VOLUME
    CONTAINER --> HEALTH
    CONTAINER --> LOGS
```

## Key Design Decisions

| Decision | Rationale | ADR |
|----------|-----------|-----|
| Nested `git-repo-caretaker/` layout | Preserve existing hosted repo structure | ADR-001 |
| Fail-closed auth (503 without ADMIN_TOKEN) | Security by default; explicit opt-in for dev | ADR-002 |
| Lazy env reads in config.py | Tests can set env after import; no import-time snapshots | ADR-003 |
| Read-only scanner by default | Never write to target repo without explicit confirmation | ADR-004 |
| Additive-only audit PR | Never overwrite/delete existing files; safe to merge | ADR-005 |
| Free-tier OpenRouter models only | Zero cost; automatic fallback chain | ADR-006 |
| In-memory rate limiter | No external Redis dependency; per-process acceptable | ADR-007 |
| Structured JSON logs + Request-ID | Correlation across services; observability | ADR-008 |
| Pagination in GitHub client | Handle repos with >100 issues/PRs | ADR-009 |
| Bounded retries with Retry-After | Respect upstream rate limits; prevent cascade | ADR-010 |

## Scalability Considerations

| Aspect | Current | Future |
|--------|---------|--------|
| Rate limiting | In-memory per process | Redis-backed for multi-instance |
| Scheduler | APScheduler in-process | External (cron, Cloud Scheduler) |
| SQLite DB | Local file /data/caretaker.db | PostgreSQL for HA |
| LLM calls | Sync in threadpool | Async with connection pooling |
| Webhook processing | BackgroundTasks | Celery/RQ for durability |
| Secret scanning | gitleaks in CI | Pre-commit + CI + scheduled |