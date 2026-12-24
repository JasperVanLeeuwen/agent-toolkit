# ready-check Specification

## Purpose

Gives agents and people one command that establishes, the same way every time, the facts that must
hold before a change is reviewed, so that reviews start from evidence instead of a reading of rules.

## Requirements

### Requirement: One line per check and a verdict
The script SHALL first name the branch, the commit and the base it compares with, then print one
line per check starting with PASS, WARN, FAIL or SKIP, then a verdict line. The verdict SHALL be
"Ready" when no check failed and "Not ready" otherwise, with the number of failures and warnings.
A WARN or SKIP line SHALL say why.

#### Scenario: Everything passes
- **WHEN** the script runs on a branch where every check passes
- **THEN** each check has a PASS line and the last line starts with "Ready"

#### Scenario: Warnings only
- **WHEN** one check warns and none fails
- **THEN** the verdict is "Ready" with 1 warning, and the exit code is 0

### Requirement: Exit codes
The script SHALL exit 0 when no check failed, 1 when a check failed, 2 for a usage or configuration
error, and 3 when the environment cannot run it (no git, not a git repository, or a Python older
than 3.11).

#### Scenario: A check fails
- **WHEN** the working tree has an uncommitted file
- **THEN** the exit code is 1

#### Scenario: Not a repository
- **WHEN** the script runs outside a git repository
- **THEN** it says so and exits 3

### Requirement: Base branch
The script SHALL compare the branch with the base given by `--base`, else `base` in
`.agents/ready.json`, else the remote's default branch, else a local `main` or `master`. When none
exists it SHALL exit 2 and say how to name one.

#### Scenario: Base from the option
- **WHEN** the script runs with `--base develop` and the file names `main`
- **THEN** it compares with `develop`

#### Scenario: No base found
- **WHEN** the repository has no remote, `main` or `master`, and no base is given
- **THEN** it exits 2 and names `--base` and `.agents/ready.json`

### Requirement: Branch check
The branch check SHALL fail on the base branch itself. It SHALL warn on a detached HEAD, when the
branch has no commits beyond the base, and when the checkout is not a linked worktree.

#### Scenario: Work on the main branch
- **WHEN** the current branch is the base branch
- **THEN** the branch check fails

#### Scenario: Branch in the main checkout
- **WHEN** a feature branch is checked out in the main checkout
- **THEN** the branch check warns, because the repository's Conventions may allow it

### Requirement: Clean tree check
The clean tree check SHALL fail when there are staged, unstaged or untracked files that git does not
ignore, naming up to ten of them and how many more there are.

#### Scenario: Untracked file
- **WHEN** `notes.txt` is untracked and not ignored
- **THEN** the check fails and names `notes.txt`

### Requirement: Tasks check
For each unarchived OpenSpec change the branch touches, the tasks check SHALL fail when `tasks.md`
has a checkbox that is not ticked, naming the change, the count and the task numbers. It SHALL warn
when a touched change has no `tasks.md` or no checkboxes in it, and skip when the branch touches no
such change.

#### Scenario: Open task
- **WHEN** the branch touches change `add-refunds`, whose task 3.2 is not ticked
- **THEN** the check fails and names `add-refunds` and 3.2

#### Scenario: Another change is open
- **WHEN** a change the branch does not touch has open tasks
- **THEN** that change is not reported

### Requirement: Changelog check
The changelog check SHALL warn when the branch adds no line under `## Unreleased` in `CHANGELOG.md`,
since only a person or agent can tell whether users see the change. It SHALL skip when there is no
`CHANGELOG.md`.

#### Scenario: Line added to a released section only
- **WHEN** the branch adds a line under an older release and none under `## Unreleased`
- **THEN** the check warns

### Requirement: ADR check
The ADR check SHALL fail when two files in `docs/adr/` have the same number. It SHALL warn when the
branch deletes a record that was accepted at the base, or changes one outside its status, and SHALL
name changed records in which it finds no status. It SHALL skip when there is no `docs/adr/`.

