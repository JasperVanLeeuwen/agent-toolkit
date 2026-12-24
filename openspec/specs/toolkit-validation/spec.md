# toolkit-validation Specification

## Purpose

`validate` checks the toolkit repository's own content and code against the Agent Skills
specification and the toolkit's hard rules, so that a broken skill or a forbidden dependency
fails CI before any consumer installs it.

## Requirements

### Requirement: Reporting and exit codes
`validate` SHALL check the toolkit tree at `--root` (default: the current folder), print every
problem as `<path>[:<line>]: error|warning: <message>` with paths relative to the root using `/`,
and exit 1 if there is any error, or any warning under `--strict`; otherwise it SHALL print a
one-line summary and exit 0.

#### Scenario: Clean tree
- **WHEN** `validate` runs on a tree with no problems
- **THEN** it prints a summary with the number of skills and roles checked and exits 0

#### Scenario: Warnings only
- **WHEN** the only problems are warnings
- **THEN** they are printed and the exit code is 0, or 1 with `--strict`

#### Scenario: Not a toolkit tree
- **WHEN** the root has no `pyproject.toml` naming the project `agent-toolkit`
- **THEN** `validate` reports that the folder is not the toolkit repository and exits 2

### Requirement: Skill frontmatter follows the Agent Skills specification
Each folder in `skills/` SHALL contain a `SKILL.md` whose frontmatter parses and has a `name` of
1-64 lowercase letters, digits and single hyphens, not starting or ending with a hyphen, equal to
the folder name, and a `description` string of 1-1024 characters. Optional `license` and
`allowed-tools` SHALL be strings, `compatibility` a string of at most 500 characters, and
`metadata` a map from strings to strings.

#### Scenario: Name does not match folder
- **WHEN** `skills/pdf-tools/SKILL.md` has `name: pdf`
- **THEN** `validate` reports an error that the name must equal the folder name `pdf-tools`

#### Scenario: Invalid name
- **WHEN** a skill's name is `PDF--tools`
- **THEN** `validate` reports an error naming the naming rule

#### Scenario: Unparseable frontmatter
- **WHEN** a `SKILL.md` frontmatter uses an anchor
- **THEN** `validate` reports the parser's error with its line number

#### Scenario: Folder without SKILL.md
- **WHEN** a folder in `skills/` has no `SKILL.md`
- **THEN** `validate` reports an error for that folder

### Requirement: Description quality warnings
`validate` SHALL warn when a skill or role description is shorter than 40 characters, when it does
not contain the word "when", when frontmatter has a field outside the Agent Skills specification,
and when a `SKILL.md` is longer than 500 lines.

#### Scenario: Short description
- **WHEN** a skill's description is `Helps with PDFs.`
- **THEN** `validate` warns that the description is too short and does not say when to use the skill

#### Scenario: Unknown field
- **WHEN** a skill's frontmatter has `disable-model-invocation: true`
- **THEN** `validate` warns that the field is not part of the Agent Skills specification

### Requirement: No OpenSpec skills in the toolkit
`validate` SHALL report an error for any skill in `skills/` whose folder or `name` starts with
`openspec`, or whose frontmatter has `metadata.author: openspec`.

#### Scenario: OpenSpec skill copied in
- **WHEN** `skills/openspec-propose/` exists
- **THEN** `validate` reports an error that OpenSpec skills are managed by `openspec update` and must
  not be in the toolkit

#### Scenario: Renamed OpenSpec skill
- **WHEN** a skill named `propose-change` has `metadata.author: openspec`
- **THEN** `validate` reports the same error

### Requirement: Role briefs
Each `roles/*.md` file SHALL have frontmatter with a `name` that follows the skill naming rule and
equals the file name without `.md`, and a `description` of 1-1024 characters.

#### Scenario: Role without frontmatter
- **WHEN** `roles/reviewer.md` has no frontmatter
- **THEN** `validate` reports an error that role briefs need `name` and `description`

### Requirement: Links stay valid where content is installed
Relative markdown links in a skill SHALL resolve to an existing file or folder inside that skill's
folder. Instruction fragments (`instructions/*.md`) and role briefs SHALL contain no relative links.
Links inside code spans and fenced code blocks, absolute URLs and same-file anchors are ignored.

