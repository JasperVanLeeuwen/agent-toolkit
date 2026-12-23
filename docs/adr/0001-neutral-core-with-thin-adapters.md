# 0001. A neutral core with thin adapters

## Status

Accepted, 2026-12-23. First released in v0.1.0.

## Context

Several repositories share the same agent setup: working rules, skills, role briefs and MCP
servers. Before this toolkit, each repository kept its own hand-written copy of that setup, often
twice, once per agent tool. The copies drifted apart. A fix made in one repository never reached
the others. Nothing showed which copy was current.

The setup also has to serve more than one agent tool. Claude Code is in use today, the generic
`.agents/` folder is the emerging shared location, and Codex, Cursor, Copilot and Gemini read
their own paths. Each tool's discovery rules change over time.

## Decision

All content lives once in this repository, in tool-neutral formats:

- Markdown instruction fragments;
- skills in the Agent Skills format (`SKILL.md` with frontmatter);
- role briefs;
- MCP servers in a neutral JSON file.

For each tool, an adapter either points at that content or is generated from it. Adapters hold
no content of their own.

Consumer repositories pin a release tag in `.agents/toolkit.json`. `install` then generates every
toolkit file in the consumer from that pinned commit, marks each file as generated, and records
its hash in a lock file. `check` fails in CI when a generated file differs from the pinned
content. Upgrading is a reviewable change made with `upgrade <ref>`.

Each consumer keeps its own facts (commands, architecture, conventions) in `AGENTS.md`, outside
the managed block.

## Alternatives considered

- **Claude plugins only.** The repository is a Claude plugin marketplace as well, so Claude users
  can install the skills and role agents without `install`. As the only route, it fails on three
  counts:
  - it serves one tool;
  - plugins carry skills and agents but not the `AGENTS.md` instructions that every tool reads;
  - a plugin installed per user is not visible in, or checked by, the consumer repository's CI.

  The plugin stays as an optional extra for Claude users.
- **Per-repo copies.** These are what we had. They need no tooling, but nothing stops them
  drifting. A fix has to be copied by hand into every repository, and into every tool's folder
  within it. This is the problem the toolkit exists to solve.
- **Git submodules.** A submodule pins a commit and is reviewable, but it places the files at the
  submodule path, not where each tool looks for them, so links or copies are needed anyway.
  Submodules also complicate cloning, CI and worktrees. They cannot pick a subset of the content,
  and they cannot merge a managed block into a file the consumer also edits, such as `AGENTS.md`
  or `.mcp.json`.

## Consequences

- A fix lands once and reaches each consumer as an explicit `upgrade`, with a diff and a
  changelog entry.
- Consumers commit generated files. That makes them visible to every tool and to code review,
  and `check` keeps them honest. The cost is churn in diffs on upgrade.
- Supporting a new tool means writing one adapter: notes, and possibly a generator. The content
  stays as it is.
- The toolkit must track each tool's discovery paths. Adapter notes record the source URL and the
  date the docs were checked, and `validate` requires both.
