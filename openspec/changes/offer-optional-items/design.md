# Design

## Context

`install` hands over to the pinned release: a child process whose output is captured and printed when it ends.
A question asked by the child would be invisible while it waits. `upgrade` writes the new `ref`, then calls
`install.run` in the same process, which reads the new commit's files before it hands over. Many upgrades are
run by agents, which have no terminal. Either side of a handover can be older than this change.

## Goals / Non-Goals

**Goals:**
- Nobody installs or upgrades without hearing which items they leave out, whether a person or an agent runs it.
- Only a person's answer selects an item.

**Non-Goals:**
- Selecting items by default, or offering to remove selected ones.
- Remembering declined items (see decision 3).
- Installing what an item needs, such as the scanners of `security-scan`.

## Decisions

1. **The started copy asks, inside `install.run`, before the handover.** It already has the pinned files, and
   their source is approved by then. One place covers both commands. *Alternative:* let the child own the
   terminal; that changes how every release's output is passed on and does not help older releases.
2. **The started copy writes the choice to the manifest and does not pass `--add` on.** An older pinned release
   would refuse the option, but every release reads the manifest. The original bytes are restored on failure
   and after a dry run, as `upgrade` already does. An
   unknown or ambiguous `--add` name is refused before anything is written.
3. **Ask when the commit changes, not on every `install`.** The lock tells. A declined item is asked about again
   at the next upgrade. *Alternative:* a `declined` list in the manifest; older copies refuse unknown keys, so
   it would break every colleague who has not replaced theirs.
4. **Without a terminal, list and go on.** Waiting would hang CI and agents; failing would break unattended
   upgrades. The text tells the agent to ask its person. The toolkit cannot force an agent to do so.
5. **One list in a run.** The started copy sets an environment variable for the child, beside
   `AGENT_TOOLKIT_HANDOVER`, to say the items were handled. An older copy does not set it, so the new child
   prints the list. It names the manifest and not `--add`, which the older copy would refuse.
6. **A new module, `offer.py`,** finds, asks and lists; `manifest.py` gets the in-place list edit next to
   `set_json_string`. Descriptions are the first sentence of a skill's or role's `description`, a fragment's
   heading, and the first sentence of an MCP server's `description`.
7. **Nothing is written while a question waits.** `upgrade` used to write the ref first. A closed terminal
   would then leave a half-made upgrade, so `install` now gets the ref, asks, and writes ref and items together.
8. **The list comes after the install's output**, where an agent that reads the last lines sees it. A failed
   install prints none.
9. **Stopping at a question exits 1**, like every other `install` that stops without changing anything.
10. **NUL on Windows is not a terminal**, although `isatty()` says so; the console mode is checked with
    `ctypes`. Otherwise a script that redirects its input there would stop at the first question.
11. **What is already on disk is not offered**, also when the manifest does not select it, such as a hand copy.
    The owner said installed items need no question. `--add NAME` with `--adopt NAME` takes it over.
    *Alternative:* offer it, so that people hear the toolkit can manage it; the migration guide covers that.
12. **Files read before a question are compared after it**, and links are refused again. A question can wait for
    minutes, in which someone can edit the manifest or switch to a branch that makes it a link.
13. **A lock that already records the commit suppresses the question**, also when a branch wrote that lock.
    Accepted: nothing gets selected, so the person only misses a hint.

## Risks / Trade-offs

- [A script run inside a terminal stops at a question] → it can redirect standard input, and the changelog says so.
- [An agent picks items itself] → the list says to ask. Any addition shows up in the manifest diff.
- [Text from the toolkit is shown to agents] → it comes from an approved source, whose instructions they would
  get anyway, and control characters are escaped.

## Trial results (2026-12-25)

A scratch consumer installed with the real `v0.7.0` copy, upgraded to this branch:

| Run | Result |
| --- | --- |
| Windows console, `y` | asked, `security-scan` selected and installed, `check` passes |
| Windows console, Enter | asked, upgraded without it |
| Windows console, Ctrl+Z | exit 1, manifest unchanged |
| Windows, input from `NUL` | not asked, item listed, upgraded |
| Windows, no terminal, then `--add security-scan` | listed with the option; then selected and installed |
| Started from the `v0.7.0` copy | listed, with the manifest as the way to add it |
| Linux (Docker, Python 3.11) pty: `y`, Ctrl+C, Ctrl+D | installed; exit 1 and manifest unchanged; the same |

Not verified: Ctrl+C on a Windows console. The trial script could not produce one that plain Python's
`input()` reacts to either. The code is the same as for Ctrl+C on Linux.

The owner approved this plan before the build, so it had no separate plan review.
