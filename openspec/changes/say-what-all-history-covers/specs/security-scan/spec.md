# Spec Delta

## MODIFIED Requirements

### Requirement: Limits and hidden findings are reported
The skill SHALL say what the suggested scans leave out, and what in a branch can hide a finding from them: ignore
files, scanner settings and markers in the code. The suggested secrets commands SHALL not honour markers.

#### Scenario: Marker in the code
- **WHEN** a branch adds a token with a `gitleaks:allow` marker on its line
- **THEN** the documented secrets commands still report it

#### Scenario: Dependency findings filtered by the branch
- **WHEN** a dependency scan exits 0 and says that it filtered a package out
- **THEN** the agent reports that, and compares the settings with the base branch

#### Scenario: Uncommitted file
- **WHEN** the person asks for a scan and a file is not committed
- **THEN** the agent scans that file as well, or reports that it was not scanned

#### Scenario: Older stash
- **WHEN** the person asks for a scan of all history and the repository has two stashes
- **THEN** the agent finds in the skill that only the newest one is scanned, and how to scan the other as well
