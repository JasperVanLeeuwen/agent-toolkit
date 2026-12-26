# Spec Delta

## ADDED Requirements

### Requirement: Adopting removes only an adopted skill's extra files
For each selected skill named with `--adopt`, `install` SHALL remove the files in that skill's folder that it
does not generate, except dotfiles, in the skill root of each of the manifest's targets. `--adopt` SHALL NOT
cause any other file to be removed: not in a skill folder that has the name of an adopted role or MCP server,
and not in a skill root that is not a target.

#### Scenario: Role with the name of the consumer's own skill
- **WHEN** a consumer has its own skill `.claude/skills/reviewer/` and a hand copy of the role `reviewer`, and
  runs `install --adopt reviewer`
- **THEN** the role is replaced and every file of the skill is unchanged

#### Scenario: MCP server with the name of the consumer's own skill
- **WHEN** a consumer has its own skill `.claude/skills/github/` and its own `github` entry in `.mcp.json`, and
  runs `install --adopt github`
- **THEN** the entry is replaced and every file of the skill is unchanged

#### Scenario: Extra file in an adopted skill
- **WHEN** a hand copy of a selected skill has a file the toolkit's skill does not have, and that skill is adopted
- **THEN** the extra file is removed

#### Scenario: Skill root that is not a target
- **WHEN** the only target is `agents`, `.claude/skills/c4-architecture/` is a hand copy, and
  `install --adopt c4-architecture` runs
- **THEN** every file in `.claude/skills/c4-architecture/` is unchanged

#### Scenario: Edited file of a deselected skill with the name of an adopted role
- **WHEN** a skill `reviewer` that `install` wrote is edited by hand and deselected, and
  `install --adopt reviewer` runs for the role `reviewer`
- **THEN** `install` stops with exit 1, names the edited file and changes nothing

#### Scenario: Edited file in a dropped target
- **WHEN** a file `install` wrote for a selected skill or role is edited by hand, its target is dropped, and
  `install --adopt` names that skill or role
- **THEN** `install` stops with exit 1, names the edited file and changes nothing

## MODIFIED Requirements

### Requirement: Removal of deselected items
`install` SHALL delete files listed in the previous lock that it no longer generates, and only
those, then remove the folders left empty under the removed skills. A listed file whose content
no longer matches its locked hash SHALL not be deleted: `install` stops with exit 1 and names it.
The one exception to both rules is the folder of an adopted skill (see "Adopting removes only an
adopted skill's extra files").

#### Scenario: Skill deselected
- **WHEN** a skill is removed from the manifest and `install` runs
- **THEN** its generated folders are gone and no other file changed
