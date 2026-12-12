## ADDED Requirements

### Requirement: Evidence for delegated work

Intention dispatchers SHALL put relevant evidence requirements in the assignment
and verify them before accepting the work. They SHALL record reviewed outcomes
by model and effort separately from passive routing health.

#### Scenario: Critical regression test
- GIVEN a critical test passes on the intended behavior
- WHEN a controlled defect leaves it green or fails for an unrelated reason
- THEN the dispatcher requires a stronger test before acceptance

#### Scenario: Architectural inventory
- GIVEN an inventory claims completeness
- WHEN independent source tracing reveals a missing consumer or a different matching rule
- THEN the dispatcher requires a corrected inventory and source citations

#### Scenario: Revised assignment
- GIVEN an initial submission needs correction and its revision succeeds
- WHEN the local report groups assignments by model and effort
- THEN it counts one reviewed assignment, zero first-pass accepts and one revision
