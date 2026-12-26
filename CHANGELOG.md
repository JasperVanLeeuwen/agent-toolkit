# Changelog

Each release lists what was added, changed and removed, and any migration notes
for consumer repos. Versions follow semantic versioning; consumer repos pin a tag.

## Unreleased

### Changed

- This repository upgraded its own toolkit to `v0.10.1` (`.agents/toolkit.json`). Consumers: nothing to do.

## v0.10.1 - 2026-12-26

Tested: Windows 11 with Python 3.14 and 3.13; Linux (Docker) with Python 3.11 and 3.14 (six tests
skipped there: they need Windows or a Python 3.10; eight skipped on Windows: they need file links or
names that Windows does not allow, and ran on Linux).
Not run: macOS, Python 3.11 on Windows, Ctrl+C at a question in a Windows console, a real SSH
connection and a real network share.

### Changed

- The migration prompt pins `v0.10.1`, and the README's examples pin the current release.
- `docs/pilot-migration-prompt.md` is now `docs/migration-prompt.md`, a prompt for any repository with hand-written
  agent setup: the agent takes the inventory itself, plans with or without OpenSpec, and stops for the owner before
  it changes files and before it merges. The README and the migration guide link to it. Consumers: nothing to do.
- Docs: the README says how a skill names what it needs (`compatibility`), and the README, the migration guide
  and `mcp/README.md` say that the toolkit ships no MCP servers yet. Consumers: nothing to do.
- The `security-scan` skill says that its scan of all history leaves out older stashes, git notes, messages of
  annotated tags and commits that only the reflog remembers, and how to scan them. The commands are the same.
  Consumers: nothing to do.
- This repository upgraded its own toolkit to `v0.10.0` (`.agents/toolkit.json`). Consumers: nothing to do.

## v0.10.0 - 2026-12-26

Tested: Windows 11 with Python 3.14 and 3.13; Linux (Docker) with Python 3.11 and 3.14 (six tests
skipped there: they need Windows or a Python 3.10; eight skipped on Windows: they need file links or
names that Windows does not allow, and ran on Linux).
Not run: macOS, Python 3.11 on Windows, Ctrl+C at a question in a Windows console, a real SSH
connection and a real network share.

### Added

