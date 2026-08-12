# Lint

Check the wiki as a network: are the pages connected, and does what they say
hold together. Run it every 10-15 ingests, after `health` passes.

## Steps

1. **Structural pass** — deterministic, no LLM calls:

       python tools/lint.py --no-semantic

   Seven checks: orphan pages, broken links, missing entity pages, pages with
   fewer than two outbound links, hub pages with too little content, fragile
   bridges between communities, isolated communities.

   The last three read `graph/graph.json`. If it is missing they are skipped with
   a notice; if it is stale the results describe an old shape of the wiki — run
   `/wiki graph` first when that matters.

2. **Semantic pass** — read the pages and look for:
   - **Contradictions** — claims that conflict between pages
   - **Stale summaries** — pages a newer source has superseded
   - **Data gaps** — questions the wiki cannot answer; suggest specific sources
     that would fill them

   Read whole pages, not excerpts.

3. Combine both halves into one structured markdown report and ask whether to save it to
   `wiki/lint-report.md`. **Write that file yourself** — `--save` would store
   only the structural half, since that is all the script knows about.

4. Do not log this operation: `tools/lint.py` already appended its own entry.
