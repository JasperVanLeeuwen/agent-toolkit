# Proposal

## Why

The project has no visual identity: the README opens with plain text. The owner chose a logo, a black
and white toolbox with a face, one eye being a check mark.

## What Changes

- `docs/assets/` gets three SVG files: `logo-light.svg` and `logo-dark.svg` (toolbox and name, for
  light and dark backgrounds) and `icon.svg` (a simpler toolbox for small sizes).
- `README.md` shows the logo above its title, in the version that matches the reader's theme. The
  `# agent-toolkit` title stays.

## Capabilities

### New Capabilities
(none)

### Modified Capabilities
- `toolkit-docs`: the README shows the logo, and the logo files stand on their own.

## Impact

- Docs only: no code, distributed content or dependency changes. Consumers have nothing to do.
- Tests: a new `tests/test_logo.py`.
