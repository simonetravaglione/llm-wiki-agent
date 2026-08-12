---
name: wiki
description: Use when the user wants to add a document to the LLM Wiki, ask the wiki a question, check its health, lint it, build or update the knowledge graph, or find which pages are outdated. Triggers on "ingest this paper", "ingest raw/...", dropping a PDF/DOCX/EPUB into raw/, "what does the wiki say about X", "query the wiki", "check for contradictions", "find orphan pages", "build the graph", "what's out of date". Not for editing wiki pages directly.
version: 1.0.0
user-invocable: true
argument-hint: "[ingest|query|lint|health|graph|refresh] [target]"
allowed-tools:
  - Bash(python tools/converter.py:*)
  - Bash(python tools/ingest.py:*)
  - Bash(python tools/query.py:*)
  - Bash(python tools/lint.py:*)
  - Bash(python tools/health.py:*)
  - Bash(python tools/build_graph.py:*)
  - Bash(python tools/refresh.py:*)
---

This skill maintains a persistent interlinked wiki built from source documents.
Every operation splits the same way: the deterministic mechanics run as Python
commands in `tools/`, the judgement stays with you.

Core rules:

- **Never read the original PDF, DOCX or EPUB.** Convert first and work on the
  produced `.md`. That conversion is what gets recorded as the source, and what
  later checks compare against.
- **Enrich, never overwrite.** Entity and concept pages accumulate across
  sources. Read the existing page before touching it.
- **Do not hand-write what a command produces.** If a step names a command, run
  it — never reproduce its output by reasoning.
- **One log entry per operation.** Some commands write it themselves; each
  reference says which. Never add a second.
- **The wiki is synthesis, not storage.** A source page that only summarises has
  failed. Its value is in `## Connections`: what this source says about things
  the wiki already knows, and what it changes about them.
- **Flag contradictions, do not resolve them.** When a new source conflicts with
  an existing claim, record both and say they conflict. Deciding who is right is
  the user's job, and the disagreement is often the most valuable thing on the
  page.

## Setup

Run `python tools/health.py` once at the start of a session, before any other
wiki work. It costs nothing and tells you whether the wiki is in a state worth
building on — ingesting or linting on top of a broken index wastes the effort.

## Commands

| Command | Description | Reference |
|---|---|---|
| `ingest <file>` | Add a source document to the wiki | [reference/ingest.md](reference/ingest.md) |
| `query <question>` | Answer from the wiki | [reference/query.md](reference/query.md) |
| `health` | Fast structural check — run first, every session | [reference/health.md](reference/health.md) |
| `lint` | Link structure and content quality - expensive, periodic | [reference/lint.md](reference/lint.md) |
| `graph` | Build the knowledge graph | [reference/graph.md](reference/graph.md) |
| `refresh` | List pages whose source document changed | [reference/refresh.md](reference/refresh.md) |

Load the one reference that owns the request and follow it exactly. Page
formats, frontmatter and naming conventions live in
[reference/page-formats.md](reference/page-formats.md) — load it only when
writing wiki pages.

## Routing

- **Sub-command stated or clearly implied** — load its reference and follow it.
  A file path, or a document just dropped into `raw/`, means `ingest`; a question
  about what the wiki knows means `query`.
- **Nothing stated** — run `health`, report it, and offer what to do next. Do not
  start an ingest, a lint or a graph rebuild on your own initiative: they write
  files, and an empty invocation is a request for orientation, not for work.
- **Two commands fit** — ask once, then proceed. "Check the wiki" could be
  `health`, `lint` or `refresh`; "update the wiki" could be an ingest, a graph
  rebuild or a re-ingest of stale pages. They cost very different amounts of
  attention.

