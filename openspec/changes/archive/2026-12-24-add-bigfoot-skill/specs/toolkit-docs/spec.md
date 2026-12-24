# Spec Delta

## ADDED Requirements

### Requirement: Docs cover bigfoot
The README's "What you do" part and `docs/using-the-toolkit.md` SHALL say how to start bigfoot, that it
asks one round of questions, what still waits for the owner, and that it stops before the merge. They
SHALL say that only an instruction, not a technical lock, keeps an agent from starting it unasked. The
walkthrough SHALL advise against turning permission prompts off for a run.

#### Scenario: Handing over a piece of work
- **WHEN** an owner reads the walkthrough
- **THEN** it shows an example request, such as "bigfoot: add CSV export to the reports page", and what they get back
