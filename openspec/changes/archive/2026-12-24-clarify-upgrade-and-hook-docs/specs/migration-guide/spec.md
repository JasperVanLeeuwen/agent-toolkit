# Spec Delta

## ADDED Requirements

### Requirement: Upgraders are sent to upgrade
The guide's opening SHALL say that a repository that already has `.agents/toolkit.json` does not
follow the guide (`init` refuses an existing manifest), and SHALL point it to `upgrade <ref>` and
the README's Upgrading section.

#### Scenario: Repository already on the toolkit
- **WHEN** someone with an existing manifest opens the guide
- **THEN** its opening sends them to `upgrade` and the README's Upgrading section

### Requirement: Hook caveats
The guide's hook paragraph SHALL say that:
- `core.hooksPath` is relative, so a worktree whose branch lacks the hook runs no check;
- `setx` reaches only programs started afterwards;
- the hook runs the toolkit commit that the branch's manifest and lock name, as `check` and
  `install` do, so changes to those files and to the hook folder deserve a look before pushing a
  branch someone else wrote;
- the hook must stay LF.

#### Scenario: Pushing from an old branch
- **WHEN** a reader pushes from a worktree whose branch predates the hook
- **THEN** the guide has told them that no check runs there until the branch has the hook
