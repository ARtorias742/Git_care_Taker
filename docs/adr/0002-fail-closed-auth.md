# ADR-002: Fail-Closed Authentication for Admin Endpoints

**Status**: Accepted
**Date**: 2024-12-15
**Deciders**: @ARtorias742
**Technical Story**: Security hardening - admin endpoint protection

## Context

Originally, admin endpoints (`/run/*`, `/chat`, `/run/scan`) had no authentication. Later, a bearer token (`ADMIN_TOKEN` via `X-Caretaker-Token` header) was added but defaulted to allowing unauthenticated access if `ADMIN_TOKEN` was unset. This created a security risk: deployments without the token were wide open.

## Decision

All admin endpoints **fail closed** (return 503 Service Unavailable) when `ADMIN_TOKEN` is not configured. An explicit opt-in `CARETAKER_ALLOW_UNAUTHENTICATED=1` is required for local development only. This is a breaking change for existing deployments — they must set `ADMIN_TOKEN`.

## Consequences

### Positive
- Security by default: no accidental exposure
- Clear signal to operators: `ADMIN_TOKEN` is mandatory for production
- Fail-closed aligns with OWASP A01 (Broken Access Control) and A04 (Insecure Design)

### Negative
- Breaking change: existing deployments without `ADMIN_TOKEN` will get 503
- Local dev requires explicit opt-in env var

### Neutral
- Documentation updated in CHANGELOG.md and README

## Alternatives Considered

| Alternative | Pros | Cons | Decision |
|-------------|------|------|----------|
| Fail-open (allow if unset) | No breaking change | Insecure by default; deployments silently unprotected | Rejected |
| Optional auth with warning | Backward compatible | Still allows unauthenticated access | Rejected |
| Fail-closed with opt-in | Secure by default | Breaking change | Accepted |

## Validation

- Tests: `test_admin_gating.py` covers 503 without token, 401 with wrong token, pass with correct token
- BDD: `admin_gating.feature` exercises all scenarios
- Manual verification: `curl -X POST /run/deps` returns 503 without token

## References

- [OWASP A01: Broken Access Control](https://owasp.org/Top10/A01_2021-Broken_Access_Control/)
- [OWASP A04: Insecure Design](https://owasp.org/Top10/A04_2021-Insecure_Design/)
- CHANGELOG.md breaking changes section