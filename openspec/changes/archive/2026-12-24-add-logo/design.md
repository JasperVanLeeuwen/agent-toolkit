# Design

## Context

GitHub shows a README image inside `<picture>` by the reader's theme. It loads SVG files as images, so
they cannot fetch fonts.

## Goals / Non-Goals

**Goals:** a logo that looks the same on every machine and on light and dark pages.

**Non-Goals:** red or other colour versions, a favicon, plugin store artwork, putting the logo in
consumer repositories.

## Decisions

- **Black and white only**, chosen by the owner over a red version and two other marks (a nut between
  brackets, a tile with three copies). The black is `#211c1f`.
- **The name is drawn as outlines**, not `<text>`. With `<text>`, a reader without the Lexend font
  would see another typeface. The outlines come from Lexend Bold (SIL Open Font License 1.1, which
  allows artwork made with the font). The font itself is not in the repository.
- **The face is cut out, not painted white**, so the page's own background shows through.
- **Two logo files with `<picture>`** instead of one with a media query inside: GitHub's theme can
  differ from the operating system's, and `<picture>` is GitHub's documented way to follow it.
  `icon.svg` is one file that follows the system's theme with a media query.
- **The icon drops the smile and the lid seam**, which blur below about 32 px.

## Risks / Trade-offs

- The two logo files can drift apart → a test compares them with the colour removed.
- Changing the name means drawing the outlines again → acceptable, as the name rarely changes.
