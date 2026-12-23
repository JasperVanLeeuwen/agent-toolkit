# Proposal

## Why

The toolkit's content is only useful if every agent can load it, and its two hard rules
(standard library only, ADR 0002; no OpenSpec skills, ADR 0003) only hold if a machine checks
them. `validate` is that check, run in this repo's CI before any content is added.

## What Changes

- Add `agent-toolkit validate [--root DIR] [--strict]`, run in the toolkit repo.
- Skills: frontmatter must follow the Agent Skills specification (name rules, name matches the
  folder, description length, `compatibility` length, `metadata` string-to-string).
- OpenSpec exclusion: a skill named `openspec*` or with `metadata.author: openspec` is an error.
- Role briefs in `roles/*.md`: frontmatter with a valid `name` matching the file name and a
  `description`.
- Links: relative links inside a skill must point at files inside that skill; instruction
  fragments and role briefs must contain no relative links, because they are installed into
  other repos where such links would break.
- Dependencies: `pyproject.toml` declares none, no requirements/lock files exist, and every
  Python source file imports only standard-library modules or `agent_toolkit`/`tests`.
- Vendored content: every entry in `vendor/vendor.json` has a name, local path, source, commit,
  license and local-changes note, and its path exists.
- Warnings, which `--strict` turns into failures: descriptions under 40 characters or not saying
  when to use the skill, frontmatter fields outside the specification, `SKILL.md` over 500 lines.
- The check that generated adapter manifests match `skills/` is added with the Claude adapter
  change, where those manifests first exist.

## Capabilities

### New Capabilities
- `toolkit-validation`: the `validate` command: which rules it enforces on the toolkit's own
  content and code, how it reports problems, and its exit codes.

### Modified Capabilities

## Impact

- New: `agent_toolkit/validate.py`, `agent_toolkit/markdown_links.py`, `tests/test_validate.py`,
  `tests/fixtures.py` (temporary toolkit trees).
- `agent_toolkit/cli.py` registers `validate`; CI (added later) runs `validate --strict`.
