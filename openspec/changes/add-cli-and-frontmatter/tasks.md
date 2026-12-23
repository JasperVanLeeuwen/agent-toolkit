# Tasks

## 1. CLI launcher

- [x] 1.1 Write failing tests in `tests/test_cli.py` for `--help`, `help`, `--version`, no command, unknown command, typed errors and an unexpected error, plus launcher runs on the current Python and (when `py -3.10` or `python3.10` exists) on Python 3.10; verify they fail with `python -m unittest`
- [x] 1.2 Implement `agent-toolkit.py`, `agent_toolkit/__init__.py`, `__main__.py`, `cli.py` and `errors.py`; verify the CLI tests pass

## 2. Frontmatter parser

- [ ] 2.1 Write failing tests in `tests/test_frontmatter.py` for every scenario in `specs/skill-frontmatter/spec.md`, the edge cases in the design, and the real OpenSpec `SKILL.md` files in this repo; verify they fail
- [ ] 2.2 Implement `agent_toolkit/frontmatter.py` (`parse_frontmatter(text, file=None)` returning `Frontmatter(data, body, body_offset)`, `data` is `None` without frontmatter); verify all frontmatter tests pass

## 3. Verification

- [ ] 3.1 Run `python -m unittest` from the repo root and record the passing output; run `openspec validate add-cli-and-frontmatter --strict` and verify it passes

## Workflow follow-up

- Get a code review of the branch (see AGENTS.md), merge to `main`, archive the change.
