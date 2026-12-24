# Tasks

## 1. Logo

- [x] 1.1 Write failing tests in `tests/test_logo.py`: the three files are self-contained SVG without
  text elements, the logo files differ only in colour, the icon is square, and the README shows the
  logo above its title. Verify they fail because the files are missing.
- [x] 1.2 Add the three files to `docs/assets/`. Verify the file tests pass, and look at them rendered
  on light and dark backgrounds.
- [x] 1.3 Show the logo in `README.md`, name `assets/` in the layout in `AGENTS.md`, and add a line to
  `CHANGELOG.md` and `docs/roadmap.md`. Verify the README test passes.

## 2. Evidence

- [x] 2.1 Run `python -m unittest`, `python agent-toolkit.py validate --strict`,
  `python agent-toolkit.py check` and `openspec validate add-logo --strict`. Verify all pass.
