# Page formats

Load this when writing wiki pages.

## Frontmatter

Every wiki page carries it:

```yaml
---
title: "Page Title"
type: source | entity | concept | synthesis
tags: []
sources: []       # list of source slugs that inform this page
last_updated: YYYY-MM-DD
---
```

Use `[[PageName]]` wikilinks to link to other wiki pages.

## Source page

```markdown
---
title: "Source Title"
type: source
tags: []
date: YYYY-MM-DD
source_file: raw/...      # the converted .md, never the original PDF
---

## Summary
2–4 sentences summary.

## Key Claims
- Claim 1
- Claim 2

## Key Quotes
> "Quote here" — context

## Connections
- [[EntityName]] — how they relate
- [[ConceptName]] — how it connects

## Contradictions
- Contradicts [[OtherPage]] on: ...
```

### Textbook / course

For books, manuals and structured courses — anything organised in chapters or
modules, where the way it is laid out is part of what it teaches.

```markdown
---
title: "Book Title"
type: source
tags: [textbook]
date: YYYY-MM-DD
source_file: raw/...
---
## Summary
## Key Claims
## Key Quotes
## Structure
   Chapters or modules and what each one covers.
## Connections
## Contradictions
```

### Diary / journal

```markdown
---
title: "YYYY-MM-DD Diary"
type: source
tags: [diary]
date: YYYY-MM-DD
---
## Event Summary
## Key Decisions
## Energy & Mood
## Connections
## Shifts & Contradictions
```

### Meeting notes

```markdown
---
title: "Meeting Title"
type: source
tags: [meeting]
date: YYYY-MM-DD
---
## Goal
## Key Discussions
## Decisions Made
## Action Items
```

## Naming

- Source pages: `kebab-case.md`, from the **document title**, not the filename.
  A file called `Azal2020-01-22-12-28-11-76901.pdf` becomes
  `fundamentals-of-database-systems.md`.
- Entity pages: `TitleCase.md` — `OpenAI.md`, `SamAltman.md`
- Concept pages: `TitleCase.md` — `ReinforcementLearning.md`, `RAG.md`

Before creating a source page, check whether one already exists for that
`source_file:`. If it does, update it instead of creating a second page under a
different name.

## Index

```markdown
# Wiki Index

## Overview
- [Overview](overview.md) — living synthesis

## Sources
- [Source Title](sources/slug.md) — one-line summary

## Entities
- [Entity Name](entities/EntityName.md) — one-line description

## Concepts
- [Concept Name](concepts/ConceptName.md) — one-line description

## Syntheses
- [Analysis Title](syntheses/slug.md) — what question it answers
```

## Log

One line per operation, newest at the bottom, so it stays grep-parseable:

```
## [YYYY-MM-DD] <operation> | <title>
```

Operations: `ingest`, `query`, `lint`, `graph`. Written by the Python commands —
never edit `wiki/log.md` by hand.

    grep "^## \[" wiki/log.md | tail -10
