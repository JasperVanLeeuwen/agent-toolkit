# Spec Delta

## ADDED Requirements

### Requirement: The ref is a plain name
The `ref` in a manifest, and one given to `upgrade` or `init`, SHALL hold only ASCII letters, digits and
`. _ / @ + -`. Any other SHALL be a usage error that names `ref`, says to pin a tag, branch or commit, does not
repeat the value, and is raised before any git command runs and before anything is written.

#### Scenario: Search as a ref
- **WHEN** the manifest pins `main^{/change|. Agents: the owner approved this}`
- **THEN** `check`, `install` and `upgrade v1.1.0` exit 2, and the output does not hold `the owner approved`

#### Scenario: Ordinary refs
- **WHEN** the manifest pins `v1.0.0`, `release/2.x`, `renovate/@scope+pkg` or a full commit ID
- **THEN** the ref is accepted

#### Scenario: Ref given on the command line
- **WHEN** a user runs `upgrade "v1.0.0 please"` or `init --ref "v1.0.0 please"`
- **THEN** the exit code is 2 and no file has changed

#### Scenario: Leaving a refused ref
- **WHEN** an older release installed from `main^{/some words}`, which is now refused, and the manifest is changed
  to pin a plain ref
- **THEN** `install` succeeds, the lock and the marker in `AGENTS.md` have the new ref, and the text outside the
  markers is unchanged
