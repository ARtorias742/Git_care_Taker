# ADR-010: Bounded Retries with Retry-After for External APIs

**Status**: Accepted
**Date**: 2024-12-15
**Deciders**: @ARtorias742
**Technical Story**: Resilience - GitHub and OpenRouter API retries

## Context

External API calls (GitHub REST, OpenRouter LLM) can fail transiently:
- Rate limiting (429 with `Retry-After`)
- Server errors (500, 502, 503, 504)
- Network blips

Without retries, transient failures cause:
- Failed webhook processing
- Missed scheduled jobs
- Broken user experience

## Decision

**GitHub Client** (`github_client.py`):
- Retries up to 3 attempts on 429/5xx
- Respects `Retry-After` header (capped at 5 seconds)
- Exponential backoff fallback (2^attempt seconds, max 5s)
- No retries on 4xx (client errors)

**LLM Client** (`llm_client.py`):
- Falls back through `FREE_MODELS` list on any error
- Each model tried once (no per-model retries to avoid quota waste)
- Logs each fallback attempt

## Consequences

### Positive
- Resilient to transient failures
- Respects upstream rate limits (no hammering)
- Automatic model failover for LLM
- Configurable via env vars (implicit via constants)

### Negative
- Increased latency on retries (mitigated: capped at 5s)
- Multiple model attempts consume more quota (mitigated: free tier)

### Neutral
- Pattern follows cloud best practices (AWS SDK, Google Cloud client libraries)

## Alternatives Considered

| Alternative | Pros | Cons | Decision |
|-------------|------|------|----------|
| No retries | Simple, fast | Fragile; transient failures break flows | Rejected |
| Unbounded retries | Eventually succeeds | Can hammer upstream; cascade failures | Rejected |
| Circuit breaker | Prevents cascade | Complexity; overkill for 2 upstreams | Rejected |
| Bounded retries + fallback | Resilient, respects limits | Slight latency | Accepted |

## Validation

- Tests: `test_units.py::TestGitHubClientTransport::test_request_retries_on_429_then_succeeds` verifies 429 retry
- Tests: `test_units.py::TestGitHubClientTransport::test_request_raises_after_exhausting_retries` verifies 3-attempt cap
- Manual: simulate 429 → succeeds on retry

## References

- `github_client.py`: `_request()` retry logic
- `llm_client.py`: `FREE_MODELS` fallback chain
- [Cloud Retry Best Practices](https://cloud.google.com/architecture/retry-strategies)