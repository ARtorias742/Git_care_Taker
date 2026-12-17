Feature: Personal Assistant Digest and Agenda
  As a maintainer
  I want daily digests and meeting agendas generated from GitHub data
  So that I stay on top of my workload

  Scenario: Daily digest summarizes my assigned issues
    Given repo has open issues assigned to "alice"
    When I call daily_todo_digest("owner/repo", "alice")
    Then the digest mentions each assigned issue by number
    And includes a priority action item for top 3

  Scenario: Meeting agenda lists open PRs and issues
    Given repo has 3 open PRs and 4 open issues
    When I call meeting_agenda("owner/repo")
    Then the agenda includes all PRs and top issues
    And has sections for Welcome, PR Review, Issue Prioritization, Blockers, Action Items
