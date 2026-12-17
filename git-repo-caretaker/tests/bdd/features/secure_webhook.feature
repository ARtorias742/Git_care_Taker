Feature: Secure Webhook Receiver
  As a platform operator
  I want the webhook endpoint to be fail-closed and HMAC-verified
  So that unauthenticated or tampered payloads are rejected

  Scenario: Missing webhook secret rejects all payloads
    Given GITHUB_WEBHOOK_SECRET is not set
    And CARETAKER_ALLOW_INSECURE_WEBHOOK is not set
    When I POST /webhook with a valid JSON payload
    Then the response is 401

  Scenario: Valid HMAC signature is accepted
    Given GITHUB_WEBHOOK_SECRET is "s3cr3t"
    When I POST /webhook with payload {"action":"opened","issue":{"number":1},"repository":{"full_name":"owner/repo"}} and X-Hub-Signature-256 = sha256(HMAC(payload, "s3cr3t"))
    Then the response is 200 and body contains "queued"

  Scenario: Invalid HMAC signature is rejected
    Given GITHUB_WEBHOOK_SECRET is "s3cr3t"
    When I POST /webhook with payload {"action":"opened","issue":{"number":1},"repository":{"full_name":"owner/repo"}} and wrong X-Hub-Signature-256
    Then the response is 401

  Scenario: Rate limiting returns 429 with Retry-After after N requests
    Given RATE_LIMIT_PER_MIN is 5
    When I make 5 requests to /health from the same IP
    And I make a 6th request
    Then the 6th response is 429
    And the 6th response has a Retry-After header

  Scenario: Request body larger than MAX_BODY_BYTES returns 413
    Given MAX_BODY_BYTES is 100
    When I POST /run/scan with a JSON body of 500 bytes and valid admin token
    Then the response is 413
