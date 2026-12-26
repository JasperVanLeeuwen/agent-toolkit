# Proposal

## Why

A branch of a consumer repository can hold links and can change the manifest. Two older problems let such a
branch do more than it should when someone runs the toolkit on it:

- **`install` works through links.** Only the manifest and the lock are guarded. With any other file or folder
  it writes to, the change lands wherever the link leads. Tried on v0.8.0: it wrote skills to a folder outside
  the repository, appended to a file outside it through a linked `AGENTS.md`, and with `--adopt` deleted a file
  outside it that was not the toolkit's. `init` writes through a linked `.agents`, and `check` passes when the
  copies it checks are behind a link.
- **The manifest's `ref` can hold sentences.** git accepts searches as a ref, such as
  `main^{/some words}`. `install`, `upgrade` and `check` print it as it is, so a branch can make the toolkit
  say things to an agent. Such a ref also breaks the managed block: the next `install` and `check` refuse
  `AGENTS.md`. `check` prints an unapproved `source` the same way.

## What Changes

- **BREAKING** `install`, `upgrade` and `check` refuse links in the places the toolkit manages, before reading
  or writing them, and name every link found. Links elsewhere, such as the consumer's own linked skill, or
  `CLAUDE.md` linked to `AGENTS.md` without the `claude` target, still work.
- `init` refuses to write the manifest through a link.
- **BREAKING** A manifest's `ref` must be a plain tag, branch or commit name: ASCII letters, digits and
  `. _ / @ + -`. Searches, spaces and names such as `feat/#12` are refused.
- Problems and errors show an unapproved source, refused manifest values, what the lock holds and file names with
  unsafe characters escaped. `check` refuses a lock whose commit is not a commit ID.
- `install` can replace a managed block that an unusual ref broke.

## Capabilities

### New Capabilities

None.

### Modified Capabilities
- `consumer-install`: nothing is read, written or removed through a link.
- `drift-check`: linked copies, and a lock with an odd commit, fail the check.
- `consumer-init`: the manifest is not written through a link.
- `consumer-manifest`: which refs are allowed.
- `toolkit-source`: repository text in problems and errors cannot hold sentences.
- `optional-items`: a ref with a sentence is refused instead of escaped; a linked item is not followed.

## Impact

- Code: `approval.py`, `install.py`, `upgrade.py`, `check.py`, `init.py`, `manifest.py`, `plan.py`, `offer.py`. No new module or
  dependency.
- Docs: `README.md` (Upgrading), `docs/using-the-toolkit.md`, `docs/migrating.md`, `docs/architecture/`,
  `docs/roadmap.md`, `CHANGELOG.md` with migration notes.
- Consumers that link `.claude/skills` to `.agents/skills`, or `CLAUDE.md` to `AGENTS.md`, with the `claude`
  target must replace the link with a real folder or file. Those that pin an unusual ref must pin a tag or commit.
- Out of scope: the maintainer commands `generate` and `vendor`, which run in the toolkit's own repository.
