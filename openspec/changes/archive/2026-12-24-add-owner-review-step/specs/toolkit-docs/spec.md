# Spec Delta

## ADDED Requirements

### Requirement: Workflow names the owner review
The README's Workflow table SHALL have an owner review step between the review and the merge,
naming the `workflow` fragment.

#### Scenario: Owner review step
- **WHEN** the Workflow section is read
- **THEN** its table has an "Owner review" row after "Review" and before "Merge"

### Requirement: Workflow says what the owner does
The README's Workflow section SHALL have a "What you do" part that lists what is left to the
person who owns the work: once per repository, once per clone, and for each piece of work (ask,
answer questions, approve the plan, answer prompts, the owner review, pushing), and the occasional
`check` failure and upgrade. It SHALL say that the owner review's approval is the request to merge.

#### Scenario: Owner's part
- **WHEN** the Workflow section is read
- **THEN** it says when the owner approves the plan and the finished work, and that approving in advance ("merge when the review passes") skips the wait
