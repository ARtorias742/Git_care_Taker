Feature: Dependency Check and Update Bot
  As a maintainer
  I want the dependency bot to find outdated packages and open PRs
  So that my repo stays up to date with security patches

  Scenario: Dry run lists outdated packages without opening PRs
    Given a repo with requirements.txt pinning requests==2.28.0
    And PyPI reports latest requests as 2.32.3
    When I run dependency check in dry-run mode
    Then the result lists requests 2.28.0 → 2.32.3
    And no PR is opened

  Scenario: Update bumps version in requirements.txt and opens PR
    Given a repo with requirements.txt pinning requests==2.28.0
    And PyPI reports latest requests as 2.32.3
    When I run dependency check with dry_run=false
    Then a PR is opened updating requests to 2.32.3
    And the PR body contains a changelog link

  Scenario: Node dependencies in package.json are also checked
    Given a repo with package.json pinning react to ^18.0.0
    And npm reports latest react as 18.3.1
    When I run dependency check
    Then the result includes react 18.0.0 → 18.3.1
    And the bumped package.json uses caret prefix
