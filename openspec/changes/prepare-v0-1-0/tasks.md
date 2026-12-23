# Tasks

## 1. Shared manifest edit

- [x] 1.1 Write failing tests for `set_json_string` (in `tests/test_manifest.py`). Cases:
  - a value is replaced in place, keeping the layout;
  - CRLF line endings are kept;
  - escaping is correct;
  - a list item named `ref` is left alone;
  - an unparseable match falls back to `indent=2` with a reformat note.

  Verify the tests fail.
- [x] 1.2 Implement it in `agent_toolkit/manifest.py` and verify the tests pass.

## 2. `init`

- [x] 2.1 Write failing tests in `tests/test_init.py`. Cases:
  - it writes the template;
  - `--source` and `--ref` overrides work, and a blank value gives exit 2;
  - `--manifest` works;
  - an existing manifest is refused with exit 2, unchanged, and the message names `upgrade`;
  - no other file is written;
  - a toolkit copy with no template exits 3;
  - running `install` straight after `init` against a local toolkit repo succeeds.

  Verify the tests fail.
- [x] 2.2 Implement `agent_toolkit/init.py` and register it in `cli.py`. Verify the tests pass
  and that `--help` lists `init`.

## 3. `upgrade`

- [x] 3.1 Write failing tests in `tests/test_upgrade.py`, using two tags in a fixture toolkit.
  Cases:
  - an upgrade gives a new lock, new files and a passing `check`;
  - upgrading to the same ref behaves like `install`;
  - a hand-edited file gives exit 1 and leaves the manifest unchanged;
  - an unknown ref gives a nonzero exit and leaves the manifest unchanged;
  - a CRLF manifest with a custom layout changes only in `ref`;
  - `--dry-run` changes no file;
  - `--adopt` is passed on to `install`;
  - a missing ref gives exit 2;
  - the handover to the new ref's launcher happens.

  Verify the tests fail.
- [x] 3.2 Implement `agent_toolkit/upgrade.py` (design D1) and register it in `cli.py`. Verify
  the tests pass.

## 4. Template ref rule

- [x] 4.1 Write failing tests in `tests/test_validate.py`: the manifest template pins
  `v<version>`, a mismatch is reported naming both refs, and a matching ref gives no error.
  Verify the tests fail.
- [x] 4.2 Implement the rule in `validate.py`. Verify the tests pass. `validate` on this repo
  stays red until 6.1 bumps the version, so do 4.2 and 6.1 in the same commit.

## 5. CI

- [ ] 5.1 Check the current major versions of `actions/checkout` and `actions/setup-python` on
  their release pages, and record them in the workflow comments.
- [ ] 5.2 Write failing tests in `tests/test_release.py` for both workflow files:
  - the toolkit workflow's OS and Python matrix, its two commands, and no installer;
  - the consumer template reads the manifest, uses `git fetch --depth 1` and `FETCH_HEAD`, runs
    `check`, and has no installer.

  Verify the tests fail.
- [ ] 5.3 Write `.github/workflows/ci.yml` and `templates/consumer/ci/agent-toolkit.yml` (design
  D4 and D5). Verify the tests pass.

## 6. Version, docs and changelog

- [x] 6.1 Bump `pyproject.toml` to `0.1.0` and run `generate`. Verify `validate --strict` passes
  and `claude plugin validate .` has no new warnings.
- [ ] 6.2 Write failing tests in `tests/test_release.py`:
  - the README's first seven `##` headings, in order;
  - the Adoption section names `/plugin marketplace add` and
    `/plugin install team-workflow@agent-toolkit`;
  - the ADRs 0001 to 0003 exist with the five headings and the named alternatives;
  - `CHANGELOG.md` has a `## v<version>` section.

  Verify the tests fail.
- [ ] 6.3 Check the Claude Code docs for the `/plugin marketplace add` syntax and whether it takes
  a ref. Then write `docs/adr/0001` to `0003` and `README.md`. Verify the tests pass and every
  README command matches the CLI's `--help`.
- [ ] 6.4 In `CHANGELOG.md`, move `## Unreleased` to `## v0.1.0 - 2026-12-23` with `init`,
  `upgrade`, the CI files and the template rule, and keep an empty `## Unreleased`. In
  `docs/roadmap.md`, mark `add-mcp` and this change done and update the known gaps. Add `init`
  and `upgrade` to the command table in `AGENTS.md`. Verify `validate --strict` passes.

## 7. Evidence

- [ ] 7.1 Run `python -m unittest` and `validate --strict` on Windows (3.14 and 3.13) and in
  Docker on Linux (3.11 and 3.14). Run `openspec validate prepare-v0-1-0 --strict` and `claude
  plugin validate .`. Try `init`, `install`, `upgrade` and `check` by hand in a scratch consumer
  against a local clone.

## Workflow follow-up

- Code review, then merge into `main`, archive and sync the specs, and run the tests again on
  `main`.
- Ask the user before anything leaves this machine.
- On approval:
  1. Run `git ls-remote origin` and stop if the remote `main` has commits that are not local.
  2. Push `main` and watch CI with `gh run watch`.
  3. When every job passes, create the annotated tag `v0.1.0` and push it.
  4. Never move the tag.
