# LLM Wiki Agent

A wiki built from source documents. You drop files into `raw/`, the agent reads
them and maintains `wiki/` — source pages, entity and concept pages, a living
overview, and a knowledge graph.

## Working on the wiki

The workflows live in the `wiki` skill (`.claude/skills/wiki/`): ingest, query,
health, lint, graph, refresh. It loads automatically when you ask for any of
them — `/wiki ingest raw/paper.pdf`, or just "ingest this paper".

Do not maintain the wiki by hand from this file. The skill carries the page
formats, the naming conventions and the order of operations, and it keeps the
deterministic steps in `tools/` instead of reasoning them out.

## Directory Layout

```
raw/          # Immutable source documents — never modify these
wiki/         # The wiki skill owns this layer entirely
  index.md    # Catalog of all pages
  log.md      # Append-only chronological record
  overview.md # Living synthesis across all sources
  sources/    # One summary page per source document
  entities/   # People, companies, projects, products
  concepts/   # Ideas, frameworks, methods, theories
  syntheses/  # Saved query answers
graph/        # Auto-generated graph data
tools/        # Standalone Python scripts
docs/         # Guides for the unattended automation mode
```

## tools/

| Script | Purpose | Calls an LLM |
|---|---|---|
| `converter.py` | Any document → markdown (arxiv2md / pymupdf4llm / markitdown) | no |
| `health.py` | Structural checks: empty pages, index sync, log coverage | no |
| `lint.py` | Link and graph checks; `--no-semantic` skips the API pass | optional |
| `build_graph.py` | Wikilink graph, Louvain, vis.js output; `--no-infer` skips the API pass | optional |
| `refresh.py` | Which sources changed since ingest; `--mark` records a hash | no |
| `pdf2md.py` | PDF and arXiv conversion backends, used by `converter.py` | no |
| `file_to_md.py` | Batch markitdown conversion of a whole directory | no |
| `ingest.py` | Full ingest via API; also `--validate-only` and `--log-add` | yes |
| `query.py` | Full query via API; also `--log-add` | yes |
| `heal.py` | Generates missing entity pages via API | yes |

## Two ways to run this project

**Through a coding agent.** The agent does the reading and the reasoning and
calls the scripts only for the deterministic parts. This is what the `wiki` skill
does, and it needs no API key.

**Standalone.** The scripts call an LLM through litellm and need a key
(`ANTHROPIC_API_KEY`, `GEMINI_API_KEY`, …). This is the mode
`docs/automated-sync.md` describes, for unattended cron runs.

When editing `tools/`, keep both paths working. The flags the skill relies on —
`--no-semantic`, `--no-infer`, `--log-add`, `--validate-only`, `--mark`,
`--convert` — must always return before reaching any code that calls
`call_llm()`.
