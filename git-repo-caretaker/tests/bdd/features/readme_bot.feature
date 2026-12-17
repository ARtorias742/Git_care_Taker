Feature: README Refresh Bot
  As a maintainer
  I want the README auto-generated from repo metadata
  So that documentation stays in sync with the actual project

  Scenario: Readme bot skips update when content is already similar
    Given current README is "# Project\n\nDoes things."
    And generated README would be "# Project\n\nDoes things."
    When I run readme_bot.run(force=False)
    Then action is "skipped"

  Scenario: Readme bot opens PR when content differs significantly
    Given current README is "old content"
    And generated README is "# New Project\n\nFresh description"
    When I run readme_bot.run(force=False)
    Then action is "pr_created"
    And a PR is created with the new content
