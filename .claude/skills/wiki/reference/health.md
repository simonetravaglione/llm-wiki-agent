# Health

Fast structural check. Zero LLM calls, nothing is modified. Run it at the start
of a session, before any other wiki work — linting or ingesting on top of a
broken index wastes effort.

## Steps

1. Run:

       python tools/health.py

   Use `--json` for machine-readable output.

2. Report the findings. Three checks:
   - **Empty / stub files** — pages with almost no content beyond frontmatter,
     usually the residue of an interrupted ingest
   - **Index sync** — `wiki/index.md` entries against the files on disk, in both
     directions
   - **Log coverage** — source pages with no `ingest` entry in `wiki/log.md`

3. If the user wants the report kept, re-run with `--save`; it writes
   `wiki/health-report.md`.

4. Do not log this operation. Health runs every session; logging it would bury
   the real operations in routine noise.

### Health vs Lint Boundary

| Dimension | `health` | `lint` |
|---|---|---|
| **Scope** | Structural integrity | Content quality |
| **LLM calls** | Zero | Optional — `--no-semantic` skips them |
| **Cost** | Free | Free with `--no-semantic`, tokens without |
| **Frequency** | Every session, before other work | Every 10-15 ingests |
| **Checks** | Empty files, index sync, log sync | Orphans, broken links, contradictions, gaps |
| **Tool** | `tools/health.py` | `tools/lint.py --no-semantic` |
| **Run order** | First (pre-flight) | After health passes |