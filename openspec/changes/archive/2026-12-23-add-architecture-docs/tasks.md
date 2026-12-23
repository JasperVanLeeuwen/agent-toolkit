# Tasks

## 1. Context, containers and the index

- [x] 1.1 Write the failing tests in `tests/test_architecture.py`. They check that `c4-context.md` and `c4-containers.md` exist with a `mermaid` block starting `C4Context` and `C4Container`, that every Mermaid block under `docs/architecture/` has a `title` line, that `docs/architecture/README.md` links to every `c4-*.md`, and that every relative link under `docs/architecture/` resolves (using `agent_toolkit.markdown_links`). Verify: `python -m unittest tests.test_architecture` fails because the folder is missing.
- [x] 1.2 Write `docs/architecture/c4-context.md` with the people and external systems in design.md, and prose that names the agent tools behind the single box and links ADR 0001. Verify: its context test passes.
- [x] 1.3 Write `docs/architecture/c4-containers.md` with the containers in design.md (CLI, content, templates, generated plugin files, vendor provenance, CI, per-user git cache) and its externals. The prose says why `tests/` and `docs/` are left out and links each container to its folder. Verify: its container test passes.
- [x] 1.4 Write `docs/architecture/README.md`, the index: what each diagram shows, outermost first, and that diagrams describe what exists. Verify: `python -m unittest tests.test_architecture` passes.

## 2. Component diagrams

- [x] 2.1 Add the failing module-coverage test. The `.py` labels of `Component(...)` lines in `c4-components-*.md` must equal the `agent_toolkit/` modules minus `__init__.py` and `__main__.py`, and the failure names each missing or stale module. Verify: it fails and lists all 21 modules.
- [x] 2.2 Write `docs/architecture/c4-components-consumer-commands.md` (`cli`, `init`, `install`, `upgrade`, `check` and their helpers, `args`/`errors` in a "used by every command" boundary). Every `Rel` matches a real import. Verify: the coverage failure shrinks to the maintainer-only modules.
- [x] 2.3 Write `docs/architecture/c4-components-maintainer-commands.md` (`cli`, `validate`, `generate`, `vendor` and their helpers). Every `Rel` matches a real import. Link both component files from the index. Verify: `python -m unittest tests.test_architecture` passes, and each diagram has fewer than 20 elements.
- [x] 2.4 Prove that the test catches drift. Temporarily rename a label, for example `plan.py` to `plans.py`, and watch the test fail and name both. Then revert. Verify: the failure output, then the test passes again.

## 3. Dynamic diagram

- [x] 3.1 Extend the type test so `c4-dynamic-install.md` must hold a `C4Dynamic` block. Verify: it fails.
- [x] 3.2 Write `docs/architecture/c4-dynamic-install.md` with the eight numbered steps in design.md. Its prose says how `check` differs (manifest against lock first, the locked commit, no `CLAUDE.md` choice, compares instead of writing), and that `upgrade` sets the ref and then runs this flow. Link it from the index. Verify: `python -m unittest tests.test_architecture` passes.

## 4. Contributor rules and docs

- [x] 4.1 Add the failing test: `AGENTS.md` names `docs/architecture/` in its "How to work" section and in its layout block. Verify: it fails.
- [x] 4.2 Add the rule to `AGENTS.md` "How to work": a change that adds, removes or renames a module, container or external system, or changes a relationship the diagrams show, updates `docs/architecture/` in the same change. Also add `docs/architecture/` to its layout block. Verify: the test passes.
- [x] 4.3 Update the README Layout line for `docs/` to name `docs/architecture/`. Verify: `tests.test_release` still passes.
- [x] 4.4 Add a line under `## Unreleased` in `CHANGELOG.md` (no migration: consumers are not affected). Verify: by reading it.

## 5. Integration

- [x] 5.1 Render every diagram in a Mermaid preview, or on GitHub after pushing the branch, and fix overlapping labels with `UpdateLayoutConfig`/`UpdateRelStyle`. Verify: each diagram renders without an error and every label is readable.
- [x] 5.2 Run `python -m unittest`, `python agent-toolkit.py validate --strict` and `openspec validate add-architecture-docs --strict`. Verify: all three pass, with their output shown.

## Workflow follow-up

- Get a code review (`roles/reviewer.md`) that checks each diagram against the code.
- Archive the change, which updates `openspec/specs/toolkit-docs/spec.md`, then merge the worktree branch into `main`.
