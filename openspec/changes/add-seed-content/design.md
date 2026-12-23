# Design

## Context

`install`, `check` and `validate` exist and work on fixture trees. The repository itself still
has no `skills/`, `instructions/`, `roles/`, `templates/` or `vendor/`. The seed skill comes from
softaworks/agent-toolkit at `3027f20f3181758385a1bb8c022d4041dfb4de84` ("docs: add
CONTRIBUTING.md (#16)", 2026-03-06). The skill folder there has `SKILL.md`, `README.md` and three
files in `references/`. It has no license file; the repository root has an MIT `LICENSE`
("Copyright (c) 2026 Leonardo Flores"). The skill was read in full before vendoring. It holds
Mermaid C4 guidance and examples, and no scripts or instructions to run anything. `validate
--strict` passes on it unchanged.

## Goals / Non-Goals

**Goals:**
- Vendoring is a command, so a refresh is one reviewable diff, and provenance cannot drift from
  the files.
- MIT compliance: the license notice travels with the files into every consumer.
- Seed content follows the rules `validate` enforces, and this repository's own tests check it.

**Non-Goals:**
- Detecting unrecorded local edits to vendored files in `validate`. `vendor update` to the
  recorded commit shows and undoes them; a stored hash per file can come later if needed.
- Vendoring anything other than whole folders, or tracking a branch automatically.

## Decisions

- **Reuse the install source cache.** `vendor` calls `source.resolve` and `source.snapshot`
  with the same cache folder (`--cache-dir`, `AGENT_TOOLKIT_CACHE` or the per-user default), so
  fetching, offline reuse and line-ending handling are shared and already tested. A local source
  path is made absolute against the toolkit root.
- **Replace, then diff.** The new file set is computed in memory: every file under the subpath
  at the commit, text normalized to LF, plus the root license file when the subpath has none.
  It is compared with the files now in the vendored folder (dotfiles included). The report comes
  from that comparison: a unified diff per changed text file, with `a/` and `b/` paths relative to
  the repository root, then `add`, `update` and `remove` lines. `vendor add` lists files rather
  than printing their full text. Writing happens only after every check passes, so a refusal
  writes nothing.
- **Dispatch by hand.** `vendor add` and `vendor update` each get their own `ArgumentParser`
  (`prog="agent-toolkit vendor add"`). This avoids argparse subparsers, which would bypass the
  `UsageError` behaviour of the toolkit's parser class.
- **Exit codes.** Bad arguments, unknown names, a missing subpath and unsafe paths are usage
  errors (2). An unknown ref and git failures are environment errors (3), as in `install`.
  Recorded local changes without `--force` are a refusal (1), like a failed check: the command
  was right but the state needs a decision.
- **`--commit` takes any ref.** Tags and branches are resolved, and the recorded value is always
  the full 40-character commit ID, so `vendor.json` never points at something that can move.
- **License detection** uses one rule, shared by `vendor` and `validate`:
  `(LICEN[CS]E|COPYING)` followed by nothing, `.` or `-` and anything, ignoring case.
- **Instruction fragments** are short and imperative. They use `##` headings because the
  consumer's `AGENTS.md` owns the `#` title. `core` covers what every consumer needs whatever else
  it selects: generated files and the managed block, where repo facts go, no secrets, and the
  evidence rule. The other fragments are opt-in by topic. No fragment names a product; how a given
  tool follows a rule (Superpowers for Claude) goes in that tool's adapter notes in a later change.
- **Reviewer brief** has only `name` and `description` in its frontmatter, the fields every
  target accepts (Claude subagents need only those). Its body is the reviewer's prompt.
- **Templates.** `templates/consumer/AGENTS.md` ends with an empty marker pair, so `install` puts
  the block in a known place. Its headings ask for the facts the consumer owns. The comment
  under each says what goes there and is meant to be replaced. `templates/consumer/toolkit.json`
  selects every shipped fragment, the C4 skill and the reviewer, for both targets. `validate`
  loads it with the real manifest loader, so the template cannot go stale.

## Risks / Trade-offs

- [Upstream rewrites history or deletes the repository] → The vendored copy and the recorded
  commit stay in this repository; only a refresh needs upstream.
- [The product-name test is a word list] → It catches the common case of a fragment drifting
  into one tool's terms. A review still covers the rest.
- [The copied root license might not cover a subfolder with its own terms] → The subpath's own
  license file wins when there is one. The license's first line is printed on every refresh, and
  `--license` records the SPDX identifier a person checked.
