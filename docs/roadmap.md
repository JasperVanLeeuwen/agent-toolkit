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
| `add-seed-content` (in review) | `vendor add` / `vendor update`; the `core`, `workflow`, `testing`, `git`, `architecture-docs` and `openspec` fragments; the `reviewer` role; vendored `c4-architecture` (MIT, license included); consumer templates; validate checks for licenses, `core.md` and templates |

## Still to do

### 1. Finish `add-seed-content`

- Independent code review (`roles/reviewer.md`); so far only the author has reviewed it.
- Merge into `main`, archive the change, and sync its specs (`vendored-content`, `seed-content`,
  and the additions to `toolkit-validation`).

### 2. Claude adapter (`add-claude-adapter`)

- Check the current Claude Code docs for the exact JSON shape of `extraKnownMarketplaces` and
  `enabledPlugins` (https://code.claude.com/docs/en/settings-reference). Record the URL and the
  date checked in `adapters/claude/README.md`.
- `generate` command: write `.claude-plugin/marketplace.json` and one plugin (for example
  `team-workflow`) from `skills/` and `roles/`. `validate` fails when the generated manifests are
  stale. `AGENTS.md` already lists `generate`, but the command does not exist yet.
- A settings snippet for consumers (`extraKnownMarketplaces` and `enabledPlugins`), and notes on
  Claude's scopes (managed, CLI, local, project, user). Org-enforced managed settings are noted
  only.
- MCP: a neutral `mcp/servers.json` format that names environment variables, never their values.
  Install it into `.mcp.json`, and lift the "`mcp` must be empty" rule in the manifest loader.
- `adapters/agents/README.md` for the generic `.agents/` target.
- Stub READMEs for Codex, Cursor, Copilot and Gemini, each with its discovery paths, source URL
  and date checked.
- Superpowers appears only in the Claude adapter notes, as an optional add-on and as "how
  Claude follows these rules". Nothing is vendored from it.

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
- **Cosmetic:** the `CLAUDE.md` usage error during `install` prints a redundant
  "Run `agent-toolkit --help` for usage." line.