#### Scenario: Broken link in a skill
- **WHEN** `SKILL.md` links to `references/missing.md` that does not exist
- **THEN** `validate` reports an error with the file and line of the link

#### Scenario: Link escaping the skill
- **WHEN** a skill links to `../other-skill/SKILL.md`
- **THEN** `validate` reports an error that links must stay inside the skill, because skills are
  installed one folder at a time

#### Scenario: Relative link in an instruction fragment
- **WHEN** `instructions/git.md` links to `docs/branches.md`
- **THEN** `validate` reports an error that fragments are merged into a consumer's `AGENTS.md`, so
  relative links would point into the consumer repo

### Requirement: Standard library only
`validate` SHALL report an error when `pyproject.toml` declares any entry in
`project.dependencies`, any `project.optional-dependencies` or a `dependency-groups` table; when
`requirements*.txt`, `Pipfile`, `Pipfile.lock`, `poetry.lock` or `uv.lock` exists at the root;
and when a Python file in the repository imports a top-level module that is neither in the
standard library nor `agent_toolkit` or `tests`.

#### Scenario: Third-party import
- **WHEN** `agent_toolkit/install.py` contains `import yaml`
- **THEN** `validate` reports an error naming the file, line and module

#### Scenario: Declared dependency
- **WHEN** `pyproject.toml` has `dependencies = ["requests"]`
- **THEN** `validate` reports an error that the toolkit must use only the standard library

### Requirement: Vendored content provenance
When `vendor/vendor.json` exists, each entry in its `vendored` list SHALL have non-empty string
fields `name`, `path`, `source`, `commit` (7 to 40 hex characters) and `license`, a
`localChanges` list of strings, a `files` object mapping each file's path to `sha256:` and 64
lowercase hex characters, and, when present, a `recordedLocalChanges` list of strings; its `path`
SHALL exist inside the repository.

#### Scenario: Missing license
- **WHEN** a vendored entry has no `license`
- **THEN** `validate` reports an error naming the entry and the missing field

#### Scenario: Path missing
- **WHEN** a vendored entry's `path` does not exist
- **THEN** `validate` reports an error naming the entry and the path

#### Scenario: No recorded hashes
- **WHEN** a vendored entry has no `files`
- **THEN** `validate` reports an error naming the entry and saying to run `vendor update <name> --commit <commit>`, or `vendor record <name>` when `localChanges` is not empty

