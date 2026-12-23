# Roadmap to v0.1.0

What is left before the first release, and the known gaps. Each numbered item below becomes one
OpenSpec change in its own worktree (see `AGENTS.md`). Update this file when a change is merged.

Last updated: 2026-12-23.

## Done

| Change | What it delivered |
| --- | --- |
| `add-cli-and-frontmatter` | Launcher with the Python 3.11 check, CLI dispatch, exit codes 0/1/2/3, YAML-subset frontmatter parser |
| `add-validate` | `validate [--strict]`: Agent Skills rules, no OpenSpec skills, role briefs, links, standard library only, vendor provenance |
| `add-install-and-check` | `install` and `check` for consumer repos: manifest and lock, git cache, generated-file markers, managed `AGENTS.md` block, `CLAUDE.md` import, OpenSpec content left alone, handover to the pinned version |
| `add-seed-content` | `vendor add` / `vendor update`; the `core`, `workflow`, `testing`, `git`, `architecture-docs` and `openspec` fragments; the `reviewer` role; vendored `c4-architecture` (MIT, license included); consumer templates; validate checks for licenses, `core.md` and templates |
| `add-claude-adapter` | `generate` for the Claude marketplace, plugin manifest and settings snippet (pinned to the release tag); `validate` checks for stale manifests, plugin-root paths and dated adapter notes; notes for Claude (with Superpowers) and `.agents`, and stubs for Codex, Cursor, Copilot and Gemini |
| `add-mcp` | Neutral MCP definitions in `mcp/servers.json` (variables named, never values; `validate` refuses token-like strings); `install` merges selected servers into `.mcp.json`, owning only its own entries; `check` verifies them |
| `prepare-v0-1-0` | `init` and `upgrade`; the consumer CI template; toolkit CI on three systems and two Pythons; `validate` checks the template pins this release; ADRs 0001-0003; README; version 0.1.0 and the changelog entry |
| `add-superpowers-guidance` (in review) | Opt-in `superpowers` fragment: which Superpowers skill for each workflow step, and how the skills fit OpenSpec; `generate` adds pinned `recommended-plugins` to the Claude settings snippet (Superpowers `v7.1.0` from `obra/superpowers`); Superpowers recommended in the Claude notes and noted in the stubs |

## Still to do

### 1. Publish v0.1.0

- With the owner's approval: push `main`, watch the first CI
  run (the first run on macOS and on Python 3.11 under Windows), and tag `v0.1.0` only when every
  job passes. Release tags are never moved; a broken release is fixed by `v0.1.1`.

### 2. Pilot migration (`add-migration-guide`), after v0.1.0 is tagged

- `docs/migrating.md`: how to move a repo from hand-written `CLAUDE.md` rules and hand copies of
  skills to an installed toolkit.
- A ready-to-paste migration prompt for the pilot web app. That repo has:
  - all its instructions in `CLAUDE.md`, Superpowers rules included;
  - hand copies of `c4-architecture` in both skill folders;
  - OpenSpec skills plus `.openspec-target`;
  - its own rule that the migration is an OpenSpec change in a worktree there.
- This repository's sessions never edit the pilot repo: the prompt is run there.

## Known gaps

- **Not yet tested on macOS**, and not on Python 3.11 on Windows (only 3.13 and 3.14 there).
  Linux was tested in Docker on 3.11 and 3.14. The CI workflow covers all of these from its first
  run.
- **Nothing is pushed yet.** The source URL and the `v0.1.0` ref in
  `templates/consumer/toolkit.json` do not resolve until item 1 pushes and tags.
- **The consumer CI template has not run on GitHub Actions yet.** Tests check its text only (the
  code may call nothing but git). Its shell steps were run by hand in Docker against a local
  toolkit: clean, `check` passes; after a hand edit, it fails. Its first real run is in the pilot
  migration.
- **Edits to vendored files are not detected** unless `localChanges` records them.
  `vendor update` to the recorded commit shows such edits and undoes them; `validate` cannot see
  them. Possible fix: store a hash per vendored file.
- **Cursor is unverified.** Its docs URLs redirected to another domain on 2026-12-23; see
  `adapters/cursor/README.md`.
- **Gemini CLI may be gone.** Its docs say it was replaced by Antigravity CLI; see
  `adapters/gemini/README.md`.
- **No plugin icon.** `claude plugin validate .` warns that the plugin has no icon; it matters only
  if the plugin is submitted to the plugin directory.
- **Cosmetic:** the `CLAUDE.md` usage error during `install` prints a redundant
  "Run `agent-toolkit --help` for usage." line.