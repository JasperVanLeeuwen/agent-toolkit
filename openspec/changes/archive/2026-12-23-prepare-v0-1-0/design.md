# Design: prepare v0.1.0

## Context

See `proposal.md` (Why). The relevant parts of the current code:

- **`install`**:
  - It reads the manifest from disk, resolves `manifest.ref` through the git cache, and hands over
    to that ref's own launcher, which reads the same manifest again.
  - The lock's `ref`, the `AGENTS.md` marker and every generated-file marker take their ref from
    `manifest.ref` (`plan.py`).
  - `install` reaches all its refusals before it writes anything: `decide()` raises
    `CheckFailed` before `apply()` runs.
- **`check`**: fails when the manifest's `ref` differs from the lock's.
- **`.gitattributes`**: sets `* text=auto eol=lf`, so a Windows CI checkout gets LF files.
- **Test fixtures**: they pass `-c user.name`, `-c user.email` and `-c core.autocrlf=false` to
  git, so a fresh CI runner needs no git configuration.
- **The remote**: `origin` is https://github.com/JasperVanLeeuwen/coding.git, and nothing has
  been pushed to it from this work.

## Goals / Non-Goals

**Goals:**

- `upgrade` works across toolkit versions. An older toolkit copy can upgrade a consumer to a newer
  ref, because the newer ref's own code does the install.
- The first CI run on GitHub is the first macOS run. A failure there blocks the tag, not the
  merge.

**Non-Goals:**

- Publishing to PyPI, or a pipx or uvx route beyond what `pyproject.toml` already allows.
- A release workflow that tags automatically. Tagging is a deliberate manual step.
- A consumer CI template for systems other than GitHub Actions. The README says the template's
  steps are plain shell and git, and can be copied.
- Showing the changelog between two refs in `upgrade`. It only points to the changelog.
- Fixing the cosmetic duplicate usage line during `install` (a known gap in the roadmap).

## Decisions

### D1. `upgrade` writes the manifest, runs `install`, and restores the manifest on failure

`upgrade` works like this:

1. It parses its arguments and reads the manifest's bytes.
2. It writes the manifest with the new `ref`.
3. It calls `install.run` in-process, with the options it was given.
4. It restores the original bytes in a `finally` block when any of these happen: `install`
   raises, `install` returns nonzero, or the run is `--dry-run`.

Since `install` refuses before it writes, a refused upgrade leaves the repo exactly as it was.
`install` reads the new ref from disk, so the handover runs the new ref's own `install`, even when
an older toolkit copy started the command.

*Alternative: an `install --ref` override, with the manifest written only after success.* This
was rejected for two reasons:

- `plan.py` takes the lock and marker refs from the manifest, so the override would have to run
  through planning.
- After a handover the new ref's code would also need the flag. Any old ref without it would
  break.

The write-then-restore approach needs nothing from the target ref beyond a working `install`.

### D2. Only the `ref` value is changed in the manifest text

The edit is shared by `init` and `upgrade`, as `set_json_string(text, key, value)`:

1. Find each match of `"<key>"\s*:\s*"<JSON string>"`.
2. Pick the match whose replacement, parsed with `json.loads`, equals the original object with
   only that key changed. The new value is written with `json.dumps`, so it is escaped.
3. If no match qualifies, or more than one does, fall back to `json.dumps(indent=2)` with the
   file's own line endings, and print a note that the file was reformatted.

This keeps the consumer's layout: compact lists, CRLF and key order. The `json.loads` check makes
the edit safe even when a list item happens to be the word `ref`.

### D3. `init` copies the running toolkit's own template

`init` reads `templates/consumer/toolkit.json` beside the running code (`TOOLKIT_ROOT`). It
applies `--source` and `--ref` with the D2 helper, writes the result with LF line endings, and
checks the result with `load_manifest` before writing. It needs no git and no network.

- The new `validate` rule makes the template pin the release it ships in. So running `init` from
  a checkout of `v0.1.0` pins `v0.1.0`.
- A copy with no templates, such as a pipx install, stops with exit 3 and points to a checkout.

