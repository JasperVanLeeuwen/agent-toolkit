# Tasks

## 1. Adopt removes only an adopted skill's extra files

- [ ] 1.1 Write failing tests in `tests/test_install.py` and `tests/test_mcp_install.py`: a role and an MCP
  server with the name of the consumer's own skill, a skill root that is not a target, and an edited file of
  a deselected skill with the name of an adopted role. Verify each fails because the file is removed. The
  existing whole-folder test covers the extra file in an adopted skill.
- [ ] 1.2 In `decide()`, take the adopted skill folders from the plan and use them in both loops. Verify the
  tests pass.

## 2. Docs

- [ ] 2.1 Update the `install.py` note in `docs/architecture/c4-components-consumer-commands.md`, the `--adopt`
  paragraph in `docs/migrating.md`, and `CHANGELOG.md`.

## 3. Evidence

- [ ] 3.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`, `python agent-toolkit.py check`
  and `openspec validate keep-skills-when-adopting-roles --strict`. Verify all pass.
