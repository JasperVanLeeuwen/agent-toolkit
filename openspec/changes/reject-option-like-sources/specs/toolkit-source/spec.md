# Spec Delta

## ADDED Requirements

### Requirement: Source is never passed to git as an option
The toolkit SHALL refuse a source that starts with `-` before it calls git, whatever the source
came from (manifest, `vendor.json` or the command line). It SHALL put `--` before the source in every git
command that takes it as a positional argument.

#### Scenario: Option-like source from any caller
- **WHEN** the toolkit is asked to fetch from `--upload-pack=touch x://host/repo`
- **THEN** it fails with a usage error naming the source, and no git command receives it
