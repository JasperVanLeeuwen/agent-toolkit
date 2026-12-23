# Dynamic: one `install` run

What happens when a consumer developer runs `install`. The step order follows
[install.py](../../agent_toolkit/install.py)'s `run` and `load_state`. The components are those of
[the consumer-commands diagram](c4-components-consumer-commands.md).

```mermaid
C4Dynamic
  title Dynamic diagram for agent-toolkit: one install run

  Person(developer, "Consumer developer", "In the consumer repo")
  Component(manifest, "manifest.py", "Python", "Manifest and lock")
  Component(install, "install.py", "Command", "Runs the install")
  System_Ext(consumer, "Consumer repository", "Manifest, lock, generated files")
  Component(plan, "plan.py", "Pure function", "Expected files")
  Component(source, "source.py", "Python", "Git cache, handover")
  ContainerDb(cache, "Git cache", "Bare repos, snapshots", "Per user")
  System_Ext(git, "git", "External program")
  Container(pinned, "Pinned CLI", "Python", "agent-toolkit.py in the snapshot")

  Rel(developer, install, "Runs install")
  Rel(install, manifest, "Loads the manifest")
  Rel(install, source, "Opens the pinned commit")
  Rel(source, git, "Resolves the ref, exports it", "subprocess")
  Rel(source, cache, "Unpacks or reuses the snapshot")
  Rel(source, pinned, "Hands over if not the pinned code")
  Rel(install, plan, "Builds the expected files")
  Rel(install, consumer, "Writes files and lock, or refuses")

  UpdateRelStyle(install, consumer, $offsetY="-60")
  UpdateRelStyle(source, cache, $offsetX="-70")
  UpdateRelStyle(source, git, $offsetX="20")
  UpdateRelStyle(source, pinned, $offsetX="-30", $offsetY="90")
```

## Steps

The numbers match the diagram's.

1. The developer runs `install` from whichever toolkit copy they have.
2. `install` loads the manifest: source, pinned ref, selections and targets.
3. `install` asks `source` for the pinned commit.
4. `source` resolves the ref with git in the source's bare repository in the cache. A tag or full
   commit ID that is already there needs no network; any other ref is fetched first. Then
   `git archive` exports the commit.
5. The snapshot is unpacked into a temporary folder and renamed into place, with its marker file
   written last. A snapshot that is already complete is reused. `install` then reads the lock
   and the consumer's current `AGENTS.md`, `CLAUDE.md` and `.mcp.json`.
6. **Handover.** If the code that is running is not the snapshot's, `source.handover` runs the
   same command with the snapshot's own launcher and returns its exit code. The child starts
   again from step 1 with `AGENT_TOOLKIT_HANDOVER` set to the commit, so it never hands over
   again. The result never depends on which toolkit copy the developer started.
7. `plan()` builds every expected file, the managed `AGENTS.md` block, the `CLAUDE.md` import and
   the `.mcp.json` entries. It uses only the snapshot and the text read in step 5. If `CLAUDE.md`
   has content and does not import `AGENTS.md`, it stops here until the developer chooses
   `--migrate-claude-md` or `--keep-claude-md`.
8. `install` collects every problem first: a hand-edited or unmanaged copy that is not adopted, a
   lock entry outside the managed folders, an `.mcp.json` it cannot read. If there is any
   problem it changes nothing. Otherwise it writes, updates and removes files (only files the
   lock lists are ever updated or removed) and writes the new lock. `--dry-run` stops before
   writing.

## `check` and `upgrade`

- **`check`** ([check.py](../../agent_toolkit/check.py)) runs steps 1 to 7 the same way, with two
  differences: it opens the commit recorded in the lock, and it fails if the pinned ref has moved
  since. It then compares the disk with the plan, reports every difference and writes nothing.
  Because both commands use one `plan()`, they cannot disagree.
- **`upgrade <ref>`** ([upgrade.py](../../agent_toolkit/upgrade.py)) writes the new ref into the
  manifest and then runs this flow. Step 6 hands over to the new ref's code. If `install` refuses
  or fails, or this is a dry run, the manifest's original bytes are put back.
