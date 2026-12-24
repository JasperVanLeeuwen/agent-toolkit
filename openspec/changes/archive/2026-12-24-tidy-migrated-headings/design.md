# Design

## Approaches

1. **Drop the title, move the rest down (chosen by the owner).** The title duplicates the one
   `AGENTS.md` already has; the other headings keep their relative levels below the migrated
   section.
2. **Only move down.** Nothing is lost, but the title becomes an empty `###` section that the
   reader still has to delete.
3. **Strip every heading.** The outline is lost, and the reader sorts rules without knowing
   which section each came from.

## Rules

- A heading is an ATX heading: up to three spaces, one to six `#`, then a space, a tab or the end
  of the line. Setext headings (text underlined with `===` or `---`) are left as they are: they are
  rare in `CLAUDE.md` files, and a `---` line is more often a rule than a heading.
- A fence opens with three or more backticks or tildes (up to three spaces in front) and closes with
  at least as many of the same character and nothing else on the line. Backticks followed by another
  backtick on the line (inline code such as `` ```npm i``` ``) open no fence. Nothing between an
  opening and a closing fence is a heading. An unclosed fence runs to the end of the file.
- Not handled, as rare in `CLAUDE.md` files: headings inside blockquotes or list items stay as they
  are, and a `#` line inside an HTML comment counts as a heading.
- The title is dropped only when it is the first non-blank line, at level 1, outside a fence, and
  something else is left after it. Only that one heading is dropped, even when more level-1
  headings follow it.
- The shift is `3 - (highest remaining level)` when that is positive, otherwise nothing; each
  shifted level is capped at 6.
- The work is done on the LF-normalised text the migration already uses, so CRLF input behaves the
  same.
