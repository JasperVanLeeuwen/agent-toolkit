# Design

## Context

Fragments are merged into a consumer's `AGENTS.md` and loaded in every session, so each line has a
lasting cost. The migration guide stays in the toolkit repository and is read once. See
`proposal.md` for the motivation.

## Goals / Non-Goals

**Goals:**

- An agent that never reads the guide still avoids a bulk conversion and knows what to do in an
  area without a spec.

**Non-Goals:**

- A tool or skill that generates specs from code.
- Checking in `check` or `ready` whether an area has a spec.

## Decisions

- **Everyday rules in the fragment, one-time advice in the guide.** The fragment alone would either
  miss the adoption advice or load it in every session. A separate skill has room for detail, but
  every repository must opt in, for a decision made once.
- **Existing behaviour enters as `ADDED`.** `openspec archive` (2.4.2) refuses `MODIFIED` for a
  capability without a spec: "only ADDED requirements are allowed for new specs". Tried in a
  scratch project on 2026-12-26; the same change with `ADDED` archived and created the spec.
- **The person can still ask for a full conversion.** A rebuild or a compliance duty can justify it.
- **The guide's section comes last.** Adopting OpenSpec is not a step of moving to the toolkit, and
  the existing requirement fixes the order of the first nine sections. The opening links to it,
  because readers already on the toolkit are told to skip the guide.

## Risks / Trade-offs

- [The first change in an area grows, because it also records existing behaviour] → Only the nearby
  behaviour that must survive is recorded, not the whole area.
- [The fragment gets longer for every consumer that selects it] → Four short rules; the reasons and
  the table stay in the guide.
