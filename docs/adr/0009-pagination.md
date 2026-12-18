# ADR-009: Pagination in GitHub API Client

**Status**: Accepted
**Date**: 2024-12-15
**Deciders**: @ARtorias742
**Technical Story**: GitHub client - handle large repos

## Context

GitHub REST API paginates list endpoints (issues, PRs, repos) at 100 items per page by default. Repos with >100 open issues/PRs would only return the first page, silently missing the rest.

## Decision

All list methods in `github_client.py` implement **full pagination**:
- `list_open_issues()`: loops until page returns <100 items, filters out PRs
- `list_open_prs()`: loops until page returns <100 items
- `get_workflow_runs()`: uses `per_page=50` (fixed small set)
- Configurable `per_page` parameter (max 100 per GitHub)

## Consequences

### Positive
- Complete data for repos of any size
- No silent data loss
- Predictable behavior

### Negative
- More API calls (rate limit impact)
- Slightly slower for large repos

### Neutral
- Rate limit handled by retry logic (ADR-010)

## Alternatives Considered

| Alternative | Pros | Cons | Decision |
|-------------|------|------|----------|
| Single page (status quo) | Fast, fewer calls | Misses data >100 items | Rejected |
| `per_page=100` only | Fewer calls | Still misses >100 | Rejected |
| Full pagination loop | Complete data | More calls, rate limit pressure | Accepted |

## Validation

- Tests: `test_units.py::TestGitHubClientTransport::test_list_open_issues_paginates_and_filters_prs` verifies 2-page loop + PR filtering
- Tests: `test_units.py::TestGitHubClientTransport::test_list_open_prs_paginates` verifies pagination
- Manual: scan repo with 200+ issues → all returned

## References

- `github_client.py`: `list_open_issues()`, `list_open_prs()`
- [GitHub REST API Pagination](https://docs.github.com/en/rest/guides/using-pagination-in-the-rest-api)