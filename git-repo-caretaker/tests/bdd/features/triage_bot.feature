Feature: Triage Bot Labels and Assigns Issues
  As a maintainer
  I want new issues automatically labeled and assigned
  So that nothing falls through the cracks

  Scenario: Bug report gets "bug" label and assignee
    Given an issue titled "App crashes on login" with stack trace in body
    When I run triage_issue on it
    Then "bug" label is added
    And an assignee from maintainers is set
    And a friendly comment is posted asking for repro steps

  Scenario: Feature request gets "enhancement" label
    Given an issue titled "Add dark mode support" asking for a feature
    When I run triage_issue on it
    Then "enhancement" label is added

  Scenario: Question gets "question" label
    Given an issue titled "How to configure X?" ending with a question mark
    When I run triage_issue on it
    Then "question" label is added

  Scenario: Duplicate detection adds "duplicate" label and links
    Given an existing open issue "App crashes on login"
    And a new issue with same title is opened
    When I run triage_issue on the new one
    Then "duplicate" label is added
    And comment references the existing issue
