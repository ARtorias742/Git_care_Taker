# ADR-001: Preserve Nested `git-repo-caretaker/` Layout

**Status**: Accepted
**Date**: 2024-12-15
**Deciders**: @ARtorias742
**Technical Story**: Repository restructuring

## Context

The original hosted repository had all application code in a `git-repo-caretaker/` subdirectory. Moving to a flat layout would:
- Break existing Docker builds and deployment configs
- Break existing clones and CI configurations
- Require updating all import paths and working directories
- Provide minimal benefit for a single-project repo

## Decision

Keep the nested `git-repo-caretaker/` layout. All GitHub Actions workflows live at the repo root with `working-directory: git-repo-caretaker`. Docker builds use `working-directory: git-repo-caretaker`. CLI commands run from `git-repo-caretaker/`.

## Consequences

### Positive
- Zero breaking changes for existing users
- No import path changes needed
- Docker and CI configs remain valid
- Clear separation between app code and orchestration docs

### Negative
- Slightly verbose paths in CI (`defaults.run.working-directory`)
- Root-level tooling (ruff, pytest) needs explicit paths or config
- Some developers expect flat layout by convention

### Neutral
- Pattern works well for monorepos; acceptable for single-project repos

## Alternatives Considered

| Alternative | Pros | Cons | Decision |
|-------------|------|------|----------|
| Flatten to root | Conventional, simpler paths | Breaks all existing deployments, Docker, CI, clones | Rejected |
| Symlinks | Preserves both | Confusing, breaks on Windows, git issues | Rejected |
| Keep nested | Zero breaking changes | Verbose CI paths | Accepted |

## Validation

- All existing CI workflows pass
- Docker build works from root and subdirectory
- Clean clone → `cd git-repo-caretaker && pip install -r requirements.txt` works

## References

- [GitHub Actions `working-directory`](https://docs.github.com/en/actions/using-workflows/workflow-syntax-for-github-actions#jobsjob_iddefaultsrunworking-directory)
- Docker `WORKDIR` documentation