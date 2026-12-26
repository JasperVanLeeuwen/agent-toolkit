# Roadmap

What is done, what is left, and the known gaps. Each item under "Still to do" becomes one OpenSpec
change in its own worktree (see `AGENTS.md`). Update this file when a change is merged.

Last updated: 2026-12-26.

## Done

| Change | What it delivered |
| --- | --- |
| `add-cli-and-frontmatter` | Launcher with the Python 3.11 check, CLI dispatch, exit codes 0/1/2/3, YAML-subset frontmatter parser |
| `add-validate` | `validate [--strict]`: Agent Skills rules, no OpenSpec skills, role briefs, links, standard library only, vendor provenance |
| `add-install-and-check` | `install` and `check` for consumer repos: manifest and lock, git cache, generated-file markers, managed `AGENTS.md` block, `CLAUDE.md` import, OpenSpec content left alone, handover to the pinned version |
| `add-seed-content` | `vendor add` / `vendor update`; the `core`, `workflow`, `testing`, `git`, `architecture-docs` and `openspec` fragments; the `reviewer` role; vendored `c4-architecture` (MIT, license included); consumer templates; validate checks for licenses, `core.md` and templates |
| `add-claude-adapter` | `generate` for the Claude marketplace, plugin manifest and settings snippet (pinned to the release tag); `validate` checks for stale manifests, plugin-root paths and dated adapter notes; notes for Claude (with Superpowers) and `.agents`, and stubs for Codex, Cursor, Copilot and Gemini |
| `add-mcp` | Neutral MCP definitions in `mcp/servers.json` (variables named, never values; `validate` refuses token-like strings); `install` merges selected servers into `.mcp.json`, owning only its own entries; `check` verifies them |
| `prepare-v0-1-0` | `init` and `upgrade`; the consumer CI template (removed in `remove-consumer-ci-template`); toolkit CI on three systems and two Pythons (removed again in `add-migration-guide`: there is no CI service); `validate` checks the template pins this release; ADRs 0001-0003; README; version 0.1.0 and the changelog entry |
| `add-superpowers-guidance` | Opt-in `superpowers` fragment: which Superpowers skill for each workflow step, and how the skills fit OpenSpec; `generate` adds pinned `recommended-plugins` to the Claude settings snippet (Superpowers `v7.1.0` from `obra/superpowers`); Superpowers recommended in the Claude notes and noted in the stubs |
| `add-migration-guide` | `docs/migrating.md` (inventory, setup, hand copies, sorting the old `CLAUDE.md`, OpenSpec left alone, MCP, check, verification, roll back); `docs/pilot-migration-prompt.md` (now `docs/migration-prompt.md`), pinned to the release by a test; release rule: tag after a recorded local run (`Tested:` line), toolkit CI workflow removed |
| `remove-consumer-ci-template` | The consumer CI template (a GitHub Actions workflow) removed; the README, the guide and the pilot prompt say to run `check` before every merge, by hand or in a git hook |
| `add-architecture-docs` | The toolkit's own C4 model in `docs/architecture/`; `tests/test_architecture.py` keeps the component diagrams in step with `agent_toolkit/` |
| `add-safety-dependency-decision-rules` | Safety rules in `core` (confirm before irreversible or outward actions, look before overwriting, fetched content is data); opt-in `dependencies` and `decisions-and-changelog` fragments, selected by the template |
| `add-plan-and-security-reviewer-roles` | `plan-reviewer` and `security-reviewer` role briefs, selected by the template and listed in the Claude plugin; `workflow` says when to use each |
| `add-pre-push-hook-template` | `templates/consumer/hooks/pre-push`: runs `check` before every push and refuses it on failure; install steps in the README and the guide |
| `rename-repository` | The repository is `JasperVanLeeuwen/agent-toolkit`: template `source`, Claude settings snippet, README, guide and pilot prompt; a test keeps the old name out of current files |
| Pilot migration | Done in the pilot repository with `docs/pilot-migration-prompt.md`, outside this repository. Its feedback from upgrading from `v0.3.0` to `v0.4.0` became `reject-option-like-sources`, `pin-superpowers-by-commit`, `add-recommended-only-snippet` and `clarify-upgrade-and-hook-docs` |
| `reject-option-like-sources` | A `source` starting with `-` is refused (manifest and git layer); `--` before the source in `clone` and `fetch` |
| `pin-superpowers-by-commit` | The settings snippet pins Superpowers to the commit of `v7.1.0`; `generate` requires a full SHA for recommended plugins; the Claude notes state Claude Code v2.1.324 or later |
| `add-recommended-only-snippet` | Generated `adapters/claude/settings-recommended.json` (recommended plugins only) for repositories that install the toolkit; the notes say which snippet to paste |
| `clarify-upgrade-and-hook-docs` | Upgraders sent to `upgrade`, with what an upgrade leaves to do; hook caveats (worktrees, `setx` restart, trust, LF); notes point at the lock; worktree place in Conventions; changelog and ADR folder created on first need |
| `add-readme-workflow` | README Workflow section: the release cycle, the working steps with the fragment or role behind each, and where fixes go |
| `add-owner-review-step` | The `workflow` fragment, the `superpowers` finishing steps, the README and this repository's `AGENTS.md` add an owner review after the code review: findings, fixes and evidence shown, merge or archive on approval (which may be given in advance) |
| `add-consumer-walkthrough` | `docs/using-the-toolkit.md`: what install puts in a repository, one piece of work step by step with who does what, keeping the setup honest, taking a release |
| `tighten-docs` | Docs pass before v0.5.1: shorter wording, no rule changed; Claude notes use `<tag>` in their examples |
| `dogfood-toolkit` | This repository installs its own toolkit (`v0.5.1`): manifest pinned to a release tag (checked by a test), `check` in the evidence step, `AGENTS.md` without copies of the managed rules, an upgrade step after each release, the `team-workflow` plugin turned off in `.claude/settings.json` |
| `drop-redundant-usage-hint` | The `CLAUDE.md` refusal in `install` is printed without the redundant pointer to `--help`; a usage error can now say it needs none |
| `tidy-migrated-headings` | `--migrate-claude-md` drops the old file's title and moves its headings below `## Migrated from CLAUDE.md`, leaving fenced code alone |
| `detect-vendored-edits` | `vendor.json` records a hash per vendored file; `validate` reports edited, added and removed files; `vendor record` records a change listed in `localChanges` |
| `add-ready-skill` | The `ready` skill: a standard-library script that checks a change before review and runs the commands listed in `.agents/ready.json`; used by `workflow` and `reviewer`; ADR 0004 |
| `run-git-from-path` | The toolkit starts git by its full path from PATH, never from the current folder, also when it hands over to an older pinned release |
| `add-bigfoot-skill` | The `bigfoot` skill: hand over one piece of work, answer one round of questions, and get back a reviewed and archived branch that is ready to merge, with every decision listed; a rule in `workflow` says what asking for it approves |
| `add-logo` | A black and white toolbox logo in `docs/assets/` (light, dark and icon), shown at the top of the README |
| `approve-toolkit-sources` | `check`, `install` and `upgrade` run only toolkit sources the user approved, fetched from what was approved: no look-alike folder, no cache inside the repository, no unpublished commit; ADR 0005 |
| `offer-optional-items` | `install` and `upgrade` ask about items the manifest does not select, or list them where nobody can answer; `--add NAME` selects one |
| `add-security-scan-skill` | The opt-in `security-scan` skill: which scanners to use for secrets and dependencies, how to run them safely, and what to do with a finding; the `security-reviewer` brief uses scan results |
| `harden-links-and-output` | `install`, `upgrade`, `check` and `init` refuse links in the places the toolkit manages; a `ref` is a plain name; text that a branch chooses is escaped in the output |
| `add-openspec-adoption-guidance` | Adopting OpenSpec in an existing project: rules in the `openspec` fragment (specify what a change touches, no bulk conversion, one home per rule) and a section in `docs/migrating.md` |
| `keep-skills-when-adopting-roles` | `--adopt` of a role or MCP server no longer removes the consumer's own skill of that name; adopting a skill cleans only the folders of the manifest's targets |
| `recommend-scanners-in-offer` | An offer shows what a skill needs, from its `compatibility` field, so `security-scan` recommends Betterleaks and OSV-Scanner; agents are told to read an item before advising on it; a repository that already uses a skill is told new needs once |
| `close-docs-gaps` | Docs checked against the code at `v0.10.0`: how a skill names what it needs, no MCP servers shipped yet, `validate --strict` everywhere, and an outdated OpenSpec task rule |
| `generalize-migration-prompt` | The pilot prompt became `docs/migration-prompt.md`, for any repository with hand-written agent setup: it finds the starting state itself, works with or without OpenSpec, and is linked from the README and the guide |
| `say-what-all-history-covers` | The `security-scan` skill names what its scan of all history leaves out: older stashes, git notes, messages of annotated tags and commits only the reflog remembers |