### Requirement: Vendored content carries its license
For each entry in `vendor/vendor.json` whose `path` exists, `validate` SHALL report an error when
the folder (or file's folder) has no license file named `LICENSE`, `LICENCE` or `COPYING`, with or
without an extension, in any letter case.

#### Scenario: License file missing
- **WHEN** a vendored skill folder has no license file
- **THEN** `validate` reports an error naming the entry and suggesting `vendor update` to restore it

### Requirement: Core fragment exists
When `instructions/` holds any fragment, `validate` SHALL report an error if
`instructions/core.md` does not exist, because `install` always includes it.

#### Scenario: Core missing
- **WHEN** `instructions/` has `workflow.md` but no `core.md`
- **THEN** `validate` reports an error that `instructions/core.md` is required

### Requirement: Consumer templates work
When `templates/consumer/AGENTS.md` exists, `validate` SHALL report an error unless it holds
exactly one `<!-- agent-toolkit:begin -->` line followed by one `<!-- agent-toolkit:end -->`
line. When `templates/consumer/toolkit.json` exists, `validate` SHALL report an error unless it
loads as a consumer manifest and every instruction, skill and role it selects exists in the tree.

#### Scenario: Template without markers
- **WHEN** the `AGENTS.md` template has no markers
- **THEN** `validate` reports an error naming the template

#### Scenario: Manifest template selects a missing skill
- **WHEN** the manifest template selects a skill that `skills/` does not have
- **THEN** `validate` reports an error naming the template and the skill

### Requirement: Generated Claude files are current
When `pyproject.toml` has `[tool.agent-toolkit.claude]` or `.claude-plugin/` exists, `validate`
SHALL report an error for each of `.claude-plugin/marketplace.json`, `.claude-plugin/plugin.json`,
`adapters/claude/settings.json` and, when there are recommended plugins,
`adapters/claude/settings-recommended.json` that is missing or differs from what `generate` would
write, and say to run `generate`. Line endings SHALL NOT count as a difference.

#### Scenario: Stale plugin manifest
- **WHEN** a role brief was added but `generate` was not run
- **THEN** `validate` reports `.claude-plugin/plugin.json` as out of date and says to run `generate`

#### Scenario: Missing recommended-only snippet
- **WHEN** `recommended-plugins` has entries and `adapters/claude/settings-recommended.json` is missing
- **THEN** `validate` reports it and says to run `generate`

### Requirement: Paths reserved by the plugin root
Because the plugin root is the repository root, `validate` SHALL report an error when the root
holds `hooks/`, `commands/`, `agents/`, `output-styles/`, `bin/`, `monitors/`, `.mcp.json` or
`.lsp.json`, which Claude Code would load into the plugin.

#### Scenario: Root MCP file
- **WHEN** the toolkit root has a `.mcp.json`
- **THEN** `validate` reports that every plugin user would get those MCP servers

### Requirement: Adapter notes are dated
`validate` SHALL report an error for each `adapters/<tool>/README.md` that lacks a
`Docs checked: YYYY-MM-DD` line with a valid date or has no `https://` link, and for each folder in
`adapters/` without a `README.md`.

#### Scenario: Missing date
- **WHEN** `adapters/cursor/README.md` has no `Docs checked:` line
- **THEN** `validate` reports an error naming the file

### Requirement: MCP definitions name variables, never values
When `mcp/servers.json` exists, `validate` SHALL report an error for each rule of the
`mcp-servers` format it breaks, and for any string in it that looks like a secret: a known token
prefix (such as `ghp_`, `github_pat_`, `sk-`, `xoxb-`, `AKIA`) or a private-key header.

#### Scenario: Token in an argument
- **WHEN** an argument is `--token=ghp_abc123def456`
- **THEN** `validate` reports an error naming the server and saying to use an environment variable

#### Scenario: Manifest template selects a missing server
- **WHEN** the manifest template selects an MCP server that `mcp/servers.json` does not define
- **THEN** `validate` reports an error naming the template and the server

### Requirement: Manifest template pins the current release
When `templates/consumer/toolkit.json` exists, `validate` SHALL report an error unless its `ref`
is `v<project.version>`, using the version in `pyproject.toml`. A release then always ships a
template, and so an `init`, that pins that same release.

#### Scenario: Template pins an older release
- **WHEN** `pyproject.toml` says `0.2.0` and the manifest template has `"ref": "v0.1.0"`
- **THEN** `validate` reports an error naming the template, its ref and `v0.2.0`

#### Scenario: Template matches
- **WHEN** `pyproject.toml` says `0.1.0` and the manifest template has `"ref": "v0.1.0"`
- **THEN** `validate` reports no error for the template's ref

### Requirement: Leftover recommended-only snippet is reported
When there are no recommended plugins and `adapters/claude/settings-recommended.json` exists,
`validate` SHALL report an error that says the file is no longer generated and to delete it.

#### Scenario: Leftover recommended-only snippet
- **WHEN** `recommended-plugins` is empty and `adapters/claude/settings-recommended.json` exists
- **THEN** `validate` reports that it is no longer generated and says to delete it

### Requirement: Vendored files match their recorded hashes
For each entry whose `path` exists and whose `files` is well formed, `validate` SHALL report an
error naming every file in the path that was changed, added or removed compared with `files`,
hashing text with LF line endings so a CRLF checkout is not a change.

#### Scenario: Unrecorded edit
- **WHEN** a vendored file was edited and `localChanges` is empty
- **THEN** `validate` reports an error naming the file and pointing at `vendor update` and `vendor record`

#### Scenario: Edit after a recorded change
- **WHEN** `localChanges` lists a change that `vendor record` recorded, and another file is then edited
- **THEN** `validate` reports an error naming the newly edited file

#### Scenario: CRLF checkout
- **WHEN** the vendored text files are checked out with CRLF line endings and are otherwise unchanged
- **THEN** `validate` reports no error for them
