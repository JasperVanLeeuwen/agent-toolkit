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
| `add-claude-adapter` (in review) | `generate` for the Claude marketplace, plugin manifest and settings snippet (pinned to the release tag); `validate` checks for stale manifests, plugin-root paths and dated adapter notes; notes for Claude (with Superpowers) and `.agents`, and stubs for Codex, Cursor, Copilot and Gemini |

## Still to do

### 1. Finish `add-claude-adapter`

- Independent code review, then merge, archive and sync its specs (`claude-plugin`,
  `adapter-notes`, and the additions to `toolkit-validation`).

### 2. MCP servers (`add-mcp`)

Split out of the Claude adapter change because it needs its own format and install rules.

- A neutral `mcp/servers.json` format: stdio (`command`, `args`) and HTTP (`url`, headers) servers,
  with environment variables named, never their values. `validate` rejects anything that looks
  like a literal secret.
- `install` merges the selected servers into the consumer's `.mcp.json` (`mcpServers`, `${VAR}`
  references). It owns only the servers it wrote, recorded in the lock, and never touches the
  consumer's own servers. `check` verifies the toolkit's servers. Lift the "`mcp` must be empty"
  rule in the manifest loader.
- `.mcp.json` is also read by Copilot in VS Code; Codex (`config.toml`) and Gemini CLI
  (`settings.json`) use other files. Their notes are in `adapters/`.
- The toolkit repository itself must never have a root `.mcp.json`, because it would load into
  the Claude plugin (`validate` already enforces this).

### 3. Release preparation (`prepare-v0.1.0`)

- ADRs in `docs/adr/`:
  - 0001: neutral core with thin adapters. Alternatives: Claude plugins only, per-repo copies,
    git submodules.
  - 0002: Python standard library only. Alternatives: shell scripts, Node.js, Python with PyPI
    packages.
  - 0003: OpenSpec skills stay out of the toolkit.
- `README.md` with these sections in this order: principle, layout, adoption, upgrading, adding
  a skill, vendoring a skill, adding an adapter.
- `init` (write a starting `.agents/toolkit.json` from `templates/consumer/toolkit.json`) and
  `upgrade` (move the pinned ref and reinstall as one reviewable change).
- A consumer CI template in `templates/consumer/ci/` that runs `check`.
- `.github/workflows/ci.yml`: Windows, macOS and Linux; Python 3.11 and the latest version; runs
  `python -m unittest` and `validate --strict`; no install step.
- Run `generate` after the version bump and `claude plugin validate .` (by hand), and add the
  plugin install line to the README.
- Set `pyproject.toml` to version `0.1.0`, add the CHANGELOG v0.1.0 entry, push to GitHub, and tag
  `v0.1.0`. Release tags are never moved.

### 4. Pilot migration (`add-migration-guide`), after v0.1.0 is tagged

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
  Linux was tested in Docker on 3.11 and 3.14. The CI workflow in item 3 will cover all of these.
- **Nothing is pushed yet.** None of this work is on GitHub, so the source URL and the `v0.1.0`
  ref in `templates/consumer/toolkit.json` do not resolve until item 3 pushes and tags.
- **Edits to vendored files are not detected** unless `localChanges` records them.
  `vendor update` to the recorded commit shows such edits and undoes them; `validate` cannot see
  them. Possible fix: store a hash per vendored file.
- **Cursor is unverified.** Its docs URLs redirected to another domain on 2026-12-23; see
  `adapters/cursor/README.md`.
- **Gemini CLI may be gone.** Its docs say it was replaced by Antigravity CLI; see
  `adapters/gemini/README.md`.
- **Cosmetic:** the `CLAUDE.md` usage error during `install` prints a redundant
  "Run `agent-toolkit --help` for usage." line.