#### Scenario: Two branches took the same number
- **WHEN** `docs/adr/` holds `0004-a.md` and `0004-b.md`
- **THEN** the check fails and names both

#### Scenario: Record superseded
- **WHEN** the branch changes only the Status section of an accepted record
- **THEN** the check passes

### Requirement: Secrets check
The secrets check SHALL fail when a line added by any commit on the branch holds a string shaped
like a known token or a private key, even if a later commit removed it. It SHALL name the file and
the kind of secret, and the line where it still exists or else the commit. It SHALL NOT print any
part of the matched string.

#### Scenario: Personal git settings
- **WHEN** the user's git settings or environment change how git shows differences
- **THEN** the same secret is found in the same file

#### Scenario: Secret removed again
- **WHEN** one commit adds a token to `config.py` and the next removes it
- **THEN** the check fails, naming `config.py` and the first commit, without the token

### Requirement: Known test tokens can be allowed
`.agents/ready.json` MAY list exact file paths under `allowSecretsIn`. The secrets check SHALL not
fail on those files, and its line SHALL say how many matches it left out and in which files.

#### Scenario: Fixture file
- **WHEN** `tests/test_mcp.py` is listed and the branch adds a token-shaped string to it
- **THEN** the check passes and its line names `tests/test_mcp.py`

### Requirement: Repository commands
The script SHALL run each command in `.agents/ready.json`, in order, from the repository's root,
without a shell and with no input. A command that exits non-zero, cannot start or passes its time
limit SHALL fail. The remaining commands SHALL still run. Each line SHALL give the exit code or
reason, and the time taken.

#### Scenario: Second command fails
- **WHEN** three commands are listed and the second exits 1
- **THEN** the first and third pass, the second fails, and the script exits 1

#### Scenario: Time limit
- **WHEN** a command runs past its `timeout`
- **THEN** it is stopped and its line says it timed out

#### Scenario: Planted program
- **WHEN** the current folder holds a program named `git` or like a listed command
- **THEN** it is not run in place of the one on PATH

#### Scenario: Shell characters
- **WHEN** an argument is `a; echo b`
- **THEN** the program receives exactly that text as one argument

### Requirement: Short command output
For a passing command the script SHALL print only its line. For a failing one it SHALL also print
the last 40 lines of its output and the path of a file, outside the repository, that holds all of it.

#### Scenario: Long failing output
- **WHEN** a failing command prints 500 lines
- **THEN** the last 40 are shown and the named file holds all 500

### Requirement: Missing configuration is said, not guessed
When `.agents/ready.json` is missing or lists no commands, the script SHALL warn that no commands
are configured and that the tests were not run. It SHALL NOT guess a command.

#### Scenario: No file
- **WHEN** a repository has no `.agents/ready.json`
- **THEN** the other checks run, and a WARN line says the tests were not run

### Requirement: Invalid configuration is refused
When `.agents/ready.json` is not valid JSON, has an unknown key or has a value of the wrong type,
the script SHALL exit 2 naming the file and the problem, and SHALL run no command.

#### Scenario: Command written as a string
- **WHEN** a command's `run` is `"npm test"` instead of a list
- **THEN** the script exits 2 and says `run` must be a list of strings

### Requirement: The script leaves the project alone
The script itself SHALL NOT change project files or git state, and SHALL NOT use the network. When a
listed command leaves the working tree different from before, the script SHALL warn.

#### Scenario: Command writes a file
- **WHEN** a listed command creates a file that git does not ignore
- **THEN** a WARN line names the file

### Requirement: Runs on every supported system
The script SHALL be one file using only the standard library, and SHALL run on Windows, macOS and
Linux. In a command, `{python}` as an argument SHALL stand for the Python running the script, and a
program name SHALL be found the way the system finds it, including `.cmd` programs on Windows.

#### Scenario: Same file on every system
- **WHEN** a command is `["{python}", "-m", "unittest"]`
- **THEN** it runs with the same Python as the script on each system
