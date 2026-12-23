# Changelog

Each release lists what was added, changed and removed, and any migration notes
for consumer repos. Versions follow semantic versioning; consumer repos pin a tag.

## Unreleased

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
