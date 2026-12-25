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
   and after a dry run, as `upgrade` already does.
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
   heading, and nothing for an MCP server.

## Risks / Trade-offs

- [A script run inside a terminal stops at a question] → it can redirect standard input, and the changelog says so.
- [An agent picks items itself] → the list says to ask. Any addition shows up in the manifest diff.
- [Text from the toolkit is shown to agents] → it comes from an approved source, whose instructions they would
  get anyway, and control characters are escaped.
