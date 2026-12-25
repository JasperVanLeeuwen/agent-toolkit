# Proposal

## Why

Good open source scanners find leaked secrets and vulnerable dependencies, but the toolkit gives agents
no guidance on using them. An agent left to itself may install a tool unasked, print a live secret into
its own context, silence a finding to get a check to pass, or start upgrading packages that have nothing
to do with its task. The owner wants consumers to be able to use scan results in agent work.

## What Changes

- New skill `security-scan`: a `SKILL.md`, without scripts, that says how to choose a scanner, run it
  safely, judge each finding and act on it.
- It suggests one scanner for secrets (Betterleaks) and one for dependencies (OSV-Scanner), with links to
  their documentation and the date it was checked. A repository's own scanners come first.
- A secrets scan limited to the branch can be listed in `.agents/ready.json`, which already runs any
  command. A dependency scan is not, because it also fails on findings the branch did not cause.
- Findings that were there before the branch are reported to the owner and do not block the review. A
  leaked secret always stops the work, whatever its age.
- `roles/security-reviewer.md` tells the reviewer to use scan results as input, not as the review.
- The skill is opt-in: `templates/consumer/toolkit.json` does not select it.

Out of scope: shipping, installing or updating scanners; a script that runs them or converts their
output; scanning code for insecure patterns, containers or infrastructure; scheduled scans and CI; and
using a scanner in this repository.

## Capabilities

### New Capabilities
- `security-scan`: how an agent chooses, runs and acts on secret and dependency scanners.

### Modified Capabilities
- `seed-content`: the toolkit ships the opt-in `security-scan` skill, and the security reviewer uses scan
  results.
- `toolkit-docs`: the README and the walkthrough say what the skill does and how to turn it on.

## Impact

- New: `skills/security-scan/SKILL.md`, `tests/test_security_scan.py`.
- Changed: `roles/security-reviewer.md`, `README.md`, `docs/using-the-toolkit.md`, `CHANGELOG.md`,
  `docs/roadmap.md`, `tests/test_seed_content.py`, `tests/test_release.py`, `tests/test_walkthrough.py`.
- No change to `agent_toolkit/`, to `ready`, or to the architecture model.
- No new dependency for the toolkit. A consumer who uses the skill installs the scanners themselves.
- Consumers: nothing breaks. Those who want it add `security-scan` to `skills` and run `install`.