*Alternative: fetch the template from the source at the ref.* This was rejected because it would
duplicate `install`'s fetch work for one small file. And `--ref` already allows any pin: when the
template selects something that ref lacks, `install` names it.

### D4. Consumer CI template: shell and git only, works for any ref

`templates/consumer/ci/agent-toolkit.yml` has one job on `ubuntu-latest`:

1. `actions/checkout`.
2. Read `source` and `ref` from the manifest with a `python3 -c` one-liner, using `json`.
3. Fetch the ref into `$RUNNER_TEMP`, with `git init`, then `git fetch --depth 1 <source> <ref>`,
   then `git checkout FETCH_HEAD`. This works for a tag, a branch or a full SHA. `git clone
   --branch` does not take a SHA.
4. Run `python3 <checkout>/agent-toolkit.py check`, with `AGENT_TOOLKIT_CACHE` under
   `$RUNNER_TEMP`.

It uses the runner's `python3`, which is 3.12 on `ubuntu-24.04`. A runner image with an older
Python makes the launcher print its own exit-3 message.

*Alternative: `actions/setup-python`.* Not needed, and every added action is one more pin to keep
current.

### D5. Toolkit CI matrix

`.github/workflows/ci.yml` runs on `push` and `pull_request`:

- matrix `os: [ubuntu-latest, windows-latest, macos-latest]` and `python: ["3.11", "3.x"]`, with
  `fail-fast: false` so one failure doesn't hide the others;
- `actions/checkout` and `actions/setup-python`, at their current major versions, checked when the
  file is written;
- then `python -m unittest` and `python agent-toolkit.py validate --strict`.

OpenSpec validation is not run in CI, because it needs an npm install.

### D6. Release content is checked by tests, not by `validate`

`tests/test_release.py` checks this repository's own release content in place, the way
`test_seed_content.py` does:

- the order of the README headings;
- the ADR files and their headings;
- the CI workflow's matrix, and that it runs no installer;
- that `CHANGELOG.md` has a section for the `pyproject.toml` version;
- the consumer CI template's text.

`validate` is for content that consumers and contributors change all the time. The README and
ADRs change rarely, and a failing unit test is enough there. The one rule that guards a release
mistake, the template's ref, is in `validate`, because `validate --strict` is the release gate.

### D7. Release order and push safety

The steps are: merge into `main` locally, archive, and run the tests again. Then ask the user. On
approval:

1. Run `git ls-remote origin` first. If the remote `main` has commits that are not in the local
   `main`, stop and ask.
2. Push `main` and watch the CI run with `gh run watch`.
3. Only when every job passes, create the annotated tag `v0.1.0` on that commit and push the tag.

If CI fails, fix it on a new worktree branch and repeat. The tag waits.

## Risks / Trade-offs

- **[The process is killed between writing the manifest and restoring it in `upgrade`]**: the
  manifest would pin the new ref while the files are old. Mitigation: `check` reports the
  manifest and lock mismatch, and `git checkout .agents/toolkit.json` undoes it. The `finally`
  block covers Ctrl-C.
- **[`install` fails partway through writing files, such as on a full disk]**: some files would
  be new while the manifest has been restored. Mitigation: this is the same as a failed `install`
  today; `check` flags it, and git restores it.
- **[The consumer CI template can't be run by the tests]**: the rule is "only git" for code, so
  the tests can't run bash. Mitigation: the tests check its text, and its first real run is the
  pilot migration's CI. A fix there is a patch release of the template.
- **[macOS or Python 3.11 on Windows fails in CI]**: this has not been tested before. Mitigation:
  CI runs before the tag, and fixes land before `v0.1.0`.
- **[The remote repository has old content]**: Mitigation: `ls-remote` is checked before any
  push, and the push is never forced without asking.

## Migration Plan

There are no consumers yet, so nothing migrates. Rollback:

- **Before the tag**: revert on `main`.
- **After the tag**: a patch release. The tag never moves.

## Open Questions

- The current major versions of `actions/checkout` and `actions/setup-python`. These are checked
  against their release pages when the workflows are written.
- Whether `/plugin marketplace add` takes a ref for a GitHub source. This is checked in the Claude
  Code docs when the README is written. If it doesn't, the README points to the settings snippet,
  which pins the ref.
