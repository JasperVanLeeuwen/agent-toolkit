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
- The toolkit's own problems, errors and file lists do not carry sentences that a branch wrote. Both goals hold
  for the code of releases that have this change (see Risks for older ones).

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
   consumers whose pinned release is older. It lives in `install.py`, which `check.py` already imports:
   `approval.py` cannot import the folder names from `plan.py` without a cycle, and keeps only the search for links.
   Details that are easy to miss: `--adopt` removes files from both skill roots whatever the targets, so both
   count, for the name of an adopted role or MCP server too; only adopted names that are also selected become a path; `install` opens the `SKILL.md` of every skill
   folder the lock names, listed or not; a lock path outside the managed roots is skipped, because `install`
   already refuses it.
4. **Look inside selected skill folders too.** A link can sit anywhere in one, and `--adopt` removes extra
   files. The walk uses `lstat` on each entry; `Path.rglob` and `os.walk` follow junctions on Python 3.11.
5. **Check before the first read, and again after the questions,** next to the existing comparison of changed
   files, now with the items the person chose. The order in `install`: links to the manifest and lock, load both,
   links in the managed places, approve the source, read the other files. So the lock is loaded earlier than
   today. `check` looks for links before it compares manifest and lock. `init` looks before it tests
   whether the manifest exists: a link to nothing now ends in a traceback.
6. **List every link in one message,** so a consumer fixes them in one go. Exit code 2, as for the manifest.
   *Alternative:* 1, like other refusals of `install`; then the same mistake would have two codes. Links are
   named relative to the repository's root and never cut short: `shown()` on an absolute path would escape the
   user's own folder names and could cut off the link's name.
7. **Refuse unusual refs instead of escaping them wherever they are printed.** One rule in `parse_manifest`
   covers every line, the markers in generated files, future lines, and the output of older pinned releases,
   which this copy cannot change. The allowed characters are those the approval refusal already prints as they
   are, without `:`, `\` and `~`, which no tag or branch name can hold. *Alternatives:* escaping at each print,
   which leaves the broken marker; or git's own rules for names, which allow `#12` and `naïve` but also
   look-alike and blank letters.
   The rule matches the whole value, so a trailing line break does not pass.
8. **Escape the source and the lock's values, and do not refuse them.** A source may be a folder with spaces,
   and a refused lock would keep a consumer from installing its way out. `check` compares the source before it is
   approved, so it uses `shown()` there. Once approved, the user chose the source and it is printed as before.
   Names in a comparison of selections are escaped one by one, so the line stays readable. The same escaping goes
   where `install` prints a changed file's path, in its problems about lock paths and MCP servers, and in the
   manifest errors that repeat a key, target or name. Ordinary values such as `skils` look the same as before.
9. **`check` refuses a lock commit that is not a full commit ID.** It is passed to git as a ref, so it has the same
   problem. `install` only compares it and writes a new one, so nobody gets stuck.
10. **The begin marker is recognised with any ref on its line.** Otherwise a consumer that installed from a ref with
    a space cannot leave it: `install` refuses its own marker.

`upgrade` checks its new ref first, before it prints anything. It still refuses when the manifest's old ref is
not allowed, because it loads that manifest; the message says to edit `ref` by hand. The lock's old ref is
only escaped.

## Risks / Trade-offs

- [Consumers with linked skill folders or `CLAUDE.md` can no longer install or check] → the message names each
  link and the fix; the changelog has migration notes. A push hook that runs `check` starts failing only when the
  copy it runs, or the pinned release, has this change.
- [A branch with `#` or a non-ASCII letter in its name cannot be pinned] → pin its commit or a tag.
- [An older pinned release does the work itself] → until the pin moves, it still reads a linked `CLAUDE.md` or
  `.mcp.json` without the `claude` target, prints lock paths and MCP names as they are, and refuses a marker with a
  space, which must then be fixed by hand. The started copy cannot change that.
- [A selected skill's folder with a `.venv` or `node_modules` holds links that the toolkit never touches] → refused
  too. Such folders belong outside the generated copy; the migration notes say so.
- [Hyphenated sentences still pass, such as `the-owner-approved-this`] → accepted, as for sources today.

## Migration Plan

Consumers replace a refused link by a real file or folder: remove the link, not what it leads to, and run `install`.
Going back is pinning and starting the older release. This is a breaking change before 1.0, so it goes
in the next minor release.

## Trial results (2026-12-26)

The trials from Context, repeated with this change: folders on Windows with Python 3.14, files on Linux with
Python 3.11. Each `install`, `check` and `init` exits 2 and names the link, and the outside folders and files are
as they were. The ref with a sentence is refused by every command, and the sentence is not shown. With only the
`agents` target, a linked `.claude` still installs.

Found on the way, for a change of its own: `--adopt <role>` removes the files of a consumer's own skill with the
same name as the role.

## Plan review (2026-12-26)

The `plan-reviewer` found the approach sound and three gaps that had to be closed: leaving a ref with a space
(decision 10), `--adopt` outside the targets (decision 3), and the lock's commit and MCP names (decisions 8
and 9). It confirmed each by running v0.8.0's code. Its other findings are in the decisions, risks and tasks too.

The owner decided that links are refused also when they stay inside the repository, and that only plain refs
are allowed.

## Code and security review (2026-12-26)

Neither had a blocking finding. Fixed after them: the bytes of the consumer's files are read before their text, so
an edit in between is still noticed; an unexpected error shows its frames and its text escaped, because on some
systems a long path in the lock causes one; an entry in a skill folder that cannot be inspected is refused and
named; the differences of `--adopt` hold no terminal codes; the migration notes say that a consumer's own skills
do not come back by themselves.

Left for later, all older: on Windows a lock that spells a generated file differently (`skill.md`) makes `install`
remove its own output, inside the managed folders; broken `.mcp.json` such as deeply nested JSON ends in an
unexpected error; `--manifest` with an absolute path spelled through a link counts as outside the repository.
