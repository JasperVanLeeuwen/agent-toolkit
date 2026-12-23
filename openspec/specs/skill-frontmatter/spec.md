# skill-frontmatter Specification

## Purpose

Skills and role briefs carry YAML frontmatter that the toolkit must read without a YAML
library; this capability defines exactly which YAML it accepts and how it refuses the rest.

## Requirements

### Requirement: Frontmatter block location
The parser SHALL read frontmatter only when the text, after an optional UTF-8 BOM, starts with
a line `---`, and SHALL end it at the next line that is exactly `---`. CRLF and LF line endings
SHALL give identical values. Text without an opening `---` has no frontmatter.

#### Scenario: CRLF file
- **WHEN** a `SKILL.md` with CRLF line endings is parsed
- **THEN** the values equal those parsed from the same file with LF line endings

#### Scenario: Unterminated block
- **WHEN** the text starts with `---` and no closing `---` line follows
- **THEN** parsing fails with an error saying the frontmatter is not closed

#### Scenario: Body and offset
- **WHEN** frontmatter is parsed
- **THEN** the result gives the parsed values, the body text after the closing line, and the
  exact character offset where the body starts in the original text

### Requirement: Supported scalars
The parser SHALL accept plain, single-quoted and double-quoted scalars and literal (`|`) and
folded (`>`) block scalars with optional `-` or `+` chomping. Plain `true` and `false` SHALL
become booleans, `null`, `~` and an empty value SHALL become null, and every other scalar,
including numbers, SHALL stay a string.

#### Scenario: Version stays text
- **WHEN** the frontmatter has `version: 1.0`
- **THEN** the value is the string `1.0`

#### Scenario: Folded description
- **WHEN** `description: >` is followed by indented lines
- **THEN** the value is those lines joined with single spaces and ending in one newline

#### Scenario: Multi-line plain scalar
- **WHEN** a plain scalar continues on following lines that are indented more than its key
- **THEN** the lines are joined with single spaces

#### Scenario: Escapes in double quotes
- **WHEN** a double-quoted scalar contains `\"`, `\\`, `\n`, `\t` or `\uXXXX`
- **THEN** they are decoded, and any other escape is rejected

### Requirement: Supported collections
The parser SHALL accept nested maps by indentation with spaces, block lists of scalars
(`- item`), and flow lists of scalars on one line (`[a, "b"]`).

#### Scenario: Nested metadata
- **WHEN** the frontmatter has `metadata:` followed by indented `author: openspec`
- **THEN** the value of `metadata.author` is `openspec`

#### Scenario: Lists
- **WHEN** a key is followed by `- a` and `- b` lines, or written as `[a, b]`
- **THEN** the value is the list `a`, `b`

### Requirement: Reject what is not understood
The parser SHALL refuse anchors, aliases, tags, flow maps, nested flow lists, lists of maps,
explicit block indentation indicators, tab indentation, duplicate keys, directives, document
markers, quoted keys, multi-line quoted scalars and malformed lines, with an error naming the
line number. It SHALL never return a guessed value.

#### Scenario: Anchor
- **WHEN** a value is `&anchor text`
- **THEN** parsing fails with an error naming that line and saying anchors are not supported

#### Scenario: Duplicate key
- **WHEN** the same key appears twice in one map
- **THEN** parsing fails with an error naming the second occurrence's line

#### Scenario: Colon-space in a plain value
- **WHEN** a plain value contains `: `, as in `description: Use when: X`
- **THEN** parsing fails with an error telling the author to quote the value
