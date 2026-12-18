# ADR-003: Lazy Environment Variable Reads in config.py

**Status**: Accepted
**Date**: 2024-12-15
**Deciders**: @ARtorias742
**Technical Story**: Configuration refactor - single validated entry point

## Context

Previously, modules like `llm_client.py`, `github_client.py`, and `app.py` read environment variables at **import time** (module-level constants like `GITHUB_TOKEN = _token()`). This caused several problems:

1. Tests couldn't set env vars after import — they'd get stale/empty values
2. Deployment configs that set env vars after container start would be ignored
3. No single source of truth for config precedence (env > yaml > defaults)
4. No validation of ranges/types at startup

## Decision

Create `config.py` as the **single validated configuration entry point** with:
- **Lazy reads**: accessor functions (`github_token()`, `openrouter_api_key()`) read `os.getenv()` on every call
- **Validated settings**: `Settings` dataclass with `validate()` method that fails fast on bad ranges
- **Precedence**: environment variables > `config.yaml` > hardcoded defaults
- **No import-time snapshots**: module-level constants removed or made compatible

## Consequences

### Positive
- Tests can `monkeypatch.setenv()` and get fresh values immediately
- Single source of truth for all config
- Validation catches misconfig at startup (or first use)
- Type coercion with clear error messages (`env_int`, `env_float`, `env_bool`)

### Negative
- Slight runtime overhead (negligible: dict lookup)
- Existing code using old `GITHUB_TOKEN` constants needs migration (preserved as compat snapshots)

### Neutral
- Pattern follows 12-factor app principles

## Alternatives Considered

| Alternative | Pros | Cons | Decision |
|-------------|------|------|----------|
| Import-time reads (status quo) | Simple | Breaks tests, deployments, no validation | Rejected |
| Pydantic BaseSettings | Full validation, env parsing | New dependency; overkill for this project | Rejected |
| Lazy accessors + validated dataclass | Zero deps, testable, validated | Slight verbosity | Accepted |

## Validation

- Tests: `test_config.py` covers validation errors, lazy token reads
- All existing tests pass after migration (74 unit + 29 BDD)
- Manual: `python -c "from config import load_settings; print(load_settings())"` works

## References

- [12-Factor Config](https://12factor.net/config)
- `config.py` implementation