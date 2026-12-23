# Tasks

## 1. Superpowers fragment

- [x] 1.1 Write failing tests in `tests/test_seed_content.py`: `superpowers` is a shipped fragment (exists, second-level headings); it names every skill in the `seed-content` "Superpowers module" scenario; it says `AGENTS.md` wins, puts the design and plan into the OpenSpec change and `tasks.md` rather than `docs/superpowers/`, points worktrees at the Git rules, and says to carry on without asking for an install when the skills are missing; agent product names appear in no fragment or role brief, and "Superpowers" only in `superpowers.md`; the consumer template selects `superpowers`, last. Verify they fail
- [x] 1.2 Write `instructions/superpowers.md` (absolute links only) and add `superpowers` last to `templates/consumer/toolkit.json`; verify the tests pass, including the template install-and-check test

## 2. Recommended plugins in the settings snippet

- [x] 2.1 Write failing tests in `tests/test_generate.py`: each `recommended-plugins` entry adds a pinned `github` marketplace and an `enabledPlugins` entry after the toolkit's own, in order; two plugins from one marketplace share one marketplace entry; missing or empty changes nothing; a missing key, invalid names, a reserved or toolkit marketplace name, one marketplace with two sources and a duplicate plugin each exit 2 with the message the `claude-plugin` spec gives, writing nothing. Verify they fail
- [x] 2.2 Implement `recommended-plugins` in `agent_toolkit/generate.py`; add the `superpowers` / `superpowers-dev` / `obra/superpowers` / `v7.1.0` entry to `pyproject.toml`; run `python agent-toolkit.py generate` and verify `adapters/claude/settings.json` gains both entries and `validate` reports no stale files

## 3. Adapter notes, changelog and roadmap

- [x] 3.1 Rewrite the Superpowers section of `adapters/claude/README.md`: recommended, not required; the skill mapping; the `superpowers` fragment; the snippet entries (`superpowers-dev` is the repository's own marketplace, pinned to a release tag); that each person installs the plugin once and first removes a copy from another marketplace, or every skill loads twice; the Superpowers README link and the date read; refresh the shown snippet. Verify `validate` passes (dated notes, links)
- [x] 3.2 Add a Superpowers line to `adapters/codex`, `adapters/cursor`, `adapters/copilot` and `adapters/gemini` READMEs (available or not, link to its README, date read); verify each says it
- [x] 3.3 Add the `Unreleased` lines to `CHANGELOG.md` (with the opt-in migration note) and the change to `docs/roadmap.md`; verify by reading them

## 4. Evidence

- [x] 4.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict` and `openspec validate add-superpowers-guidance --strict`; verify all pass and record their output

## Workflow follow-up

- Get a code review (`roles/reviewer.md`) before merging the branch.
- Archive the change on the branch and verify `openspec/specs/` holds the updated requirements.
- Merge `add-superpowers-guidance` into `main` when the owner asks; expect small conflicts in `CHANGELOG.md` and `docs/roadmap.md` with `prepare-v0.1.0`.