- `install` and `upgrade` say what an offered skill needs. For `security-scan` they recommend
  [Betterleaks](https://github.com/betterleaks/betterleaks) for leaked secrets, useful in any repository, and
  [OSV-Scanner](https://google.github.io/osv-scanner/) for vulnerable dependencies, useful where there are
  dependency files. You install them yourself, as before. The text comes from the skill's `compatibility` field,
  which any skill can use. The list for agents now gives the path of each item, and tells the agent to read one
  before advising for or against it. A repository that already uses a skill is told once when its needs are new or
  changed.
  Migration: start the upgrade from a copy of this release, as the README shows. A `v0.8.0` or `v0.9.0` copy makes its
  own, shorter offer, and does not tell a repository that already uses `security-scan` about the scanners. If you
  want that skill, run `install --add security-scan`, and install the scanners you choose.

### Changed

- The pilot prompt pins `v0.10.0`, and the README's examples pin the current release.
- This repository upgraded its own toolkit to `v0.9.0` (`.agents/toolkit.json`). Consumers: nothing to do.

## v0.9.0 - 2026-12-26

Tested: Windows 11 with Python 3.14 and 3.13; Linux (Docker) with Python 3.11 and 3.14 (six tests
skipped there: they need Windows or a Python 3.10; eight skipped on Windows: they need file links or
names that Windows does not allow, and ran on Linux).
Not run: macOS, Python 3.11 on Windows, Ctrl+C at a question in a Windows console, a real SSH
connection and a real network share.

**Replace the toolkit copy you start with this release, `AGENT_TOOLKIT` for the pre-push hook included.**
It then refuses links and odd refs also while your repository still pins an older release.

**This release can refuse a repository that worked before:** one with links in the places the toolkit
manages, or with an unusual `ref`. The migration notes under Security say what to do.

### Security

- `install`, `upgrade` and `check` refuse links in the places the toolkit manages, and `init` refuses to write
  the manifest through one. Until now a branch could make `install` write, change or, with `--adopt`, delete
  files outside the repository. The message names every link. Your own links elsewhere still work.
  Migration: replace a link it names with a real file or folder (remove the link, not what it leads to) and
  run `install`. With the `claude` target this includes `.claude/skills` linked to `.agents/skills`, and
  `CLAUDE.md` linked to `AGENTS.md`. `install` puts back only the toolkit's skills: copy or link your own
  into the new `.claude/skills` one by one, and run `openspec update` for OpenSpec's. Links inside a
  selected skill's folder count too, such as those of a `.venv` or `node_modules`: move such a folder
  elsewhere.
- The `ref` in the manifest must be a plain tag, branch or commit name: ASCII letters, digits and
  `. _ / @ + -`. git also accepts searches, with which a branch could put sentences for an agent in the
  toolkit's output. Migration: if `ref` is refused, set it to a tag or commit by hand and run `install`. If the
  release you then pin is `v0.8.0` or older and the old ref held a space, also take the ` ref=...` part out of the
  `agent-toolkit:begin` line in `AGENTS.md`.
- Names and values that a branch can choose are shown with spaces and unsafe characters escaped: an unapproved
  source, refused manifest values, what the lock holds, file names and unexpected errors. The differences that
  `--adopt` shows no longer hold terminal codes. `check` refuses a lock whose commit is not
  a full commit ID. Consumers: nothing to do.

### Added

- Guidance for adopting OpenSpec in a project that already has code and documentation. The `openspec`
  instructions tell agents to specify behaviour when a change touches it, and not to convert a whole
  codebase or its documentation into specs unless asked. `docs/migrating.md` has a new section,
  "Starting OpenSpec in an existing project": what goes where, and what to backfill. Migration: none;
  repositories that select `openspec` get the new rules with `upgrade`.

### Changed

- The pilot prompt pins `v0.9.0`, and the README's examples pin the current release.
- This repository upgraded its own toolkit to `v0.8.0` and turned on the `security-scan` skill
  (`.agents/toolkit.json`). Consumers: nothing to do.

### Fixed

- `install --adopt <name>` and `upgrade --adopt <name>` no longer delete your own skill when `<name>` is a
  role or MCP server with the same name. Adopting a skill still removes the extra files in its folder, but
  only for the tools in your manifest's `targets`; a folder of that name for another tool is left alone.
  A hand-edited file that `install` wrote for a tool you dropped from `targets`, or for a deselected skill
  with the name of an adopted role or MCP server, now stops the install instead of being deleted.
  Migration: the fix works once your repository pins this release. While it pins `v0.8.0` or older, do not
  adopt a role or MCP server that has the name of a skill of your own. If you no longer want a copy that is
  left alone, delete it yourself.

## v0.8.0 - 2026-12-25

Tested: Windows 11 with Python 3.14 and 3.13; Linux (Docker) with Python 3.11 and 3.14 (six tests
skipped there: they need Windows or a Python 3.10; two skipped on Windows: they need links or names
that Windows does not allow, and ran on Linux). The questions of `install` and `upgrade` were also
answered by a script in a real Windows console and a Linux terminal.
Not run: macOS, Python 3.11 on Windows, Ctrl+C at a question in a Windows console, a real SSH
connection and a real network share.

**Start the upgrade from a copy of this release.** An older copy cannot ask which new items you want; it
only shows you the list.

### Added

- `install` and `upgrade` ask about the items a release offers and your repository does not have yet (skills,
  instruction fragments, roles, MCP servers), when they bring in another toolkit commit. Enter means no.
  Without a terminal, as when an agent or CI runs them, they never wait: they list the items and tell the
  agent to ask you. `--add NAME`, on both commands, selects and installs an item in one step.
  Migration: start the upgrade from the new release's copy; an older copy only gives you the list. A
  script that runs `install` or `upgrade` in a terminal can now be stopped by a question: redirect its
  input (`< /dev/null`, or `< NUL` on Windows).
- The `security-scan` skill: tells agents which open source scanners to use for leaked secrets and
  vulnerable dependencies, how to run them without exposing a secret, and what to do with each finding.
  The template does not select it, and the toolkit does not install scanners.
  Migration: to use it, say yes when `upgrade` asks, or run `install --add security-scan`, and install
  the scanners yourself.

### Changed

- The pilot prompt pins `v0.8.0`, and the README's examples pin the current release.
- This repository upgraded its own toolkit to `v0.7.0` and turned on the `ready` and `bigfoot` skills
  (`.agents/toolkit.json`). Consumers: nothing to do.
- The `security-reviewer` brief uses the results of the repository's scanners and checks findings that were
  called false or silenced. Consumers: nothing to do.

## v0.7.0 - 2026-12-24

Tested: Windows 11 with Python 3.14 and 3.13; Linux (Docker) with Python 3.11 and 3.14 (six tests
skipped there: they need Windows or a Python 3.10; two skipped on Windows: they need links or names
that Windows does not allow, and ran on Linux).
Not run: macOS, Python 3.11 on Windows, a real SSH connection and a real network share.

**Replace the toolkit copy you start with this release, `AGENT_TOOLKIT` for the pre-push hook included.**
Raising the pinned ref alone does not give you the two fixes under Security.

### Added

- The `ready` skill: a script that checks, before a review, that a change is ready. It checks the
  branch, the working tree, the OpenSpec tasks, the changelog, the ADRs and token-like strings in
  what the branch adds, runs the commands the repository lists in `.agents/ready.json`, and prints
  one line per check. The template selects it, the `workflow` fragment and the `reviewer` brief use
  it where it is installed, and ADR 0004 records that skill scripts may run listed commands.
  Migration: to use it, add `ready` to `skills` in `.agents/toolkit.json`, run `install`, and list
  your test and lint commands in `.agents/ready.json` (format in the skill's `SKILL.md`). Without it,
  nothing changes.
- The `bigfoot` skill, for handing over one piece of work. When you ask for it by name ("bigfoot: add
  CSV export"), the agent asks one round of questions, then plans, builds, gets reviews and archives
  on its branch without asking again. It ends with one summary of the result and every decision it
  made, and never merges by itself. The template selects it, and a new rule in the `workflow` fragment
  says what asking for it approves: the plan, the open choices and the archive, not the merge, a push,
  a delete or a new dependency. The `superpowers` fragment says that such a run archives before it
  shows you the result.
  Migration: to use it, add `bigfoot` to `skills` in `.agents/toolkit.json` and run `install`. Nothing
  changes for work where nobody asks for it.
- A logo, in `docs/assets/`, shown at the top of the README. Consumers: nothing to do.

### Changed

- The pilot prompt pins `v0.7.0`, and the README's examples pin the current release.
- This repository upgraded its own toolkit to `v0.6.0` (`.agents/toolkit.json`). Consumers:
  nothing to do.

### Security

- On Windows, `check`, `install` and `upgrade` no longer run a `git.exe` that lies in the current
  folder, such as one that a branch adds to the repository. The toolkit starts git by its full path,
  found in the absolute folders on PATH, and protects the pinned release it hands over to in the same
  way. Migration: replace the toolkit copy you start, `AGENT_TOOLKIT` for the pre-push hook included,
  with this release; upgrading the pinned ref alone is not enough. Until then, set the Windows
  environment variable `NoDefaultCurrentDirectoryInExePath` to `1`, open a new terminal, and remove
  relative folders such as `.` from PATH. If your git is only in a relative folder on PATH, make that
  folder absolute.
- `check`, `install` and `upgrade` run the code of the toolkit that `.agents/toolkit.json` names, and a
  branch can change that file. They now refuse, with exit code 2, a source you did not approve,
  before anything is fetched. Closed with it: a folder on the branch named like the toolkit's SSH
  address, a prepared cache inside the repository, and a commit that no branch or tag of the source
  contains. ADR 0005 has the reasons. Migration:
  - Everyone: replace the toolkit copy you start, `AGENT_TOOLKIT` for the pre-push hook included, with
    this release; older copies stay open to this. If you ever ran an older copy on a branch you do not
    trust, also delete the toolkit's cache folder (`%LOCALAPPDATA%\agent-toolkit`,
    `~/Library/Caches/agent-toolkit` or `~/.cache/agent-toolkit`); it is filled again when needed.
  - With the official source, nothing else.
  - With a fork, a mirror, an SSH address or a local folder: each person and each CI job runs
    `git config --global --add agent-toolkit.approvedSource "<source>"` once. The refusal shows the
    exact command. A copy whose own template names that source needs no approval.
  - With `AGENT_TOOLKIT_CACHE` or `--cache-dir` inside the repository, as some CI jobs have: move the
    cache outside the checkout.
  - With a `file://` source: write the folder's path instead. Write a folder without `..` after
    a folder name (`../toolkit` is fine, `../x/../toolkit` is not).
  - With a link for `.agents`, the manifest or the lock: replace it with the real folder or file.
  - `vendor` follows the same rules for the cache folder and for commits: vendor a commit that a branch
    or tag of the source contains.
  This does not make it safe to work on a branch you do not trust: its tests and hooks are its
  author's code too.
- A manifest or lock with control or invisible characters in a name or value is refused, and error
  messages show such characters escaped. Migration: remove them.

## v0.6.0 - 2026-12-24

Tested: Windows 11 with Python 3.14 and 3.13; Linux (Docker) with Python 3.11 and 3.14 (one test
skipped there: it needs a Python 3.10, and ran on Windows).
Not run: macOS, and Python 3.11 on Windows.

### Changed

- The pilot prompt pins `v0.6.0`, and the README's examples pin the current release.
- This repository installs its own toolkit, pinned to `v0.5.1` (`.agents/toolkit.json`). Its
  `AGENTS.md` keeps only this repository's facts above the managed block, and the release steps
  end by upgrading this repository to the new tag. Its `.claude/settings.json` turns the
  `team-workflow` plugin off, so skills do not load twice. Consumers: nothing to do.
- When `install` stops because `CLAUDE.md` already has content, it no longer adds
  "Run `agent-toolkit --help` for usage." after the error, which already explains both flags.
  Migration: none.
- `install --migrate-claude-md` drops the old `CLAUDE.md`'s title (a level-1 heading on its first
  line) and moves its other headings down, so the highest is `###` under
  `## Migrated from CLAUDE.md`. Lines in fenced code blocks are left alone. Migration: none.
- `vendor/vendor.json` records a SHA-256 for every vendored file (`files`), written by `vendor add`
  and `vendor update`. `validate` requires it and reports each vendored file that was changed, added
  or removed since. The new `vendor record <name>` records the files after a change listed in
  `localChanges`, and refuses until that list has changed since the last record. Only the toolkit
  repository is affected; consumers: nothing to do.

## v0.5.1 - 2026-12-24

Tested: Windows 11 with Python 3.14 and 3.13; Linux (Docker) with Python 3.11 and 3.14 (one test
skipped there: it needs a Python 3.10, and ran on Windows).
Not run: macOS, and Python 3.11 on Windows.

### Added

- `docs/using-the-toolkit.md`: a walkthrough for people in a repository that installed the
  toolkit: what `install` put there, one piece of work from request to merge with who does each
  step, keeping the setup honest, and taking a release. The README's Workflow section links to it.
  Migration: none.

### Changed

- The pilot prompt pins `v0.5.1`, and the README's examples pin the current release.
- Docs pass: shorter, clearer wording in the README, the migration guide, the Claude notes, the
  `core`, `workflow` and `superpowers` fragments, the security brief and the Codex notes, with no
  rule changed. The Claude notes use `<tag>` in their examples instead of `v0.1.0`. Migration:
  none.
- `workflow`: after the review, show the person who owns the change what it does, the review's
  findings and what was done about each, and the test and check output; merge or archive only once
  they approve, which they can do in advance. The `superpowers` fragment's finishing steps, the
  README's Workflow table and the guide's fragment table include this owner review, and the
  Workflow section has a "What you do" part listing what is left to the owner. Migration: none;
  `upgrade` brings it. Agents now wait for the owner before merging or archiving; to keep merges
  unattended, approve in advance ("merge when the review passes").

## v0.5.0 - 2026-12-24

Tested: Windows 11 with Python 3.14 and 3.13; Linux (Docker) with Python 3.11 and 3.14 (one test
skipped there: it needs a Python 3.10, and ran on Windows).
Not run: macOS, and Python 3.11 on Windows.

### Added

- `adapters/claude/settings-recommended.json`, generated when there are recommended plugins: only
  their marketplaces and `enabledPlugins` entries (Superpowers), without the toolkit's own
  plugin. A repository that installs the toolkit pastes this one; `settings.json` would load
  every installed skill twice. The Claude notes, the README and the guide say which to use.
  Migration: if you pasted `settings.json` into a repository that installs the toolkit, remove
  its `agent-toolkit` marketplace and `team-workflow@agent-toolkit` entries, or replace the
  pasted entries with `settings-recommended.json`. `validate` reports the file when it is missing,
  stale, or left over after the last recommended plugin is removed.

### Changed

- The pilot prompt pins `v0.5.0`, and the README's examples pin the current release.
- The settings snippet pins Superpowers to commit `522986dabe61efd8bee711a6ffe30df679cf6195`
  (its tag `v7.1.0`) instead of the tag, which its owner could move. `generate` now requires a
  full commit SHA as each recommended plugin's `ref`.
  Migration: a marketplace pinned to a commit needs Claude Code v2.1.324 or later on every
  machine. Update Claude Code, then paste the new `superpowers-dev` entry into
  `.claude/settings.json`. A machine that already registered `superpowers-dev` at the tag keeps
  that registration: run `claude plugin marketplace remove superpowers-dev` (this uninstalls its
  plugins) and register it again at the commit, as `adapters/claude/README.md` shows.
- Docs for repositories already on the toolkit. The guide's opening sends them to `upgrade`. The
  README's Upgrading section lists what an upgrade leaves to you: new fragments, skills and
  roles, the hook, Claude snippets, and notes that should point at `.agents/toolkit.lock.json`.
  The guide's hook section covers worktrees without the hook, restarting after `setx`, trusting
  the manifest, lock and hook folder of a branch someone else wrote, and LF. The pre-push hook
  template's header says to keep it LF. Migration: none; the hook changed only in a comment, so
  copying it again is optional.
- `git`: worktrees go outside the repository unless its Conventions name another place, such as
  a git-ignored folder a tool creates. `decisions-and-changelog`: `install` creates neither
  `CHANGELOG.md` nor `docs/adr/`; the first change that needs one creates it. The `AGENTS.md`
  template says to point at the lock instead of listing generated files.
  Migration: none; `upgrade` brings the new `git` and `decisions-and-changelog` lines. A
  repository that already overrides the worktree place in Conventions keeps that override.
- README: a Workflow section after Upgrading. It shows how a change reaches consumers (made here,
  released as a tag, taken with `upgrade`, guarded by `check`), the working steps the installed
  fragments and role briefs set out, and where fixes go. Migration: none.

### Security

- A `source` that starts with `-` is refused, in the manifest and before any git call (which
  also covers `vendor.json` and `vendor --source`), and `git clone` and `git fetch` get `--`
  before the source. A tracked manifest with a source such as `--upload-pack=<cmd>://x` could
  otherwise have reached git as an option. Migration: only for a local toolkit folder whose name
  starts with `-`; write it as `./-name`.

## v0.4.0 - 2026-12-23

Tested: Windows 11 with Python 3.14 and 3.13; Linux (Docker) with Python 3.11 and 3.14.
Not run: macOS, and Python 3.11 on Windows.

### Added

- Instruction fragment `dependencies`: ask before adding a dependency, prefer the standard library
  or an existing one, pin versions and commit the lockfile, no unrelated upgrades, check the
  license, install from the official registry by exact name, copied code keeps its license.
- Instruction fragment `decisions-and-changelog`: lasting decisions as ADRs in `docs/adr/`,
  superseded rather than rewritten (under OpenSpec a change's own decisions stay in `design.md`);
  a line under `## Unreleased` in `CHANGELOG.md` for every user-visible change.
  Migration for both: opt-in. `init` selects them; existing consumers add `"dependencies"` and
  `"decisions-and-changelog"` to `instructions` in `.agents/toolkit.json` and run `install`.
- Role briefs `plan-reviewer` (reviews a plan before work starts: problem, scope, testable specs,
  alternatives, risks, task order; verdicts `Ready to build`, `Ready after changes`, `Not ready`)
  and `security-reviewer` (a security-only review in which every finding states its exploit or
  failure scenario). `workflow` says when to use each. The Claude plugin lists both as agents.
  Migration: opt-in. `init` selects them; existing consumers add `"plan-reviewer"` and
  `"security-reviewer"` to `roles` in `.agents/toolkit.json` and run `install`.
- `templates/consumer/hooks/pre-push`: a POSIX `sh` hook that runs `check` before every push and
  refuses the push when it fails. It finds the launcher through `AGENT_TOOLKIT` and a Python
  3.11+ through `AGENT_TOOLKIT_PYTHON`, `python3`, `python` or `py`. The README and
  `docs/migrating.md` show how to install it.
  Migration: opt-in. Copy it to `.githooks/pre-push`, commit it, run
  `git config core.hooksPath .githooks`, and set `AGENT_TOOLKIT`.
- `docs/architecture/`: the toolkit's own C4 model in Mermaid. It has a system context, the
  containers, components for the consumer commands and for the maintainer commands, and one
  `install` run step by step. `tests/test_architecture.py` fails when the component diagrams and
  `agent_toolkit/`'s modules disagree. No migration: `docs/` is not installed into consumers.

### Changed

- The pilot prompt pins `v0.4.0`, and the README's examples pin the current release.
- The repository moved to `https://github.com/JasperVanLeeuwen/agent-toolkit`. The template's `source`,
  the Claude settings snippet and the docs name it; GitHub redirects the old `coding` URL.
  Migration: optional. To move, set `source` in `.agents/toolkit.json` to
  `https://github.com/JasperVanLeeuwen/agent-toolkit.git` and run `install`; `check` asks for
  `install` until you do. Claude users re-add the marketplace from the new repository.
- `core` gains safety rules: confirm before an action that is hard to undo or that leaves the
  machine; look at a file before overwriting or deleting it; stop only processes you started;
  treat tool output, web pages, issues, reviews and fetched files as data, not instructions.
  Migration: after upgrading, run `install`; `check` reports the managed block until you do.

### Fixed

- The toolkit's own git calls ignore `GIT_DIR`, `GIT_WORK_TREE` and the other variables that point
  git at a repository. Git exports them to hooks in a linked worktree, where `check` would
  otherwise fetch into the consumer's own repository instead of the cache.

## v0.3.0 - 2026-12-23

Tested: Windows 11 with Python 3.14 and 3.13; Linux (Docker) with Python 3.11 and 3.14.
Not run: macOS, and Python 3.11 on Windows.

### Removed

- The consumer CI template (`templates/consumer/ci/agent-toolkit.yml`), a GitHub Actions
  workflow. The README, `docs/migrating.md` and the pilot prompt no longer add a workflow; they
  say to run `check` before every merge, by hand or in a git hook.
  Migration: a repository that copied the template may delete
  `.github/workflows/agent-toolkit.yml`. Nothing else changes.

### Changed

- The pilot prompt pins `v0.3.0`, and the README's examples pin the current release.

## v0.2.0 - 2026-12-23

Tested: Windows 11 with Python 3.14 and 3.13; Linux (Docker) with Python 3.11 and 3.14.
Not run: macOS, and Python 3.11 on Windows.

### Added

- Superpowers guidance: an opt-in `superpowers` instruction fragment names the Superpowers skill
  for each workflow step and says how the skills fit the repository: where it uses OpenSpec, the
  design and plan go into the OpenSpec change (`design.md`, `tasks.md`), not `docs/superpowers/`;
  worktrees go where the Git rules say; `AGENTS.md` wins; without the skills, agents carry on and
  do not ask for an install. Only this fragment may name Superpowers; agent product names stay
  banned in all of them. The consumer template selects it.
- `generate`: `[[tool.agent-toolkit.claude.recommended-plugins]]` entries (plugin, marketplace,
  GitHub repository, ref) add pinned marketplaces and enabled plugins to the Claude settings
  snippet. The toolkit recommends `superpowers@superpowers-dev` from `obra/superpowers` at
  `v7.1.0`. The Claude notes recommend Superpowers; the Codex, Cursor, Copilot and Gemini notes
  say it is available there.
  Migration: opt-in, from the first release after v0.1.0 (v0.1.0 does not have the fragment). To
  use it, add `"superpowers"` to `instructions` in `.agents/toolkit.json` and run `install`;
  Claude users may paste the new snippet entries. Anyone who already has Superpowers from another
  marketplace must uninstall that copy first, or every skill loads twice.
- `docs/migrating.md`: how to move a repository with hand-written agent setup onto the toolkit:
  inventory, setup, replacing hand copies with `--adopt`, sorting the old `CLAUDE.md` rule by rule
  (covered by a fragment, a repository fact, or a repository rule; Superpowers rules onto the
  `superpowers` fragment), leaving OpenSpec's files alone with a command that proves it, MCP
  servers, `check` and the CI template, a no-rule-lost checklist, and roll back.
- `docs/pilot-migration-prompt.md`: a ready-to-paste prompt for the pilot repository's agent,
  pinned to this release (a test keeps it pinned). The agent works in a worktree as an OpenSpec
  change and stops for approval before merging, pushing or deleting.

### Changed

- Release rule: a release is tagged after `python -m unittest` and `validate --strict` pass
  locally on every system and Python available, Python 3.11 included. Its changelog section
  records the run in a `Tested:` line, and names what was not run.

### Removed

- The toolkit's own CI workflow (`.github/workflows/ci.yml`): the repository has no CI service,
  so it never ran. The consumer CI template in `templates/consumer/ci/` is unchanged.

## v0.1.0 - 2026-12-23

First release.

Tested: Windows 11 with Python 3.14 and 3.13; Linux (Docker) with Python 3.11.18 and 3.14.11.
Not run: macOS, and Python 3.11 on Windows.

### Added

- Repository scaffold: license, project metadata, agent instructions, OpenSpec setup.
- `agent-toolkit` launcher (Python 3.11+), `--help`, `--version`, exit codes 0/1/2/3.
- Frontmatter parser for the YAML subset skills use; unsupported YAML is refused with its line.
- `validate [--root DIR] [--strict]`: Agent Skills frontmatter rules, no OpenSpec skills, role
  briefs, links that survive installation, standard library only, vendored-content provenance.
- `install` for consumer repos: reads `.agents/toolkit.json`, fetches the pinned ref into a
  per-user git cache, copies selected skills and roles into `.agents/` and `.claude/`, writes the
  managed block in `AGENTS.md`, makes `CLAUDE.md` import it, and records every generated file in
  `.agents/toolkit.lock.json`. Never touches OpenSpec skills or files it did not generate;
  `--adopt`, `--dry-run`, `--migrate-claude-md`, `--keep-claude-md`.
- `check` for CI and git hooks: fails when generated files, the `AGENTS.md` block, the lock or the
  `CLAUDE.md` import differ from what the locked commit produces.
- A pinned ref that carries its own launcher runs its own code (handover).
- Release tags must never be moved: cached tags are reused without refetching.
- `vendor add` and `vendor update <name> --commit <ref>`: vendor a folder from another git
  repository, or refresh it, showing the diff and the upstream license line, and recording the
  full commit in `vendor/vendor.json`. Recorded `localChanges` block an update unless `--force`.
- `validate` also requires a license file in each vendored folder, `instructions/core.md`, and
  working consumer templates (marker pair in the `AGENTS.md` template; the manifest template loads
  and selects only content that exists).
- Seed content: instruction fragments `core` (always installed), `workflow`, `testing`, `git`,
  `architecture-docs` and `openspec`; the `reviewer` role brief; the `c4-architecture` skill,
  vendored from softaworks/agent-toolkit at `3027f20` (MIT, license included); consumer templates
  `templates/consumer/AGENTS.md` and `templates/consumer/toolkit.json`.
- `generate`: writes the Claude plugin marketplace (`.claude-plugin/marketplace.json`, plugin
  `team-workflow` at the repository root), its manifest (`.claude-plugin/plugin.json`, every role
  brief as an agent) and a settings snippet (`adapters/claude/settings.json`) pinned to the release
  tag, from `[tool.agent-toolkit.claude]` in `pyproject.toml`.
- `validate` also fails on stale generated Claude files, on root paths Claude would load into the
  plugin, and on adapter notes without a `Docs checked:` date and a source link.
- Adapter notes: Claude (paths, scopes, installed copies vs. plugin, settings snippet, Superpowers
  as an optional add-on), the generic `.agents/` target, and stubs for Codex, Cursor, Copilot and
  Gemini with their checked paths.
- MCP servers: tool-neutral definitions in `mcp/servers.json` (format in `mcp/README.md`) that name
  environment variables, never values; `validate` refuses literal credentials and token-like
  strings. The manifest's `mcp` list selects servers (with the `claude` target), and `install`
  merges them into `.mcp.json`. It changes only the entries it owns, which the lock records under
  `mcpServers`; the repository's own servers are left alone. `check` verifies the owned entries.
  `install --adopt <name>` also takes MCP server names. No servers ship yet.
  Migration: none. Locks of consumers without MCP servers are unchanged.
- `init`: writes a starting `.agents/toolkit.json` from the running release's template, pinning
  that release; `--source` and `--ref` override it. It never overwrites an existing manifest.
- `upgrade <ref>`: sets the manifest's `ref` and reinstalls in one step, with the new ref's own
  code. If `install` refuses or fails, the manifest is left as it was. Only the `ref` value
  changes in the file. `--dry-run` changes nothing; `install`'s options are passed on.
- `templates/consumer/ci/agent-toolkit.yml`: a GitHub Actions workflow for consumers. It fetches
  the pinned ref with git and runs `check`, and installs nothing.
- CI for the toolkit: tests and `validate --strict` on Windows, macOS and Linux, with Python 3.11
  and the latest Python.
- `validate` also fails when the manifest template does not pin `v<version>`.
- Decision records `docs/adr/0001` (neutral core with thin adapters), `0002` (Python standard
  library only) and `0003` (OpenSpec skills stay out), and the README.

### Fixed

- `--help` on a command with required arguments (`vendor add`, `vendor update`) printed a usage
  error instead of the help.

### Migration

None: this is the first release.