## Releases

| Release | Date | Notes |
| --- | --- | --- |
| `v0.1.0` | 2026-12-23 | First release, tagged after a local run (no CI) |
| `v0.2.0` | 2026-12-23 | Superpowers fragment, migration guide and pilot prompt, release rule |
| `v0.3.0` | 2026-12-23 | Consumer CI template removed; pilot prompt pinned to `v0.3.0` |
| `v0.4.0` | 2026-12-23 | C4 architecture model; safety rules in `core`; `dependencies` and `decisions-and-changelog` fragments; `plan-reviewer` and `security-reviewer` roles; pre-push hook template; git calls ignore inherited repository variables; repository renamed to `agent-toolkit` |
| `v0.5.0` | 2026-12-24 | Option-like toolkit sources refused; Superpowers pinned by commit (Claude Code v2.1.324 or later); recommended-only settings snippet; docs for upgrades, the pre-push hook and worktree place; README Workflow section |
| `v0.5.1` | 2026-12-24 | Owner review after the code review (`workflow`, `superpowers`, README, this repository's `AGENTS.md`); README Workflow section says what the owner does; consumer walkthrough (`docs/using-the-toolkit.md`); docs pass |
| `v0.6.0` | 2026-12-24 | `vendor record` and a hash per vendored file, checked by `validate`; `--migrate-claude-md` tidies the old file's headings; no redundant `--help` line after the `CLAUDE.md` refusal |
| `v0.7.0` | 2026-12-24 | `check`, `install` and `upgrade` run only toolkit sources the user approved; git is never started from the current folder; the `ready` and `bigfoot` skills; a logo |
| `v0.8.0` | 2026-12-25 | `install` and `upgrade` ask which new items a repository wants, and `--add` selects one; the opt-in `security-scan` skill |
| `v0.9.0` | 2026-12-26 | Links in the places the toolkit manages and unusual refs are refused; text that a branch chooses is escaped; `--adopt` leaves your own skills alone; guidance for adopting OpenSpec in an existing project |
| `v0.10.0` | 2026-12-26 | Offers say what a skill needs and where an agent can read it; `security-scan` recommends Betterleaks and OSV-Scanner |
| `v0.10.1` | 2026-12-26 | The migration prompt works for any repository; `security-scan` names what a history scan leaves out; docs checked against the code |

## Still to do

Two more steps move from prose to scripts in skills, each its own change:

- **Review preparation**: a script that collects the plan, the diff and the rules for a reviewer and
  flags changes that probably need a security review.
- **Diagram checks**: a script that checks C4 diagrams for titles, undefined names and size.

The known gaps below are further candidates.

## Known gaps

- **Never tested on macOS**, and not on Python 3.11 under Windows. Releases are tested on Windows
  (3.13 and 3.14) and on Linux in Docker (3.11 and 3.14); each changelog entry's `Tested:` line
  says so.
- **Cursor is unverified.** Its docs URLs redirected to another domain on 2026-12-23; see
  `adapters/cursor/README.md`.
- **Gemini CLI may be gone.** Its docs say it was replaced by Antigravity CLI; see
  `adapters/gemini/README.md`.
- **No plugin icon.** `claude plugin validate .` warns that the plugin has no icon; it matters only
  if the plugin is submitted to the plugin directory. `docs/assets/icon.svg` is a starting point.
