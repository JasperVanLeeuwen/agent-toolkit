# Tasks

## 1. Adopt removes only an adopted skill's extra files

- [x] 1.1 Write failing tests in `tests/test_install.py` and `tests/test_mcp_install.py`: a role and an MCP
  server with the name of the consumer's own skill, a skill root that is not a target, and an edited file of
  a deselected skill with the name of an adopted role. Verify each fails because the file is removed. The
  existing whole-folder test covers the extra file in an adopted skill.
- [x] 1.2 In `decide()`, take the adopted skill folders from the plan and use them in both loops. Verify the
  tests pass.

## 2. Docs

- [x] 2.1 Update the `install.py` note in `docs/architecture/c4-components-consumer-commands.md`, the `--adopt`
  paragraph in `docs/migrating.md`, and `CHANGELOG.md`.

## 3. Review findings

- [x] 3.1 Add a test for an edited file in a dropped target, for a skill and a role. It passes at once: the
  behaviour was right and untested.
- [x] 3.2 Correct the `harden-links-and-output` note in `design.md`; say in `CHANGELOG.md` and `proposal.md` that
  older pinned releases keep the bug, and in `CHANGELOG.md` that edited files now stop the install.

## 4. Evidence

- [x] 4.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`, `python agent-toolkit.py check`
  and `openspec validate keep-skills-when-adopting-roles --strict`. Verify all pass.
