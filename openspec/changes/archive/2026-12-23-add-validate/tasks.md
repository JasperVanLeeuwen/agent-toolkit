# Tasks

## 1. Command and report

- [x] 1.1 Write failing tests in `tests/test_validate.py` (with a `tests/fixtures.py` helper that writes a temporary toolkit tree) for: clean tree exits 0 with a summary; not a toolkit tree exits 2; warnings exit 0, or 1 with `--strict`; problem line format; verify they fail
- [x] 1.2 Implement `agent_toolkit/validate.py` (Problem, report, `validate` command) and register it in `cli.py`; verify the tests pass and `--help` lists `validate`

## 2. Skills and roles

- [x] 2.1 Write failing tests for every skill and role scenario in the spec (name rules, folder match, description and compatibility length, metadata types, missing SKILL.md, parser errors, short or "when"-less descriptions, unknown fields, over 500 lines, role frontmatter); verify they fail
- [x] 2.2 Implement the skill and role checks; verify the tests pass

## 3. OpenSpec exclusion

- [x] 3.1 Write failing tests for an `openspec*` folder, an `openspec*` name and a renamed skill with `metadata.author: openspec`; verify they fail
- [x] 3.2 Implement the check; verify the tests pass

## 4. Links

- [x] 4.1 Write failing tests in `tests/test_markdown_links.py` and `tests/test_validate.py` for link extraction (inline, image, reference, titles, angle brackets, code spans and fences ignored, line numbers, CRLF) and for broken, escaping and fragment/role links; verify they fail
- [x] 4.2 Implement `agent_toolkit/markdown_links.py` and the link checks; verify the tests pass

## 5. Standard library only

- [x] 5.1 Write failing tests for declared dependencies, optional and grouped dependencies, requirement and lock files, a third-party import, a relative import, `from __future__`, and a file that does not parse; verify they fail
- [x] 5.2 Implement the check; verify the tests pass

## 6. Vendored content

- [x] 6.1 Write failing tests for a valid entry, each missing field, a bad commit, a missing path and malformed JSON; verify they fail
- [x] 6.2 Implement the check; verify the tests pass

## 7. Integration

- [x] 7.1 Run `python agent-toolkit.py validate --strict` on this repository and verify it exits 0; add a CHANGELOG line under Unreleased
- [x] 7.2 Run `python -m unittest` and `openspec validate add-validate --strict` and record the passing output

## Workflow follow-up

- Get a code review of the branch, merge to `main`, archive the change.
