# Proposal: prepare v0.1.0

## Why

The toolkit's behaviour is built: `install`, `check`, `validate`, `vendor`, `generate` and MCP
support. It still cannot be released, for four reasons:

- Nothing is on GitHub, so the consumer manifest template pins a ref that does not resolve.
- There is no record of why the design is the way it is.
- A consumer has no command to start a manifest or to move its pin.
- No CI proves the code works on macOS, or on Python 3.11 on Windows.

The pilot migration needs a real `v0.1.0` tag to pin, so this release must come first.

## What Changes

- **`init`**: writes a starting `.agents/toolkit.json` from the running toolkit's
  `templates/consumer/toolkit.json`. `--source` and `--ref` override the template's values.
  `init` refuses to overwrite an existing manifest.
- **`upgrade <ref>`**: moves the manifest's `ref` and reinstalls, as one step. When `install`
  refuses or fails, the manifest is left byte-for-byte as it was. `--dry-run` shows the whole
  upgrade and changes nothing.
- **Consumer CI template** in `templates/consumer/ci/`: a GitHub Actions workflow that fetches the
  pinned toolkit ref with git and runs `check`. It has no install step.
- **Toolkit CI**: `.github/workflows/ci.yml` runs `python -m unittest` and `validate --strict` on
  Windows, macOS and Linux, each with Python 3.11 and the latest Python. It has no install step.
- **`validate`**: fails when the manifest template's `ref` is not `v<project.version>`. A release
  then never ships a template that pins a different release.
- **Docs**:
  - ADRs 0001 (neutral core with thin adapters), 0002 (Python standard library only) and 0003
    (OpenSpec skills stay out), each with the alternatives the spec names.
  - `README.md` with the sections principle, layout, adoption, upgrading, adding a skill,
    vendoring a skill and adding an adapter, in that order, including the Claude plugin install
    line.
- **Release**:
  - Version `0.1.0` in `pyproject.toml`, and `generate` run again for that version.
  - A `## v0.1.0` CHANGELOG entry and an updated roadmap.
  - After the user approves: push `main`, wait for CI to pass, then tag and push `v0.1.0`.
    Release tags are never moved.

No breaking changes: there are no consumers yet.

## Capabilities

### New Capabilities

- `consumer-init`: how `init` creates a consumer's first manifest.
- `consumer-upgrade`: how `upgrade` moves a consumer's pinned ref and reinstalls as one reviewable
  change.
- `toolkit-release`: how a toolkit release is versioned, tested in CI, recorded in the changelog
  and tagged.
- `toolkit-docs`: the README sections and order, and the architecture decision records.

### Modified Capabilities

- `seed-content`: adds the consumer CI template to the templates the toolkit ships.
- `toolkit-validation`: adds the rule that the manifest template pins the current release.

## Impact

- **New code**: `agent_toolkit/init.py` and `agent_toolkit/upgrade.py`, both registered in
  `cli.py`.
- **Changed code**: one more rule in `validate.py`.
- **Tests**: new test files for `init`, `upgrade` and the release content. The new validate rule
  gets tests in `test_validate.py`.
- **New files**:
  - `docs/adr/0001-*.md`, `0002-*.md`, `0003-*.md`;
  - `templates/consumer/ci/agent-toolkit.yml`;
  - `.github/workflows/ci.yml`.
- **Changed files**:
  - `README.md`, `CHANGELOG.md`, `docs/roadmap.md`;
  - `pyproject.toml` (version);
  - the generated `.claude-plugin/*.json` and `adapters/claude/settings.json`.
- **Outside the repo**: the `main` branch and the `v0.1.0` tag on
  https://github.com/JasperVanLeeuwen/coding, both pushed only after the user approves.
- **Dependencies**: none added. CI uses only `actions/checkout` and `actions/setup-python`.
