"""
tests/test_security.py – TDD tests for the OWASP security hardening layer.

Covers: security headers on every response (A05), request-body size cap
(A04), per-client rate limiting with Retry-After (A04), X-Forwarded-For
client resolution behind a proxy, and no-secret-leak guarantees.
"""

import pytest


@pytest.fixture()
def client(monkeypatch):
    """TestClient with a fresh rate-limit window and small limits for speed."""
    from fastapi.testclient import TestClient

    monkeypatch.setenv("RATE_LIMIT_PER_MIN", "10000")
    monkeypatch.setenv("GITHUB_WEBHOOK_SECRET", "test-secret")
    monkeypatch.setenv("ADMIN_TOKEN", "adm")
    monkeypatch.setenv("GITHUB_REPO", "owner/name")
    import app as app_mod

    app_mod._reset_rate_limits()
    yield TestClient(app_mod.app, raise_server_exceptions=False)
    app_mod._reset_rate_limits()


class TestSecurityHeaders:
    """OWASP A05: every response carries the secure-header baseline."""

    def test_health_has_security_headers(self, client):
        r = client.get("/health")
        h = r.headers
        assert h["X-Content-Type-Options"] == "nosniff"
        assert h["X-Frame-Options"] == "DENY"
        assert h["Referrer-Policy"] == "no-referrer"
        assert "default-src 'none'" in h["Content-Security-Policy"]
        assert h["Permissions-Policy"] == "camera=(), microphone=(), geolocation=(), payment=()"
        assert h["Cache-Control"] == "no-store"
        assert "max-age=31536000" in h["Strict-Transport-Security"]

    def test_error_responses_also_hardened(self, client):
        r = client.get("/definitely-not-a-route")
        assert r.status_code == 404
        assert r.headers["X-Content-Type-Options"] == "nosniff"
        assert r.headers["X-Frame-Options"] == "DENY"

    def test_request_id_is_echoed_and_generated(self, client):
        r = client.get("/health", headers={"X-Request-ID": "abc123"})
        assert r.headers["X-Request-ID"] == "abc123"
        r2 = client.get("/health")
        assert r2.headers["X-Request-ID"]  # server-generated when absent


class TestBodySizeLimit:
    """OWASP A04: oversized payloads are rejected before being read (413)."""

    def test_oversized_content_length_rejected(self, client, monkeypatch):
        monkeypatch.setenv("MAX_BODY_BYTES", "100")
        client.post("/webhook", content=b"x" * 5000, headers={"X-Hub-Signature-256": "sha256=bad"})
        # Content-Length header is set automatically; middleware short-circuits.
        r = client.post(
            "/run/scan",
            content=b'{"repo":"' + b"owner/name" + b'","pad":"' + b"x" * 5000 + b'"}',
            headers={"X-Caretaker-Token": "adm"},
        )
        assert r.status_code == 413

    def test_normal_body_passes(self, client, monkeypatch):
        monkeypatch.setenv("MAX_BODY_BYTES", "100000")
        r = client.post("/run/scan", json={"repo": "owner/name"}, headers={"X-Caretaker-Token": "adm"})
        assert r.status_code != 413  # gate passed (may fail later on network-less env)


class TestRateLimiting:
    """OWASP A04: per-client sliding window with 429 + Retry-After."""

    def test_limit_exceeded_returns_429_with_retry_after(self, monkeypatch):
        from fastapi.testclient import TestClient

        import app as app_mod

        monkeypatch.setenv("RATE_LIMIT_PER_MIN", "3")
        app_mod._reset_rate_limits()
        c = TestClient(app_mod.app, raise_server_exceptions=False)
        codes = [c.get("/health").status_code for _ in range(5)]
        assert codes[:3] == [200, 200, 200]
        assert codes[3] == 429 and codes[4] == 429
        last = c.get("/health")
        assert "Retry-After" in last.headers

    def test_zero_disables_limiting(self, monkeypatch):
        from fastapi.testclient import TestClient

        import app as app_mod

        monkeypatch.setenv("RATE_LIMIT_PER_MIN", "0")
        app_mod._reset_rate_limits()
        c = TestClient(app_mod.app, raise_server_exceptions=False)
        assert all(c.get("/health").status_code == 200 for _ in range(50))

    def test_distinct_clients_have_distinct_buckets(self, monkeypatch):
        from fastapi.testclient import TestClient

        import app as app_mod

        monkeypatch.setenv("RATE_LIMIT_PER_MIN", "2")
        app_mod._reset_rate_limits()
        c = TestClient(app_mod.app, raise_server_exceptions=False)
        assert c.get("/health", headers={"X-Forwarded-For": "1.1.1.1"}).status_code == 200
        assert c.get("/health", headers={"X-Forwarded-For": "1.1.1.1"}).status_code == 200
        assert c.get("/health", headers={"X-Forwarded-For": "1.1.1.1"}).status_code == 429
        # Different client → fresh bucket
        assert c.get("/health", headers={"X-Forwarded-For": "2.2.2.2"}).status_code == 200

    def test_check_rate_limit_window_semantics(self):
        from app import _check_rate_limit, _reset_rate_limits

        _reset_rate_limits()
        assert _check_rate_limit("k", 1)[0] is True
        allowed, retry = _check_rate_limit("k", 1)
        assert allowed is False and 0 < retry <= 60
        # limit<=0 disables
        assert _check_rate_limit("other", 0) == (True, 0.0)
        _reset_rate_limits()


class TestNoSecretLeaks:
    """OWASP A02/A09: secrets never appear in responses or ready checks."""

    def test_401_body_contains_no_admin_token(self, client):
        r = client.post("/chat", json={"prompt": "hi"}, headers={"X-Caretaker-Token": "wrong"})
        assert r.status_code == 401
        assert "adm" not in r.text.replace("admin", "")  # token value never echoed
