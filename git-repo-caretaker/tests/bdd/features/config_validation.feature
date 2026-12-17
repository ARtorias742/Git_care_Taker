Feature: Configuration Validation Fails Fast
  As a developer
  I want config.py to reject invalid values at startup
  So that misconfiguration is caught immediately

  Scenario: similarity_threshold outside [0,1] raises ValueError
    When Settings(similarity_threshold=1.5).validate() is called
    Then ValueError with "similarity_threshold" is raised

  Scenario: repo without slash raises ValueError
    When Settings(repo="noslash").validate() is called
    Then ValueError with "owner/name" is raised

  Scenario: Negative max_dependency_prs raises ValueError
    When Settings(max_dependency_prs=-1).validate() is called
    Then ValueError is raised

  Scenario: env_float with non-numeric value raises ValueError
    When env_float("X", 0.5) is called with X="not-a-number"
    Then ValueError with "X" is raised
