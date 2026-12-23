# Tasks

## 1. Text files, hashes and markers

- [ ] 1.1 Write failing tests in `tests/test_textfiles.py` for text detection, LF normalization, hashing (CRLF = LF, binary as is) and the marker for markdown with and without frontmatter, shebang scripts, `//` languages and JSON; verify they fail
- [ ] 1.2 Implement `agent_toolkit/textfiles.py`; verify the tests pass

## 2. Manifest and lock

- [ ] 2.1 Write failing tests in `tests/test_manifest.py` for every consumer-manifest scenario (missing file, unknown key, wrong types, duplicates, unknown target, non-empty mcp) and for lock round-trips with sorted keys; verify they fail
- [ ] 2.2 Implement `agent_toolkit/manifest.py`; verify the tests pass

## 3. Toolkit source

- [ ] 3.1 Write failing tests in `tests/test_source.py` with temporary git repos: tag, branch and commit refs; unknown ref (exit 3); cached tag offline after the source is deleted; snapshot has LF text with `core.autocrlf=true`; nothing written into the consumer; cache location rules; verify they fail
- [ ] 3.2 Implement `agent_toolkit/source.py` (cache, bare repo, resolve, snapshot, `ToolkitTree`); verify the tests pass

## 4. Plan

- [ ] 4.1 Write failing tests in `tests/test_plan.py` for skill and role paths per target, markers, dotfiles skipped, `core` first, unknown or OpenSpec items refused, AGENTS.md creation from template, replacement between markers, appending, unbalanced markers, CRLF block, CLAUDE.md states; verify they fail
- [ ] 4.2 Implement `agent_toolkit/plan.py` and `agent_toolkit/openspec.py`; verify the tests pass

## 5. Install

- [ ] 5.1 Write failing tests in `tests/test_install.py` for fresh install, re-install (no changes, same bytes and lock), dry run, upgrade to a new tag, deselect and removal, edited file blocks removal, unmanaged file refusal, `--adopt` with diff, existing CLAUDE.md (refuse, migrate, keep), and the OpenSpec fixture (both skill folders and `.openspec-target`) byte-for-byte unchanged through install, re-install, upgrade and removal; verify they fail
- [ ] 5.2 Implement `agent_toolkit/install.py` and register `install` in `cli.py`; verify the tests pass

## 6. Check

- [ ] 6.1 Write failing tests in `tests/test_check.py` for every drift-check scenario (clean, missing lock, manifest/lock disagreement, hand-edited copy, missing file, changed block, missing CLAUDE.md import, ref moved, CRLF copies pass, OpenSpec skills ignored, nothing written); verify they fail
- [ ] 6.2 Implement `agent_toolkit/check.py` and register `check`; verify the tests pass

## 7. Handover

- [ ] 7.1 Write a failing test that builds a toolkit source repo containing this repo's launcher and package with a different version, runs `install` and `check` against it and sees the handover note and the child's result; verify it fails
- [ ] 7.2 Implement the handover in `source.py`; verify the test passes

## 8. Integration

- [ ] 8.1 Add CHANGELOG lines; run `python -m unittest`, `python agent-toolkit.py validate --strict` and `openspec validate add-install-and-check --strict` and record the passing output

## Workflow follow-up

- Get a code review of the branch, merge to `main`, archive the change.
