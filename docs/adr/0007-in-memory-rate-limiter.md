# ADR-007: In-Memory Sliding Window Rate Limiter

**Status**: Accepted
**Date**: 2024-12-15
**Deciders**: @ARtorias742
**Technical Story**: DoS protection - rate limiting

## Context

The webhook server and admin endpoints need protection against:
- Brute-force attacks on admin endpoints
- Webhook flooding
- Accidental DoS from misconfigured clients
- LLM quota exhaustion via `/chat` endpoint

## Decision

Implement an **in-memory sliding window rate limiter** per client IP:
- Keyed by `X-Forwarded-For` (first hop) or `request.client.host`
- Configurable via `RATE_LIMIT_PER_MIN` env var (default 60/min)
- Returns `429 Too Many Requests` with `Retry-After` header when exceeded
- `RATE_LIMIT_PER_MIN=0` or negative disables limiting (for tests/local dev)
- Applied to **every request** via middleware (before body read)

## Consequences

### Positive
- Zero external dependencies (no Redis, no database)
- Simple, auditable implementation (~50 lines)
- Works out of the box on any platform
- Per-process: acceptable for single-instance deployments

### Negative
- **Per-process only**: multiple replicas have independent buckets (burst = N × limit)
- Memory grows with unique clients (mitigated: sliding window evicts old entries)
- Not suitable for high-scale multi-instance deployments without Redis

### Neutral
- Trade-off documented: simplicity vs. distributed accuracy

## Alternatives Considered

| Alternative | Pros | Cons | Decision |
|-------------|------|------|----------|
| Redis-backed (redis-py) | Distributed, accurate | New dependency, infrastructure, config | Rejected |
| `slowapi` library | Feature-rich | New dependency; overkill | Rejected |
| Nginx/Cloudflare rate limit | Distributed, offloaded | Platform-specific; not portable | Rejected |
| In-memory sliding window | Zero deps, portable | Per-process only | Accepted |

## Validation

- Tests: `test_security.py::TestRateLimiting` covers limit exceeded, Retry-After, distinct clients, zero disables
- BDD: `secure_webhook.feature` exercises 5 requests then 6th = 429
- Manual: `curl` loop hits 429 with Retry-After header

## References

- `app.py`: `_RATE_BUCKETS`, `_check_rate_limit()`, middleware
- `RATE_LIMIT_PER_MIN` env var documentation