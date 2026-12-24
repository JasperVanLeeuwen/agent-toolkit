# toolkit-source Specification

## Purpose

`install` and `check` read toolkit content from exactly the ref a consumer pins, fetched with
git into a per-user cache, so results do not depend on whichever toolkit copy happens to run.

## Requirements

### Requirement: Fetch the pinned ref into a cache
The toolkit SHALL fetch the manifest's `source` with git into a cache folder outside the
consumer's working tree and resolve `ref` to a commit. A ref that is a tag or a full commit ID
already in the cache SHALL be used without network access; any other ref SHALL be fetched again.

#### Scenario: Cached tag works offline
- **WHEN** a tag was fetched once and the source is no longer reachable
- **THEN** `install` and `check` still succeed using the cached copy

#### Scenario: Unknown ref
- **WHEN** the ref does not exist in the source
- **THEN** the command exits 3 saying the ref was not found in the source

#### Scenario: Nothing is written into the consumer's working tree
- **WHEN** a ref is fetched
- **THEN** no git data or toolkit checkout appears inside the consumer repo

### Requirement: Cache location
The cache SHALL be `--cache-dir` when given, else `AGENT_TOOLKIT_CACHE`, else
`%LOCALAPPDATA%\agent-toolkit` on Windows, `~/Library/Caches/agent-toolkit` on macOS and
`$XDG_CACHE_HOME/agent-toolkit` (default `~/.cache/agent-toolkit`) elsewhere.

#### Scenario: Environment override
- **WHEN** `AGENT_TOOLKIT_CACHE` is set
- **THEN** fetched sources and snapshots are stored under that folder

### Requirement: Content snapshot with stable line endings
Each resolved commit SHALL be stored as a snapshot folder named by the commit, created
atomically, and read with text line endings normalized to LF, so every platform generates the
same bytes.

#### Scenario: Windows checkout settings
- **WHEN** the user's git has `core.autocrlf=true`
- **THEN** generated files are the same bytes as on Linux

### Requirement: Hand over to the pinned version
When the snapshot contains the launcher `agent-toolkit.py` and the running code is not that
snapshot, the command SHALL re-run itself with the snapshot's launcher, the same arguments and
the current Python, pass through its output and exit code, and not hand over a second time.

#### Scenario: Older code runs a newer pin
- **WHEN** the running toolkit is a different version from the pinned ref
- **THEN** the pinned ref's own code performs the install, and the output says which ref it used

### Requirement: Git calls ignore an inherited repository
The toolkit's git calls SHALL NOT be steered by environment variables that point git at a
repository (such as `GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE` and `GIT_COMMON_DIR`), so a
command started from a git hook works on the cache and the folders it names, never on the
repository that ran the hook.

#### Scenario: Run from a hook in a linked worktree
- **WHEN** `check` runs with `GIT_DIR` set to the consumer's worktree git folder
- **THEN** it fetches and resolves refs in the toolkit cache and leaves the consumer's refs
  unchanged

### Requirement: Source is never passed to git as an option
The toolkit SHALL refuse a source that starts with `-` before it calls git, whatever the source
came from (manifest, `vendor.json` or the command line). It SHALL put `--` before the source in every git
command that takes it as a positional argument.

#### Scenario: Option-like source from any caller
- **WHEN** the toolkit is asked to fetch from `--upload-pack=touch x://host/repo`
- **THEN** it fails with a usage error naming the source, and no git command receives it
