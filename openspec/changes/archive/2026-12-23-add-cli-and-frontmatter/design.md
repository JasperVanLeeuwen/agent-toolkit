# Design

## Context

Empty repo apart from the scaffold. ADR 0002 (standard library only) applies; see proposal.md.
Later changes add commands, so adding one must be a small, testable step.

## Goals / Non-Goals

**Goals:**
- Commands are plain functions `run(ctx) -> int` with `ctx = Context(argv, cwd, env, stdout,
  stderr)`, so tests call them in-process without starting a subprocess.
- The launcher is safe to parse on any Python and reports the version problem itself.

**Non-Goals:**
- Writing YAML. The toolkit never rewrites frontmatter; it inserts its generated-file marker
  after the closing `---` using the body offset, so the original frontmatter text survives.
- Full YAML 1.2. Only the subset in the spec.

## Decisions

- **Launcher at the repo root, package beside it.** `agent-toolkit.py` uses only syntax that
  Python 2.7 and 3.x can parse, checks `sys.version_info`, puts its own folder first on
  `sys.path` and calls `agent_toolkit.cli.main()`. This lets consumers run
  `python <checkout>/agent-toolkit.py` with no install step. `python -m agent_toolkit` (via
  `__main__.py`) and the `pyproject.toml` console script reach the same `main()`.
  Alternative: `python <checkout>/agent_toolkit` (running the package folder); rejected
  because the package's own imports would then break.
- **`argparse` per command, hand-rolled top level.** The top level only splits off the command
  name, `--help` and `--version`, so its messages and exit codes are ours. Each command builds an
  `argparse` parser whose `error()` raises `UsageError` instead of exiting.
- **Typed errors.** `UsageError` (2), `CheckFailed` (1) and `ToolkitEnvironmentError` (3)
  subclass `ToolkitError` in `agent_toolkit/errors.py`; `main` prints only their message.
  Anything else is a bug: traceback, exit 3. (The last one is not called `EnvironmentError`
  because that name is a Python built-in alias of `OSError`.)
- **Version from `pyproject.toml`** read with `tomllib` (3.11+), so there is one version number.
- **Line-based frontmatter parser.** Input is split into lines with their original line numbers
  (CRLF and LF both accepted). A recursive-descent reader keyed on indentation classifies each
  line (blank, comment, `key: value`, `key:` opener, `- item`); anything that fits no class is a
  `FrontmatterError` with the 1-based line number in the original file. Alternative: regexes
  over the whole block; rejected because they cannot give line-accurate errors or reject reliably.
- **Strings by default.** Only `true`/`false`/`null`/`~`/empty (and their `True`/`TRUE`
  spellings, as YAML 1.2 core does) get non-string types. Numbers stay strings, so `version: 1.0`
  is never turned into `1.0` the float.

## Risks / Trade-offs

- [A real skill uses YAML outside the subset] → The error names the line and the construct, so
  the author can simplify it; the subset is widened only with a test for the new construct.
- [Multi-line plain scalars are subtle] → Support only the common case (continuation lines
  indented deeper than the key, folded with single spaces, blank line = newline) and test it.
