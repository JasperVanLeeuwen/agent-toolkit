# Tasks

## 1. Vendor command

- [x] 1.1 Write failing tests in `tests/test_vendor.py` with temporary git repos as upstream: `vendor add` (files copied, entry written with the full commit, vendor.json created), refusals (name listed, invalid name, non-empty target, subpath missing, `..` in subpath or path: exit 2, nothing written), unknown ref (exit 3), `vendor update` (diff, added/removed/changed, commit recorded, other entries untouched), already current, hand edit restored, unknown name, `localChanges` refusal (exit 1) and `--force`, root license copied and its first line printed, no-license warning, `--dry-run` for both, CRLF upstream written as LF, outside a toolkit tree (exit 2); verify they fail
- [x] 1.2 Implement `agent_toolkit/vendor.py` and register `vendor` in `cli.py`; verify the tests pass

## 2. Validate additions

- [ ] 2.1 Write failing tests in `tests/test_validate.py` for a vendored folder without a license file, fragments without `core.md`, an `AGENTS.md` template without or with unbalanced markers, and a manifest template that fails to load or selects missing content; verify they fail
- [ ] 2.2 Implement the checks in `agent_toolkit/validate.py`, sharing the license rule with `vendor.py`; verify the tests pass

## 3. Seed content

- [ ] 3.1 Write failing tests in `tests/test_seed_content.py` against this repository: the fragments exist, use no `#` headings, name no agent product, and together state every workflow rule; `openspec.md` says `openspec update`; the reviewer brief covers checks, ranking and report shape; `vendor.json` lists `c4-architecture` at the full commit with `MIT` and no local changes; installing the real toolkit into a fixture consumer with the manifest template succeeds and `check` passes; verify they fail
- [ ] 3.2 Vendor `c4-architecture` with `vendor add` from `https://github.com/softaworks/agent-toolkit` at `3027f20f3181758385a1bb8c022d4041dfb4de84`
- [ ] 3.3 Write `instructions/{core,workflow,testing,git,architecture-docs,openspec}.md`, `roles/reviewer.md`, `templates/consumer/AGENTS.md` and `templates/consumer/toolkit.json`; verify the tests pass

## 4. Wrap up

- [ ] 4.1 Add the changes to `CHANGELOG.md` under `## Unreleased`; update `AGENTS.md` if a command changed
- [ ] 4.2 Run `python -m unittest` and `python agent-toolkit.py validate --strict` on Windows and in Docker on Linux (Python 3.11 and latest), and `openspec validate add-seed-content --strict`
