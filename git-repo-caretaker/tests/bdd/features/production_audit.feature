Feature: Read-only Production Audit of Any Repository
  As a maintainer
  I want to scan any GitHub repository I name
  So that I can get a P0/P1/P2 finding report with a readiness score
  without the scanner ever writing to the target repo

  Background:
    Given a clean test environment
    And the ADMIN_TOKEN is set
    And the GH_TOKEN is set for read-only GitHub API access

  Scenario: Scan a healthy repo returns A grade with no P0 findings
    Given the scanner sees a repo with files
      | path                          | size |
      | requirements.txt              | 120  |
      | .github/workflows/ci.yml      | 500  |
      | README.md                     | 2000 |
      | app.py                        | 1800 |
      | LICENSE                       | 1000 |
      | CONTRIBUTING.md               | 400  |
      | SECURITY.md                   | 400  |
      | CHANGELOG.md                  | 400  |
      | .gitignore                    | 200  |
      | tests/test_app.py             | 400  |
    And the file contents include
      | path                 | content                                    |
      | requirements.txt     | fastapi==0.111.0\npytest>=8.0.0\n          |
      | .github/workflows/ci.yml | name: CI\non: [push]\njobs:\n  test: ...      |
      | README.md            | # My Project\n\nA healthy Python project with installation, configuration, usage, testing, deployment and license sections documented for contributors.\n\n## Install\n\n```bash\npip install -r requirements.txt\n```\n\n## Usage\n\nRun the service and call the health endpoint.\n\n## Tests\n\n```bash\npytest -q\n```\n\n## License\n\nMIT\n                 |
      | app.py               | import os\nfrom fastapi import FastAPI\napp = FastAPI()\n@app.get("/health")\ndef health():\n    return {"status": "ok"}\n                 |
      | LICENSE              | MIT License\n                 |
      | tests/test_app.py    | def test_health():\n    assert True\n                 |
    When I run the production scanner on "owner/healthy-repo"
    Then the report score is at least 90
    And the grade is "A"
    And the report is marked read_only true
    And no P0 findings are present
    And the detected types include "backend"

  Scenario: Scan flags committed secrets as P0
    Given the scanner sees a repo with files
      | path        | size |
      | .env        | 200  |
      | app.py      | 500  |
    And the file contents include
      | path  | content                       |
      | .env  | GH_TOKEN=ghp_secret123\n      |
      | app.py | import os\nos.getenv('X')\n   |
    When I run the production scanner on "owner/leaky-repo"
    Then the report score is at most 85
    And a finding with id "committed-secret" and severity "P0" exists
    And the finding path is ".env"
    And the finding impact mentions "rotation required"

  Scenario: Scan flags missing CI and .env.example as P1
    Given the scanner sees a repo with files
      | path        | size |
      | requirements.txt | 100 |
      | app.py      | 500  |
    And the file contents include
      | path                 | content                          |
      | requirements.txt     | requests==2.31.0\n               |
      | app.py               | import os\nprint(os.getenv("X"))\n                 |
    When I run the production scanner on "owner/gappy-repo"
    Then findings with ids "no-ci" and "no-env-example" both exist
    And both findings have severity "P1"

  Scenario: CLI scan writes AUDIT.md locally and does not open PR without confirmation
    Given the scanner would return a report with score 75
    And I run "python run.py scan owner/test --md /tmp/AUDIT.md"
    Then the exit code is 0
    And /tmp/AUDIT.md contains "Production Audit"
    And no PR is opened on the target repo

  Scenario: CLI scan with --open-pr --yes creates additive-only PR
    Given the scanner returns a report with scaffold files
      | path                      |
      | .github/workflows/ci.yml  |
      | .env.example              |
    And I run "python run.py scan owner/test --open-pr --yes" with PR
    Then the PR is opened with only scaffold files
    And no existing file is overwritten

  Scenario: /run/scan endpoint requires admin token and confirms before writing
    Given I POST /run/scan with {"repo": "owner/name"} and no X-Caretaker-Token
    Then the response is 401
    Given I POST with valid X-Caretaker-Token and confirm=false
    Then the response contains the read-only report
    And no PR is opened
    Given I POST with confirm=true
    Then the additive-only PR is opened
