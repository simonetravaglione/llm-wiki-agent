# Graph

Build the knowledge graph. It has two layers, and only the first is mechanical.

- **`EXTRACTED`** — one edge per `[[wikilink]]`. Means "page A mentions page B".
  Python derives these with certainty.
- **`INFERRED`** — relationships no `[[wikilink]]` expresses: two pages covering
  the same idea in different vocabulary, one extending or contradicting another.
  These carry a description and a confidence, and they are what makes the graph
  say something the pages alone do not. You produce them.

## Steps

1. **Deterministic layer:**

       python tools/build_graph.py --no-infer --report --open

   Parses every `[[wikilink]]`, runs Louvain community detection, writes
   `graph/graph.json` and `graph/graph.html`. `--report` also prints orphan
   nodes, hubs, fragile bridges and phantom hubs — pages referenced two or more
   times that do not exist yet, which are strong signals of what to write next.

   Always pass `--no-infer`. Without it the script attempts one API call per
   page, which needs a key this project does not assume you have; the failures
   are swallowed silently and you get zero inferred edges anyway.

   If `networkx` is missing, say so and stop.


2. **Semantic layer.** Read the pages and append one JSON line per page to
   `graph/.inferred_edges.jsonl`:

       {"page_id":"concepts/TCP","edges":[{"from":"concepts/TCP","to":"concepts/NoSQL","type":"INFERRED","title":"why they relate","confidence":0.85}],"ts":"YYYY-MM-DD"}

   - `page_id` and the `from` of each edge are the page path relative to `wiki/`
     without the `.md`
   - confidence >= 0.7 → `INFERRED`, below → `AMBIGUOUS`
   - **only for pairs that do not already link each other.** Deduplication keeps
     the highest-confidence edge per pair, so an inferred edge between two pages
     that share a `[[wikilink]]` is dropped along with its description — the
     work is wasted silently
   - work on the pages added since the last run, skipping those already in the
     file: it is a checkpoint, not a log

3. **Merge both layers:**

       python tools/build_graph.py --no-infer

   The rebuild is needed because communities, node sizes and colours are all
   recomputed with the new edges in place.

Then summarise: node count, edge count, breakdown by type, most connected nodes.

Do not log this operation: `tools/build_graph.py` writes its own entry.


