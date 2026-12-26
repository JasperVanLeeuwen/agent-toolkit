# Design

## Context

- `offer.py` reads the first sentence of a description, at most 160 characters. `_ask()` and `write_list()` print it.
- The copy the user starts makes the offer. If it is v0.8.0 or newer, the pinned release prints none of its own. If it
  is older, the pinned release prints the list.
- Skill frontmatter is copied into consumer repositories. `validate` warns about fields outside the Agent Skills
  specification, and `validate --strict` then fails.
- The specification defines `compatibility` as "environment requirements (intended product, system packages, network
  access, etc.)", at most 500 characters. Only `name` and `description` are loaded at startup
  (https://agentskills.io/specification, read 2026-12-26). `validate` already checks its type and length.

## Goals / Non-Goals

**Goals:** one source for the recommendation; a mechanism any skill can use; a short offer.

**Non-Goals:** detecting whether a scanner is installed or whether a repository has dependency files; needs for roles,
instruction fragments and MCP servers; changing which scanners are recommended.

## Decisions

### 1. The recommendation lives in the skill's `compatibility` field

| Option | Why not |
| --- | --- |
| **`compatibility`** (chosen) | The standard field for this. Already validated, ignored by older toolkit copies, and not loaded into every agent session |
| A field of our own, such as `needs` | `validate --strict` rejects it, and tools that accept only the standard fields could refuse the skill |
| A key under `metadata` | Valid, but a private convention for something the specification already has a field for |
| A longer description | Agents load it in every session to decide when to use the skill. The offer would also have to show more of every description |
| Text for this skill in `offer.py` | Scanner names in code, apart from the skill. It would describe the started copy's skill, not the pinned one, and the next skill needs another exception |

The text, 361 characters:

> Scanners that a person installs separately, unless the repository already has its own. Recommended are Betterleaks
> (https://github.com/betterleaks/betterleaks) for leaked secrets, useful in any repository, and OSV-Scanner
> (https://google.github.io/osv-scanner/) for vulnerable dependencies, useful where there are dependency files. Each
> works without the other.

The skill's body and the docs name the scanners too. A test takes the names and links from `compatibility` and looks
for them in the section "Choose the scanner", `README.md` and `docs/using-the-toolkit.md`.

### 2. The offer shows the whole text

It goes on one line under the item, after `Needs: `, with and without a terminal. It is not cut at the first sentence,
because the links come later. Like a description it is put on one line with unprintable characters escaped, and it
is cut at 500 characters, the limit `validate` sets, because an install does not run `validate`. A skill without the
field is shown as before.

### 3. The list says where to read an item

    agent-toolkit v0.10.0 offers items this repository does not use:
      skill security-scan: Runs open source scanners for leaked secrets and vulnerable dependencies, and says how to judge and act on what they find.
        Needs: Scanners that a person installs separately, unless the repository already has its own. Recommended are Betterleaks (https://github.com/betterleaks/betterleaks) for leaked secrets, useful in any repository, and OSV-Scanner (https://google.github.io/osv-scanner/) for vulnerable dependencies, useful where there are dependency files. Each works without the other.
    Agents: ask the person you work for which of these to add; do not choose for them. Tell them what each one does and needs, recommendations included. Before you advise for or against one, read it in <cache>/snapshots/<commit>:
      skills/security-scan/SKILL.md
    To add one, run the same command again with `--add NAME`, for example `--add security-scan`.

The folder is printed once, with the files after it: the review found that a full path for each item made a list
of 14 items three times as long. The paths lead to the snapshot the offer was made from. It is on disk by then,
so reading it needs no network and shows the pinned version. A link to the repository would not work for a fork
or a local source. The cache folder is the user's own setting (`cache_outside`), so its spaces are not escaped;
unprintable characters are. It is made absolute first: a relative setting starts in the current folder, whose
name a branch can choose. MCP servers share one path, `mcp/servers.json`.

A question in a terminal has the `Needs:` line, but no text for agents.

### 4. A repository that already selects the skill is told once

Before the install, compare the `compatibility` of each selected skill in the pinned release with the one in the
repository's own copy. When it has one that differs or that the copy lacks, print it at the end:

    Needs of items this repository uses, new or changed:
      skill security-scan
        Needs: Scanners that a person installs separately, ...
    Agents: tell the person you work for.

The next run finds the same text on disk and prints nothing, so this needs no new state in the lock. It also covers
`install --add security-scan` by someone who never saw the offer. A skill chosen at a question in the same run is left
out, because the person just read it.

| Option | Trade-off |
| --- | --- |
| **Tell once** (the owner's choice, 2026-12-26) | Reaches everyone who selected the skill at v0.8.0 or v0.9.0. One more short block of output, and about 25 lines of code |
| Changelog only | No code. `upgrade` already points to the changelog, but the upgrade that prompted this change shows that such text gets missed |
| Tell at every upgrade | Repeats what the owner already decided on |

### 5. The description stays as it is

A v0.8.0 or v0.9.0 copy shows the first sentence of the new description, so naming the scanners there would reach
its users. That sentence is also what agents load in every session, it has room for the names but not for the links or
the advice, and it would be one more place for them. The changelog tells consumers to start the upgrade from a copy
of the new release instead, as the README already does.

## Risks / Trade-offs

- [An upgrade started from v0.8.0 or v0.9.0 shows the old offer] → a migration note. A repository that left the
  skill out sees the new offer at its next upgrade. One that selects it is not told: its copy already holds the
  text by then.
- [An agent may not be allowed to read outside the repository] → the `Needs:` line holds the recommendation itself.
- [The text comes from the toolkit's tree and is read by agents] → only approved sources are read, as for
  descriptions, and the same escaping applies.
- [A long `Needs:` text makes the offer noisy] → 500 characters at most, and only for skills that declare one.
