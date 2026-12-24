# 0002. Python standard library only

## Status

Accepted, 2026-12-23. First released in v0.1.0. Amended by
[ADR 0004](0004-skill-scripts-run-listed-commands.md) for scripts shipped in skills.

## Context

The tooling runs in many places:

- on developers' machines under Windows, macOS and Linux;
- in each consumer's CI;
- in git hooks.

It is run from a checkout of a pinned tag, so whatever it needs must be present wherever that
checkout lands, with no setup step that can fail, drift or pull in a supply-chain risk.

The work itself is small but exact:

- parse a small subset of YAML frontmatter;
- read and write JSON;
- hash files;
- normalize line endings;
- call git.

## Decision

The toolkit is written in Python 3.11 or later using only the standard library, at runtime and in
tests:

- tests run with `python -m unittest`;
- `pyproject.toml` has `dependencies = []` and no optional or grouped dependencies;
- `validate` fails if any appear;
- git is the only outside program the code calls, always with an argument list, never through a
  shell.

The YAML needs are met by our own small parser. It accepts only the subset that skills use and
rejects anything else with the line number. It never guesses.

## Alternatives considered

- **Shell scripts.** They have no runtime to install on macOS and Linux, but Windows needs a
  separate PowerShell version or Git Bash. JSON handling, hashing and careful text processing are
  fragile in shell, and testing would need a framework of its own. Two implementations would
  drift.
- **Node.js.** It handles JSON well and has a large ecosystem. But it is not present by default
  in many places the toolkit runs, and the ecosystem's value comes through npm packages, which
  bring a lock file, an install step and supply-chain exposure. An early version of this toolkit
  started in Node and was replaced before release.
- **Python with PyPI packages** (for example PyYAML and pytest). Fewer lines of our own code. But
  every consumer and CI job would need a virtual environment or `pip install` before the first
  command, and the pinned tag would no longer fully describe what runs. Full YAML is also more
  than we need, and accepting it would let skills use constructs other tools cannot read.

## Consequences

- Consumers run `python <checkout>/agent-toolkit.py <command>` with any Python 3.11+, with
  nothing to install. CI needs only a checkout and Python.
- We maintain a frontmatter parser and a small amount of code that a package would otherwise
  provide. Its tests are part of the suite.
- Features from Python versions newer than 3.11 are off limits. Every release is tested on 3.11
  to enforce this, and its changelog entry records the run.
- The optional `pipx`/`uvx` route works through `pyproject.toml`'s build metadata. It is not the
  supported way to run the toolkit, and `init` needs a checkout because it reads the templates.
