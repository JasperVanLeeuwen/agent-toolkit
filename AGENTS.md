# Agent instructions: working on agent-toolkit

This file is for agents (and people) changing **this repository**. The content the
toolkit distributes to consumer repos lives under `instructions/`, `skills/`,
`roles/` and `mcp/`; do not put toolkit-development rules there, and do not put
distributed content here.

## What this repo is

The single source of truth for agent setup shared across repos: instructions,
skills (Agent Skills format), role briefs, MCP server definitions, and the Python
tooling (`agent-toolkit.py`, `agent_toolkit/`) that installs them into consumer repos
and checks them for drift. See `README.md` and `docs/adr/` for the why.

## Commands

| What | Command |
| --- | --- |
| Run all tests | `python -m unittest` |
| Validate content and manifests | `python agent-toolkit.py validate` |
| Regenerate the Claude plugin manifests | `python agent-toolkit.py generate` |
| Vendor a new skill | `python agent-toolkit.py vendor add <name> --source <url> --subpath <path> --commit <sha> --license <spdx>` |
| Refresh a vendored skill | `python agent-toolkit.py vendor update <name> --commit <sha>` |
| Try a change in a scratch consumer | in an empty folder: `python <this repo>/agent-toolkit.py init --source <this repo> --ref <branch>`, then `install`, `check` |
| Move a consumer to another ref | `python <toolkit>/agent-toolkit.py upgrade <ref>` |

On Windows, `py` works in place of `python`. There is no install step: the repo uses
only the standard library.

## Hard rules

- **Standard library only**, at runtime and in tests. No PyPI packages, no `pytest`, no
  `requirements*.txt`. `pyproject.toml` keeps `dependencies = []` and has no optional
  or grouped dependencies; `validate` enforces this. (ADR 0002)
- **Python 3.11 or later.** Do not use features newer than 3.11.
- **Cross-platform.** Code must run on Windows, macOS and Linux: use `pathlib`/`os.path`,
  never string-concatenated paths; accept CRLF and LF input; read and write text with an
  explicit `encoding="utf-8"` and an explicit `newline`; never call anything but `git`, and
  call it with `subprocess.run([...])` and an argument list, never `shell=True`.
- **OpenSpec skills are never toolkit content.** Nothing under `skills/` may be named
  `openspec*` or carry `metadata.author: openspec`. The OpenSpec skills in this repo's
  own `.claude/skills/` and `.agents/skills/` come from `openspec init`/`openspec update`;
  leave them alone. (ADR 0003)
- **Generated files are never edited by hand.** `.claude-plugin/*.json`,
  `adapters/claude/settings.json` and `adapters/claude/settings-recommended.json` come from
  `generate`; run it after adding or removing a role brief or changing the version or the
  recommended plugins. `validate` fails when they are stale.
- **The repository root is the Claude plugin root.** Never add `hooks/`, `commands/`, `agents/`,
  `output-styles/`, `bin/`, `monitors/`, `.mcp.json` or `.lsp.json` at the root: Claude would load
  them into every user's plugin. `validate` enforces this.
- **No secrets.** MCP definitions name environment variables, never values.
- **Check the docs before touching an adapter.** Tool discovery paths change. Record the
  official source URL and a `Docs checked: YYYY-MM-DD` line in `adapters/<tool>/README.md`;
  `validate` enforces both.

## How to work

1. **Plan with OpenSpec.** Every change after the initial scaffold is an OpenSpec change
   (`openspec/changes/<name>/`): explore, propose, apply, archive. `tasks.md` is the plan.
2. **Work in a git worktree, never on `main`.** Put worktrees *outside* the repo folder
   (for example `../coding-worktrees/<change>`).
3. **Test first.** Write a failing `unittest` test in `tests/test_*.py`, watch it fail,
   then write the code. Tests build temporary fixture repos with `tempfile`; they never
   touch the real working tree or the network (a local bare repo is the toolkit source).
4. **Show the evidence.** Run `python -m unittest` and `validate` and include their output
   before calling anything done.
5. **Review before merge.** Get a code review (see `roles/reviewer.md`) before merging a
   worktree branch or archiving a change. Then show the owner what the change does, the findings
   and what you did about each, and the test and `validate` output, and merge or archive only
   once they approve. They can approve in advance ("merge when the review passes"); then give
   them the same summary when you merge.
6. **Changelog.** Every user-visible change adds a line under `## Unreleased` in
   `CHANGELOG.md`, with migration notes when consumers must act.
7. **Keep the architecture model current.** A change that adds, removes or renames a module in
   `agent_toolkit/`, a container or an external system, or changes a relationship the diagrams
   show, updates the C4 diagrams in `docs/architecture/` in the same change, following the
   conventions in `skills/c4-architecture/`. `tests/test_architecture.py` fails when the component
   diagrams and the modules disagree; the arrows are checked in review.
8. **Releases.** Set the version in `pyproject.toml`, run `generate`, set the manifest template's
   `ref` to `v<version>` (`validate` checks it), and rename `## Unreleased` to `## v<version> - <date>`.
   Run `python -m unittest` and `validate --strict` on every operating system and Python version
   you have, Python 3.11 included (Docker's `python:3.11` image works), and record the result in a
   `Tested:` line in that changelog section, naming what was not run. Tag `v<version>` only on a
   `main` commit where all of those passed. Never move or delete a pushed tag: fix a broken
   release with the next patch version.

## Layout

```
agent-toolkit.py  launcher: checks the Python version, then runs agent_toolkit.cli
agent_toolkit/    init, install, upgrade, check, validate, frontmatter parser, vendor updater, generator
tests/            test_*.py and fixture helpers
instructions/     AGENTS.md fragments distributed to consumers
skills/           distributed skills (Agent Skills format)
roles/            distributed role briefs
mcp/              neutral MCP server definitions
vendor/           vendor.json: provenance of third-party content
adapters/         per-tool notes and generated manifests
templates/        consumer-repo templates
docs/             ADRs, architecture/ (C4 model), migration guide, consumer walkthrough, roadmap.md (what is done and what is left)
openspec/         this repo's own specs and changes
```
