# ADR-004: Read-Only Repo Scanner by Default

**Status**: Accepted
**Date**: 2024-12-15
**Deciders**: @ARtorias742
**Technical Story**: Production scanner - safety first

## Context

The new `repo_scanner.py` can scan any GitHub repository and produce a production-readiness audit. The critical safety requirement: **never write to a target repo without explicit owner confirmation**.

## Decision

- `scan_repo()` is **read-only** by default — only uses GitHub GET endpoints
- Opening an audit PR requires **two explicit confirmations**:
  1. CLI: User must type the repo name (or use `--yes` flag)
  2. API: Caller must send `confirm=true` in request body
- `apply_audit_pr(confirm=False)` **raises `PermissionError`** — cannot be bypassed
- Even with confirmation, the PR is **additive-only**: adds `AUDIT.md` + missing scaffolding files (CI, `.gitignore`, templates); never overwrites or deletes existing files

## Consequences

### Positive
- Zero risk of accidental modification to target repos
- Clear audit trail: PR shows exactly what would be added
- Owner reviews before any write occurs
- Aligns with "ask before act" principle for automation

### Negative
- Extra step for legitimate use cases (must confirm twice)
- CLI requires TTY for interactive confirmation (fails in CI without `--yes`)

### Neutral
- Pattern matches GitHub's own security practices (PRs require review)

## Alternatives Considered

| Alternative | Pros | Cons | Decision |
|-------------|------|------|----------|
| Write by default, opt-out | Convenient | Dangerous; violates safety principle | Rejected |
| Single confirmation | Simpler | Still risky; easy to script accidentally | Rejected |
| Read-only + dual confirmation | Maximum safety | Slight friction | Accepted |

## Validation

- Tests: `test_scanner.py` verifies `apply_audit_pr` raises without `confirm=True`
- BDD: `production_audit.feature` covers CLI `--open-pr --yes` and API `confirm=true`
- Manual: `python run.py scan owner/repo` produces report, no PR; `--open-pr` asks for confirmation

## References

- `repo_scanner.py`: `scan_repo()` vs `apply_audit_pr()`
- `run.py`: `cmd_scan()` confirmation logic
- `app.py`: `/run/scan` endpoint `confirm` parameter