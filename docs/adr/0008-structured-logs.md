# ADR-008: Structured JSON Logs with Request-ID Correlation

**Status**: Accepted
**Date**: 2024-12-15
**Deciders**: @ARtorias742
**Technical Story**: Observability - logging

## Context

Production services need structured logs for:
- Debugging distributed requests
- Correlation across services (webhook → bot → LLM → GitHub)
- Log aggregation (Datadog, Loki, Elasticsearch, etc.)
- Alerting on error patterns
- Audit trails for security events

## Decision

Use **Loguru** with:
- **JSON output** in production (configurable via `LOGURU_FORMAT`)
- **Request-ID** on every request/response (from `X-Request-ID` header or generated)
- **Redaction**: sensitive fields never logged (tokens, secrets, keys)
- **Context binding**: module, function, line number
- **Levels**: DEBUG for request/response, INFO for lifecycle, WARNING for auth failures, ERROR for exceptions

Middleware adds `X-Request-ID` to every response for client-side correlation.

## Consequences

### Positive
- Full request tracing from ingress to egress
- Easy filtering by request_id in log aggregators
- Security events (failed auth, webhook reject) clearly visible
- No secrets in logs (ready endpoint redacts, middleware doesn't log body)

### Negative
- Slightly larger log volume (JSON + request_id)
- Need log aggregation tool for full value (but human-readable too)

### Neutral
- Loguru chosen over stdlib `logging` for simpler API and better defaults

## Alternatives Considered

| Alternative | Pros | Cons | Decision |
|-------------|------|------|----------|
| Stdlib `logging` + `structlog` | Standard, powerful | More config, two libraries | Rejected |
| Loguru only | Simple, batteries included, JSON support | Less flexible than structlog | Accepted |
| Plain text logs | Human readable | Hard to parse, no correlation | Rejected |

## Validation

- Tests: `test_security.py::TestSecurityHeaders` verifies `X-Request-ID` echoed/generated
- Tests: `test_security.py::TestNoSecretLeaks` verifies tokens not in 401 response
- Manual: `curl -H "X-Request-ID: abc123" /health` returns same ID
- Logs show: `[abc123] GET /health -> 200`

## References

- `app.py`: `security_middleware`, `SECURITY_HEADERS`, loguru config
- [Loguru Documentation](https://loguru.readthedocs.io/)
- OWASP A09: Security Logging and Monitoring Failures