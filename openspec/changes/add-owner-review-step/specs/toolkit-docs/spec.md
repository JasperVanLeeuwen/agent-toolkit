# Spec Delta

## ADDED Requirements

### Requirement: Workflow names the owner review
The README's Workflow table SHALL have an owner review step between the review and the merge,
naming the `workflow` fragment.

#### Scenario: Owner review step
- **WHEN** the Workflow section is read
- **THEN** its table has an "Owner review" row after "Review" and before "Merge"
