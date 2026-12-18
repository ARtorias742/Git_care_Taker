# ADR-005: Additive-Only Audit PRs

**Status**: Accepted
**Date**: 2024-12-15
**Deciders**: @ARtorias742
**Technical Story**: Scanner PR safety - never overwrite existing files

## Context

When the scanner opens an audit PR, it adds scaffolding files (CI workflow, `.gitignore`, `.env.example`, etc.). The critical constraint: **never overwrite or delete any existing file** in the target repository.

## Decision

`build_scaffold(report, paths)` takes the set of existing file paths and **only returns files that don't already exist**. The PR creation flow:
1. `scan_repo()` identifies missing baseline files
2. `build_scaffold()` filters out any paths in `existing_paths`
3. `apply_audit_pr()` creates a new branch and adds only the missing files
4. PR body explicitly states: "additive-only; does not modify or delete any existing file"

## Consequences

### Positive
- Zero risk of destroying user's custom configs
- Safe to auto-merge after review
- Clear diff: only additions shown

### Negative
- If user has a broken CI workflow, scanner won't fix it (only adds if missing)
- User must manually update existing files based on audit findings

### Neutral
- Explicit design choice: auditor reports, human decides fixes

## Alternatives Considered

| Alternative | Pros | Cons | Decision |
|-------------|------|------|----------|
| Overwrite with "best practice" templates | Fixes broken configs | Destroys customizations; dangerous | Rejected |
| Backup original, then overwrite | Preserves history | Complex; still modifies without review | Rejected |
| Additive-only | Safe; clear intent | Doesn't fix existing bad files | Accepted |

## Validation

- Tests: `test_scaffold_is_additive_only` verifies existing files not in scaffold output
- Manual: scan a repo with existing CI → PR only adds missing files (`.env.example`, etc.)

## References

- `repo_scanner.py`: `build_scaffold()`, `apply_audit_pr()`
- PR template body text