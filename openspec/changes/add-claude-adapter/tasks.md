# Tasks

## 1. Generate

- [ ] 1.1 Write failing tests in `tests/test_generate.py` with fixture toolkit trees: the three files' exact JSON (key order, two-space indent, LF, final newline), roles listed in name order as `./roles/<name>.md`, no `agents` key without roles, snippet pinned to `v<version>`, second run reports nothing changed, missing table or key (exit 2, nothing written), invalid and reserved names (exit 2), outside a toolkit tree (exit 2); verify they fail
- [ ] 1.2 Implement `agent_toolkit/generate.py` and register `generate` in `cli.py`; verify the tests pass

## 2. Validate additions

- [ ] 2.1 Write failing tests in `tests/test_validate.py` for stale, missing and CRLF-but-current generated files, each reserved root path, and adapter READMEs without a date, with a bad date, without a link, and an adapter folder without a README; verify they fail
- [ ] 2.2 Implement the checks in `agent_toolkit/validate.py`, reusing `generate`'s rendering; verify the tests pass

## 3. Adapter notes and generated files

- [ ] 3.1 Add `[tool.agent-toolkit.claude]` to `pyproject.toml`, run `generate`, and commit `.claude-plugin/` and `adapters/claude/settings.json`
- [ ] 3.2 Write `adapters/claude/README.md`, `adapters/agents/README.md` and stub READMEs for `codex`, `cursor`, `copilot` and `gemini`, with sources and the date checked
- [ ] 3.3 Run `claude plugin validate .` by hand if the CLI is available, and record the result

## 4. Wrap up

- [ ] 4.1 `CHANGELOG.md`, `AGENTS.md` (generated files list) and `docs/roadmap.md` (`add-mcp` as its own item)
- [ ] 4.2 Run `python -m unittest` and `python agent-toolkit.py validate --strict` on Windows and in Docker on Linux (Python 3.11 and latest), and `openspec validate add-claude-adapter --strict`
