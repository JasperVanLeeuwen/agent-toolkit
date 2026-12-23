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
