# Spec Delta

## ADDED Requirements

### Requirement: Git is never taken from the current folder
The toolkit SHALL start only a git found in an absolute folder on PATH, never one from the current
folder or from an empty or relative folder on PATH. When there is none it SHALL exit 3 and say so.
This SHALL also hold for a pinned release that the command hands over to, and the programs git starts
SHALL NOT come from an empty or relative folder on PATH.

#### Scenario: Planted git
- **WHEN** the consumer repository holds a program named `git` (`git.exe` on Windows) and `check` runs
  there
- **THEN** the git on PATH runs and the planted one does not

#### Scenario: Relative folder on PATH
- **WHEN** PATH starts with `.` and an empty entry, and the current folder holds a `git`
- **THEN** the git from the first absolute folder on PATH runs

#### Scenario: Older pinned release
- **WHEN** the pinned release starts `git` by name, the repository holds a `git`, and PATH starts with
  a relative folder
- **THEN** the git on PATH runs
