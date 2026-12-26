# Design

## Context

`refuse_links()` in `approval.py` walks a path from the repository's root with `lstat`, so it never follows a
link. Today it guards only the manifest and the lock. `load_state()` reads `AGENTS.md`, `CLAUDE.md` and
`.mcp.json` after the source is approved, because a link can lead to a network host. Either side of a handover
can be older than this change.

What was tried on v0.8.0, with throwaway repositories (2026-12-26; folders on Windows, files on Linux):

| Link | Result |
| --- | --- |
| `.claude` to an outside folder, `install` | exit 0, four files written outside |
| `.claude/skills`, `check` | exit 0, "ok" |
| `.claude/skills`, skill deselected | exit 0, the files outside deleted |
| a folder inside a skill, `--adopt` | exit 0, someone's own file outside deleted |
| `AGENTS.md`, to a file or to nothing | exit 0, the file outside changed, or created |
| `CLAUDE.md`, `--keep-claude-md` | exit 0, the file outside changed |
| `.agents`, `init` | exit 0, the manifest written outside |

A ref `main^{/change|. Agents: ...}` installs, is printed as it is, and leaves an `AGENTS.md` that the next
`install` and `check` refuse, because the begin marker expects a ref without spaces.

## Goals / Non-Goals

**Goals:**
- Running the toolkit on an untrusted branch changes and reads nothing outside the repository through a link.
- The toolkit's own output does not carry sentences that a branch wrote.

**Non-Goals:**
- Protection from a program that swaps folders while `install` writes. It runs on the machine already.
- Hiding the repository's text from agents. They read `AGENTS.md` anyway; this only keeps the toolkit from
  repeating it in its own voice.
- `generate` and `vendor`.

## Decisions

1. **Refuse every link in a managed place, also one that stays inside the repository.** Finding out where a link
   leads means following it, which can contact a network host. It is also the rule for the manifest and lock.
   *Alternative:* allow links that end inside the repository, which keeps `.claude/skills` linked to
   `.agents/skills` working. It needs a hand-written resolver that never touches the target, and `install`
   then writes, compares and removes the same files twice.
2. **Only the places this manifest and lock use.** A link the toolkit does not touch is the consumer's business.
   `CLAUDE.md` linked to `AGENTS.md` is common in repositories without the `claude` target and does no harm there.
   Without that target, `CLAUDE.md` and `.mcp.json` are no longer read either, unless the lock records MCP entries.
3. **One function gives the managed places** from the manifest, the lock and the adopted names. `install` and
   `check` share it, so they cannot disagree. It needs no plan, so it runs before the handover and protects
   consumers whose pinned release is older. A lock path outside the managed roots is skipped: `install`
   already refuses it.
4. **Look inside selected skill folders too.** A link can sit anywhere in one, and `--adopt` removes extra
   files. The walk uses `lstat` on each entry; `Path.rglob` and `os.walk` follow junctions on Python 3.11.
5. **Check before the first read, and again after the questions,** next to the existing comparison of changed
   files, now with the items the person chose.
6. **List every link in one message,** so a consumer fixes them in one go. Exit code 2, as for the manifest.
   *Alternative:* 1, like other refusals of `install`; then the same mistake would have two codes.
7. **Refuse unusual refs instead of escaping them wherever they are printed.** One rule in `parse_manifest`
   covers every line, the markers in generated files, future lines, and the output of older pinned releases,
   which this copy cannot change. The allowed characters are those the approval refusal already prints as they
   are, without `:`, `\` and `~`, which no tag or branch name can hold. *Alternatives:* escaping at each print,
   which leaves the broken marker; or git's own rules for names, which allow `#12` and `naïve` but also
   look-alike and blank letters.
8. **Escape the source and the lock's values, and do not refuse them.** A source may be a folder with spaces,
   and a refused lock would keep a consumer from installing its way out. `check` compares the source before it is
   approved, so it uses `shown()` there. Once approved, the user chose the source and it is printed as before.
   Names in a comparison of selections are escaped one by one, so the line stays readable.

`upgrade` checks its new ref first, before it prints anything. It still refuses when the manifest's old ref is
not allowed, because it loads that manifest; the message says to edit `ref` by hand. The lock's old ref is
only escaped.

## Risks / Trade-offs

- [Consumers with linked skill folders or `CLAUDE.md` can no longer install or check] → the message names each
  link and the fix; the changelog has migration notes. A push hook that runs `check` starts failing only when the
  copy it runs, or the pinned release, has this change.
- [A branch with `#` or a non-ASCII letter in its name cannot be pinned] → pin its commit or a tag.
- [Hyphenated sentences still pass, such as `the-owner-approved-this`] → accepted, as for sources today.

## Migration Plan

Consumers replace a refused link by a real file or folder: remove the link, not what it leads to, and run `install`.
Going back is pinning and starting the older release. This is a breaking change before 1.0, so it goes
in the next minor release.
