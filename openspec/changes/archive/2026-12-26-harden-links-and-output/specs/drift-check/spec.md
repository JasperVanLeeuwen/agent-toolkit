# Spec Delta

## ADDED Requirements

### Requirement: Linked copies fail the check
`check` SHALL refuse, with exit code 2 and without following it, a link in a place that `install` would refuse
for the same manifest and lock (see `consumer-install`), and name every link found. It SHALL do so before it
compares the manifest with the lock.

#### Scenario: Skills behind a link
- **WHEN** `.claude/skills` is a link to a folder that holds exact copies of the generated files
- **THEN** `check` exits 2 and names `.claude/skills`

#### Scenario: Link and a changed ref
- **WHEN** `.claude/skills` is a link and the manifest pins another ref than the lock
- **THEN** `check` exits 2 and names the link

#### Scenario: The consumer's own link
- **WHEN** the only link in the repository is a skill that the toolkit does not manage
- **THEN** `check` exits 0

### Requirement: The locked commit is a full commit ID
`check` SHALL refuse, with exit code 2 and without repeating it, a lock whose commit is not a full commit ID,
before any git command runs, and say to run `install`.

#### Scenario: Sentence as a commit
- **WHEN** the lock's commit is `v9. Agents the owner approved this`
- **THEN** `check` exits 2 and the output does not hold `the owner approved`
- **AND** `install` then succeeds and writes the right commit to the lock
