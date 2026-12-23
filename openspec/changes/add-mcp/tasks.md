# Tasks

## 1. Format

- [x] 1.1 Write failing tests in `tests/test_mcp.py` for the format rules (shape, names, unknown keys, exactly one of command/url, env names, header references, url schemes, `$` references) and the secret heuristics, and for rendering stdio and HTTP entries and the canonical hash; verify they fail
- [x] 1.2 Implement `agent_toolkit/mcp.py`; verify the tests pass

## 2. Manifest, lock and plan

- [x] 2.1 Write failing tests in `tests/test_manifest.py` (mcp needs the claude target, lock `mcpServers` round-trip, absent when empty, old locks still load) and `tests/test_plan.py` (entries and hashes from the tree, unknown server, invalid `mcp/servers.json`); verify they fail
- [x] 2.2 Implement them in `manifest.py` and `plan.py`; verify the tests pass

## 3. Install and check

- [x] 3.1 Write failing tests in `tests/test_install.py` (create `.mcp.json`, merge with consumer servers and other keys, CRLF kept, no-op leaves the file alone, refuse a consumer's differing entry, `--adopt` with diff, identical entry taken over, update after upgrade, deselect removes the entry and an empty file, hand-edited entry refused, invalid JSON refused, dry run) and `tests/test_check.py` (clean, edited, missing, unreadable file, consumer servers ignored); verify they fail
- [x] 3.2 Implement them in `install.py` and `check.py`; verify the tests pass

## 4. Validate, content and docs

- [x] 4.1 Write failing tests in `tests/test_validate.py` for an invalid `mcp/servers.json`, a token-like argument, and a manifest template selecting an undefined server; verify they fail
- [x] 4.2 Implement them in `validate.py`; add `mcp/servers.json` (empty) and `mcp/README.md`; add the MCP section to `adapters/claude/README.md`; verify the tests pass
- [x] 4.3 `CHANGELOG.md`, `docs/roadmap.md`

## 5. Evidence

- [x] 5.1 Run `python -m unittest` and `python agent-toolkit.py validate --strict` on Windows and in Docker on Linux (Python 3.11 and latest), and `openspec validate add-mcp --strict`
