Feature: Admin-Gated Endpoints Fail Closed
  As a security engineer
  I want /run/*, /chat, /run/scan to require ADMIN_TOKEN
  So that only authorized callers can trigger write operations

  Scenario: Missing ADMIN_TOKEN and no unauthenticated opt-in returns 503
    Given ADMIN_TOKEN is not set
    And CARETAKER_ALLOW_UNAUTHENTICATED is not set
    When I POST /run/deps
    Then response is 503

  Scenario: Correct X-Caretaker-Token passes the gate
    Given ADMIN_TOKEN is "secret123"
    When I POST /chat with X-Caretaker-Token: secret123
    Then response is not 401 or 503 (may fail later on missing LLM key)

  Scenario: Wrong token returns 401
    Given ADMIN_TOKEN is "secret123"
    When I POST /chat with X-Caretaker-Token: wrong
    Then response is 401
