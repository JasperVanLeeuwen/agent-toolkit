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
  Component(offer, "offer.py", "Python", "Optional items")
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
  Rel(install, offer, "Settles the optional items")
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
2. `install` loads the manifest (source, pinned ref, selections and targets) and the lock. It stops if one of
   them, or any place this manifest and lock make it read or write, is a link or lies behind one.
3. `install` asks `source` for the pinned commit. Before anything is fetched, the run stops if the
   cache folder is inside the repository, or if the user did not approve the source ([ADR
   0005](../adr/0005-run-only-approved-sources.md)).
4. `source` resolves the ref with git in the source's bare repository in the cache. A tag or full
   commit ID that is already there needs no network; any other ref is fetched first. The
   commit must be on a branch or tag of the source. Then `git archive` exports it.
5. The snapshot is unpacked into a temporary folder and renamed into place, with its marker file
   written last. A snapshot that is already complete is reused. `install` then reads
   the consumer's current `AGENTS.md` and, if it uses them, `CLAUDE.md` and `.mcp.json`.
6. **Optional items.** `offer` finds what the snapshot offers and the manifest does not select. If the
   commit is not the one in the lock, it asks the developer about each item, or, without a terminal and
   in a dry run, has them listed at the end. If a file read in step 2 or 5 changed meanwhile, or a
   managed place became a link, `install` stops. Then `install` writes the chosen items, and those named
   with `--add`, to the manifest. If a later step does not succeed, or this is a dry run, it puts the
   manifest's original bytes back. Before it installs, it notes which selected skills need something their
   copies in the repository do not mention, and it says so at the end.
7. **Handover.** If the code that is running is not the snapshot's, `source.handover` runs the
   same command with the snapshot's own launcher and returns its exit code. The child starts
   again from step 1 with `AGENT_TOOLKIT_HANDOVER` and `AGENT_TOOLKIT_OFFERED` set to the commit, so it
   does not ask about the source or the items again and never hands over again. Its output is shown only
   when it ends, which is why the started copy asks. The result never depends on which toolkit copy the developer started. If the
   snapshot has no launcher, the code that is running carries on.
8. `plan()` builds every expected file, the managed `AGENTS.md` block, the `CLAUDE.md` import and
   the `.mcp.json` entries. It uses only the snapshot and the text read in step 5. If `CLAUDE.md`
   has content and does not import `AGENTS.md`, and the manifest selects the `claude` target, it
   stops here until the developer chooses `--migrate-claude-md` or `--keep-claude-md`.
9. `install` collects every problem first: a hand-edited or unmanaged copy that is not adopted, a
   lock entry outside the managed folders, an `.mcp.json` it cannot read. If there is any
   problem it changes nothing. Otherwise it writes, updates and removes files (only files the
   lock lists are ever updated or removed) and writes the new lock. `--dry-run` stops before
   writing.

## `check` and `upgrade`

- **`check`** ([check.py](../../agent_toolkit/check.py)) follows the same path with these
  differences:
  - it loads the manifest and the lock and refuses links as in step 2. It then fails before touching the
    cache if there is no lock, if the lock's commit is not a full commit ID, or if its source, ref or
    selections differ from the manifest's; then the stops of step 3 apply;
  - it opens the commit recorded in the lock, hands over as in step 7, and then fails if the
    pinned ref has moved since;
  - it plans without the `CLAUDE.md` choice, and checks the `@AGENTS.md` import line on its own;
  - it reads `.mcp.json` only after planning, to compare the entries the lock records.

  It then compares the disk with the plan, reports every difference and writes nothing. Because
  both commands use one `plan()`, they cannot disagree about what the files should be.
- **`upgrade <ref>`** ([upgrade.py](../../agent_toolkit/upgrade.py)) runs this flow with the
  new ref in place of the manifest's. Step 6 writes the ref together with the chosen items, and step 7
  hands over to the new ref's code.
