# Design

## Context

The CLI and frontmatter parser exist (`openspec/specs/cli`, `openspec/specs/skill-frontmatter`).
The toolkit tree has no skills, roles or instructions yet; they arrive in a later change, so this
change is tested entirely against temporary fixture trees. Agent Skills rules were checked against
https://agentskills.io/specification on 2026-12-23.

## Goals / Non-Goals

**Goals:**
- Each rule is a small function `check_<area>(root) -> list[Problem]`, so later changes (MCP
  definitions, adapter manifests) add a check without touching the others.
- Every problem is precise enough to fix without reading code: path, line when known, rule.

**Non-Goals:**
- Validating consumer repos. That is `check`, in a later change.
- Checking the Claude plugin manifests and `mcp/servers.json`; those checks arrive with the
  changes that create the files.

## Decisions

- **`Problem(path, line, severity, message)` and one report.** All checks run; problems are
  sorted by path and line and printed together, so one CI run shows everything. Alternative:
  stop at the first error; rejected because fixing content one error per CI run is slow.
- **Severities: error and warning.** Hard rules from the Agent Skills specification and the ADRs
  are errors. The specification's "should" guidance (descriptions that say when to use the skill,
  `SKILL.md` under 500 lines) and fields outside the specification are warnings; `--strict`
  makes them fail, and this repo's CI uses `--strict`. Fields outside the specification are only
  warnings because some tools add their own (Claude's `disable-model-invocation`), but the neutral
  core should not rely on them.
- **Toolkit detection.** `validate` refuses (exit 2) unless `pyproject.toml` has
  `project.name = "agent-toolkit"`, so running it in a consumer repo by mistake gives a clear
  message instead of a list of false problems.
- **Markdown links with a small scanner, not a markdown library.** Fenced code blocks (``` and
  ~~~) and inline code spans are blanked out first, keeping line numbers; then inline links,
  images and reference definitions are matched. Targets with a URL scheme, `//`, or only a
  `#fragment` are ignored; `#fragment` and `?query` are stripped and `%XX` decoded before the path
  is resolved against the file's folder.
- **Relative links forbidden in fragments and roles.** Fragments are concatenated into a
  consumer's `AGENTS.md` and roles are copied to `.agents/roles/` and `.claude/agents/`, so no
  relative path is right in every place they land. Content refers to consumer paths in code spans
  instead.
- **Imports via `ast`.** Every `*.py` outside hidden folders is parsed; for `import x.y` and
  `from x import y` (absolute imports only) the top-level name must be in
  `sys.stdlib_module_names`, or be `agent_toolkit` or `tests`. A file that does not parse is an
  error. Alternative: a regex over source; rejected because it misreads strings and comments.
- **vendor.json shape.** `{"vendored": [{"name", "path", "source", "subpath", "commit", "license",
  "localChanges": [...]}]}`. `subpath` (the folder inside the source repo) is optional here and
  used by the vendor updater later.

## Risks / Trade-offs

- [`sys.stdlib_module_names` differs between Python versions] → The toolkit targets 3.11+ and
  CI runs `validate` on 3.11 and the newest Python, so a module missing in either fails there.
- [The "when" heuristic misfires on a good description] → It is a warning, not an error; reword
  the description to say when to use the skill, as the specification asks.
