# LLM Wiki Agent

[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

**A coding agent skill.** Drop source documents into `raw/` and tell the agent to ingest them — it reads them, extracts knowledge, and builds a persistent interlinked wiki. Every new source makes the wiki richer. You never write it.

> Most knowledge tools make you search your own notes. This one reads everything you've collected and writes a structured wiki that compounds over time — cross-references already built, contradictions already flagged, synthesis already done.

```
ingest raw/papers/attention-is-all-you-need.md
```

```
wiki/
├── index.md          catalog of all pages — updated on every ingest
├── log.md            append-only record of every operation
├── overview.md       living synthesis across all sources
├── sources/          one summary page per source document
├── entities/         people, companies, projects — auto-created
├── concepts/         ideas, frameworks, methods — auto-created
└── syntheses/        query answers filed back as wiki pages
graph/
├── graph.json        persistent node/edge data (SHA256-cached)
└── graph.html        interactive vis.js visualization — open in any browser
```

## Install

**Requires:** [Claude Code](https://claude.ai/code), [Codex](https://openai.com/codex), [Gemini CLI](https://github.com/google-gemini/gemini-cli), or any agent that reads a config file.

```bash
git clone https://github.com/simonetravaglione/llm-wiki-agent.git
cd llm-wiki-agent
pip install -r requirements.txt
```

No API key needed: the agent does the reading and the reasoning, and calls the
Python tools only for the mechanical steps — conversion, graph building,
structural checks.

Open in your agent:

```bash
claude      # loads CLAUDE.md and the `wiki` skill
codex       # reads AGENTS.md
opencode    # reads AGENTS.md
gemini      # reads GEMINI.md
```

## Usage

All agents understand natural language and shorthand triggers:

```
ingest raw/papers/my-paper.md              # ingest a markdown source
ingest report.pdf                          # auto-converts to .md, then ingests
ingest 2401.12345                          # an arXiv ID works too
query: what are the main themes?           # synthesize answer from wiki pages
health                                     # fast structural check
lint                                       # find orphans, contradictions, gaps
build graph                                # build graph.html from all wikilinks
refresh                                    # which pages are out of date?
```

Plain English works too:
```
"Ingest this paper: raw/papers/llama2.md"
"What does the wiki say about attention mechanisms?"
"Check for contradictions across sources"
"Build the knowledge graph and tell me the most connected nodes"
```

**Claude Code** loads the `wiki` skill (`.claude/skills/wiki/`), which also gives you
`/wiki ingest`, `/wiki query`, `/wiki health`, `/wiki lint`, `/wiki graph` and
`/wiki refresh`. Other agents use the natural language triggers above, which work
identically.

Works with markdown, PDF, DOCX, PPTX, XLSX, HTML, TXT, CSV, JSON, XML, RST, EPUB, and more. Non-markdown files are converted at ingest time — no separate step needed.

## What You Get

**Persistent wiki** — structured markdown pages that accumulate across sessions. Unlike chat, nothing is lost.

**Entity pages** — auto-created for every person, company, or project mentioned across sources. Updated each time a new source references them.

**Concept pages** — auto-created for every key idea or framework. Cross-referenced to every source that discusses them.

**Living overview** — `wiki/overview.md` is revised on every ingest to reflect the current synthesis across everything you've read.

**Contradiction flags** — when a new source contradicts an existing claim, it's flagged at ingest time, not buried until query time.

**Knowledge graph** — `graph.html` shows every wiki page as a node, every `[[wikilink]]` as an edge, and agent-inferred implicit relationships as dotted edges. Community detection clusters related topics.

**Lint reports** — orphan pages, broken links, missing entity pages, weakly connected clusters, and data gaps with suggested sources to fill them.

## Use Cases

### Research

Going deep on a topic over weeks — reading papers, articles, reports.

```
/wiki ingest raw/papers/attention-is-all-you-need.md
/wiki ingest 2307.09288                     # Llama 2, straight from arXiv
/wiki ingest raw/papers/rag-survey.md

# Wiki builds entity pages (Meta AI, Google Brain) and
# concept pages (Attention, RLHF, Context Window) automatically.

/wiki query "What are the main approaches to reducing hallucination?"
/wiki query "How has context window size evolved across models?"

/wiki lint
# → "No sources on mixture-of-experts — consider the Mixtral paper"
```

By the end you have a structured, interlinked reference — not a folder of PDFs you'll never reopen.

---

### Reading a Book

File each chapter as you go. Build out pages for characters, themes, arguments.

```
/wiki ingest raw/book/chapter-01.md
/wiki ingest raw/book/chapter-02.md

# Wiki creates entity and theme pages automatically.

/wiki query "How has the protagonist's motivation evolved?"
/wiki query "What contradictions exist in the author's argument so far?"

/wiki graph   # → graph.html shows every character/theme and how they connect
```

Think fan wikis like Tolkien Gateway — built as you read, with the agent doing all the cross-referencing.

---

### Personal Knowledge Base

Track goals, health, habits, self-improvement — file journal entries, articles, podcast notes.

```
/wiki ingest raw/journal/2026-01-week1.md
/wiki ingest raw/articles/huberman-sleep-protocol.md
/wiki ingest raw/articles/atomic-habits-summary.md

/wiki query "What patterns show up in my journal entries about energy?"
/wiki query "What habits have I tried and what was the outcome?"
```

The wiki builds a structured picture over time. Concepts like "Sleep", "Exercise", "Deep Work" accumulate evidence from every source filed.

---

### Business / Team Intelligence

Feed in meeting transcripts, project docs, customer calls.

```
/wiki ingest raw/meetings/q1-planning-transcript.md
/wiki ingest raw/docs/product-roadmap-2026.md
/wiki ingest raw/calls/customer-interview-acme.md

/wiki query "What feature requests have come up most across customer calls?"
/wiki query "What decisions were made in Q1 and what was the rationale?"

/wiki lint
# → "Project X mentioned in 5 pages but no dedicated page"
# → "Roadmap contradicts customer interview on priority of feature Y"
```

The wiki stays current because the agent does the maintenance no one wants to do.

---

### Competitive Analysis

Track a company, market, or technology over time.

```
/wiki ingest raw/competitors/openai-announcements.md
/wiki ingest raw/market/ai-funding-report-q1.md

/wiki query "How do OpenAI and Anthropic differ on safety approach?"
/wiki query "Which companies announced multimodal models in the last 6 months?"
/wiki query "Competitive landscape summary as of today"
# → agent shows the answer, then asks if you want to save it as a synthesis page
```

## The Graph

Two layers, and only the first is mechanical:

1. **Extracted** — `tools/build_graph.py` parses every `[[wikilink]]` across the wiki → edges tagged `EXTRACTED`. Deterministic, no model involved.
2. **Inferred** — the agent reads the pages and records relationships no wikilink expresses: two pages covering the same idea in different vocabulary, one extending or contradicting another. These carry a one-line explanation and a confidence score, and land as `INFERRED` or `AMBIGUOUS` edges.

The second layer is written incrementally into `graph/.inferred_edges.jsonl` and merged on the next build, so it survives rebuilds and never has to be redone from scratch.

Louvain community detection clusters nodes by topic. SHA256 cache means only changed pages are reprocessed. Output is a self-contained `graph.html` — no server, opens in any browser.

## Configuration

| Agent | Reads |
|---|---|
| Claude Code | `CLAUDE.md` + the `wiki` skill in `.claude/skills/wiki/` |
| Codex / OpenCode | `AGENTS.md` |
| Gemini CLI | `GEMINI.md` |

For Claude Code the workflows live in the skill: `SKILL.md` routes the request,
and one file per operation under `reference/` carries the steps, plus
`reference/page-formats.md` for page formats and naming conventions. Edit those
to customize behavior for your domain.

`AGENTS.md` and `GEMINI.md` carry the same workflows inline, because those agents
do not read skills.

## What Makes This Different from RAG

| RAG | LLM Wiki Agent |
|---|---|
| Re-derives knowledge every query | Compiles once, keeps current |
| Raw chunks as retrieval unit | Structured wiki pages |
| No cross-references | Cross-references pre-built |
| Contradictions surface at query time (maybe) | Flagged at ingest time |
| No accumulation | Every source makes the wiki richer |

## Obsidian Integration

The wiki is designed to be browsed seamlessly in [Obsidian](https://obsidian.md). Since the agent maintains consistent `[[wikilinks]]`, you get a naturally growing knowledge graph in your vault.

### Vault Symlink Pattern
If you want to keep the LLM Wiki Agent repository separate from your main personal vault, use symlinks:
1. Keep your working agent repository at e.g., `~/llm-wiki-agent`
2. Create a symlink from your main Obsidian vault:
   ```bash
   ln -sfn ~/llm-wiki-agent/wiki ~/your-obsidian-vault/wiki
   ```
3. Use the [Obsidian Web Clipper](https://obsidian.md/clipper) or write directly to `raw/` in the agent repo to queue items for ingestion.

> **Note:** If you ever move your local repo directory, remember to update the symlink, otherwise the `wiki/` directory will appear missing in Obsidian.

### Recommended .obsidian Config
- **Graph View:** Filter out `index.md` and `log.md` (e.g. `-file:index.md -file:log.md`) to avoid them becoming gravity wells in your Obsidian graph.
- **Dataview:** Use the community plugin [Dataview](https://blacksmithgu.github.io/obsidian-dataview/) to query the YAML frontmatter the agent automatically injects (e.g., `type: source`, `tags: [diary]`).

## Multi-Format Ingest

Drop any supported file into `ingest` — conversion happens as the first step, and
the agent works on the markdown it produces:

```bash
ingest report.pdf
ingest meeting-notes.docx
ingest slides.pptx
ingest data.xlsx
ingest page.html
ingest 2401.12345                          # arXiv ID
ingest https://arxiv.org/abs/2401.12345    # or URL
```

**Supported formats:**
`.md` `.pdf` `.docx` `.pptx` `.xlsx` `.xls` `.html` `.htm` `.txt` `.csv` `.json` `.xml` `.rst` `.rtf` `.epub` `.ipynb` `.yaml` `.yml` `.tsv` `.wav` `.mp3`

`tools/converter.py` picks the backend from the file type:

| Input | Backend | Why |
|---|---|---|
| arXiv ID or URL | [arxiv2md](https://github.com/ryansingman/arxiv2md) | fetches the structured source, not the PDF — the cleanest result by far |
| `.pdf` | [PyMuPDF4LLM](https://github.com/pymupdf/RAG) | fast, keeps headings, tables and word spacing |
| `.pdf`, hard layouts | [Marker](https://github.com/VikParuchuri/marker) | multi-column academic papers, scanned pages. Pass `--backend marker` |
| everything else | [markitdown](https://github.com/microsoft/markitdown) | Office formats, HTML, structured text, audio |
| `.md` | none | passed through untouched |

It can also be run on its own:

```bash
python tools/converter.py raw/book/my-book.pdf
python tools/converter.py 2401.12345
python tools/converter.py raw/scan.pdf --backend marker
```

The last line it prints is the path of the `.md` it produced.

### Standalone Conversion

`converter.py` is what the ingest workflow calls, but each backend can also be
driven directly.

For PDFs and arXiv papers:
```bash
python tools/pdf2md.py 2401.12345                       # by arXiv ID
python tools/pdf2md.py https://arxiv.org/abs/2401.12345 # by URL
python tools/pdf2md.py paper.pdf --backend marker       # complex multi-column PDFs
```

To pre-convert an entire directory with markitdown (useful for bulk imports):
```bash
python tools/file_to_md.py --input_dir raw/imports/
python tools/file_to_md.py --input_dir raw/imports/ --delete_source  # remove originals
```

One difference to keep in mind: `pdf2md.py` writes to `raw/papers/<slug>.md` by
default, while `converter.py` and `file_to_md.py` write next to the source file.

### Dependencies

| Package | Install | Used for |
|---|---|---|
| [markitdown](https://github.com/microsoft/markitdown) | `pip install markitdown` | Office formats, HTML, structured text |
| [PyMuPDF4LLM](https://github.com/pymupdf/RAG) | `pip install pymupdf4llm` | Default PDF backend, no GPU needed |
| [networkx](https://networkx.org/) | `pip install networkx` | Graph building and community detection |
| [arxiv2md](https://github.com/ryansingman/arxiv2md) | `pip install arxiv2markdown` | arXiv papers via structured source |
| [Marker](https://github.com/VikParuchuri/marker) | `pip install marker-pdf` | Complex or scanned PDFs |
| [tqdm](https://github.com/tqdm/tqdm) | `pip install tqdm` | Progress bar for batch directory conversion |
| [litellm](https://github.com/BerriAI/litellm) | `pip install litellm` | Only for the standalone scripts — not needed with an agent |

## Tips

- Just drop files (PDF, DOCX, etc.) into `raw/` and `ingest` them — conversion is automatic
- For arXiv papers, pass the ID rather than a downloaded PDF: the structured source beats any PDF extraction
- Run `health` at the start of a session — it is free and catches a broken index before you build on it
- Query answers are shown first — the agent then asks if you want to file them as synthesis pages. Your explorations compound just like ingested sources
- The wiki is a git repo — version history for free
- Standalone Python scripts in `tools/` work without a coding agent (require an API key via litellm) — see `docs/automated-sync.md` for unattended cron runs

## Tech Stack

NetworkX + Louvain + your coding agent + vis.js. No server, no database, runs entirely locally. Everything is plain markdown files.

## Related

- [graphify](https://github.com/safishamsi/graphify) — graph-based knowledge extraction skill (inspiration for the graph layer)
- [Vannevar Bush's Memex (1945)](https://en.wikipedia.org/wiki/Memex) — the original vision this resembles

## Credits

Built on [SamurAIGPT/llm-wiki-agent](https://github.com/SamurAIGPT/llm-wiki-agent).
This fork moves the deterministic steps — format conversion, structural checks,
graph building, log and validation — out of the model's hands and into the
Python tools, and reorganises the workflows into a Claude Code skill.

## License

MIT License — see [LICENSE](LICENSE) for details.
