# consumer-manifest Specification

## Purpose

A consumer repo states what it takes from the toolkit in a committed manifest, and the toolkit
records what it generated in a committed lock, so upgrades and drift are reviewable in git.

## Requirements

### Requirement: Manifest fields
The manifest SHALL be a JSON object at `.agents/toolkit.json` (or `--manifest PATH`) with a
non-empty string `source` (a git URL or local path) and `ref`, a non-empty `targets` list drawn
from `agents` and `claude`, and optional `instructions`, `skills`, `roles` and `mcp` lists of
names. Unknown keys, wrong types and duplicate names SHALL be usage errors naming the key.

#### Scenario: Unknown target
- **WHEN** the manifest has `"targets": ["agents", "cursor"]`
- **THEN** `install` exits 2 saying `cursor` is not a supported target and listing the supported ones

#### Scenario: Missing manifest
- **WHEN** `install` runs in a repo without `.agents/toolkit.json`
- **THEN** it exits 2 saying the manifest is missing and where it is expected

#### Scenario: Unknown key
- **WHEN** the manifest has a key `skils`
- **THEN** `install` exits 2 naming the unknown key `skils`

### Requirement: Lock contents
`install` SHALL write `.agents/toolkit.lock.json` with the source, ref, resolved commit, the
effective selections, the SHA-256 of every file it generated (keyed by repo-relative `/` path),
of the managed `AGENTS.md` block, and, when it owns any, of each MCP entry it wrote to `.mcp.json`
(keyed by server name). It SHALL list no other files or servers, and SHALL be written with sorted
keys so that an unchanged install leaves it byte-for-byte unchanged.

#### Scenario: Lock lists only generated files
- **WHEN** a consumer repo with OpenSpec skills runs `install`
- **THEN** no path under an OpenSpec skill folder, and no `.openspec-target` file, appears in the lock

#### Scenario: Line endings do not change hashes
- **WHEN** a generated text file is checked out with CRLF line endings
- **THEN** its hash equals the hash of the same file with LF line endings

#### Scenario: No MCP servers
- **WHEN** the manifest selects no MCP servers
- **THEN** the lock has no `mcpServers` key

#### Scenario: Consumer servers are not locked
- **WHEN** `.mcp.json` also holds a server the consumer added
- **THEN** that server's name does not appear in the lock

### Requirement: Selected items and MCP servers exist in the pinned toolkit
Every selected instruction, skill, role and MCP server SHALL exist in the toolkit at the pinned
ref; the `core` instruction fragment SHALL always be included, first, whether or not it is
listed. A selected skill whose name starts with `openspec` SHALL be refused. Selecting any MCP
server SHALL require the `claude` target.

#### Scenario: Unknown skill
- **WHEN** the manifest selects skill `nope` and the toolkit has no `skills/nope/`
- **THEN** `install` exits 2 saying the toolkit at that ref has no skill `nope`

#### Scenario: OpenSpec skill selected
- **WHEN** the manifest selects skill `openspec-propose`
- **THEN** `install` exits 2 saying OpenSpec skills come from `openspec update`, not the toolkit

#### Scenario: Unknown MCP server
- **WHEN** the manifest selects MCP server `nope` and the toolkit's `mcp/servers.json` has no `nope`
- **THEN** `install` exits 2 saying the toolkit at that ref has no MCP server `nope`

#### Scenario: MCP without the claude target
- **WHEN** the manifest selects an MCP server and its targets are only `agents`
- **THEN** `install` exits 2 saying MCP servers are written to `.mcp.json` for the `claude` target

### Requirement: Source never looks like an option
The manifest's `source` SHALL NOT start with `-`. A manifest whose source does SHALL be a usage
error that names `source`, raised before any git command runs.

#### Scenario: Option-like source
- **WHEN** the manifest has `"source": "--upload-pack=touch x://host/repo"`
- **THEN** `install` exits 2 saying `source` must not start with `-`, and runs no git command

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
