# Query

Answer a question from the wiki and, if the user wants, file the answer as a
wiki page of its own.

## Steps

1. Read `wiki/index.md` to identify the most relevant pages. Judge by meaning,
   not by word overlap — a question about overfitting is answered by
   `BiasVariance`, `Regularization` and `CrossValidation` even though none of
   them contains the word.

2. Read those pages with the Read tool (up to ~10 most relevant)

3. Synthesize a thorough markdown answer with `[[PageName]]` citations inline.

4. Add a `## Sources` section at the end listing the pages you drew from.

5. Ask whether to file the answer as `wiki/syntheses/<slug>.md`. A filed
   synthesis is a wiki page like any other: it needs frontmatter (see
   [page-formats.md](page-formats.md)) and an entry in `wiki/index.md` under
   Syntheses.

6. Record the operation — always, whether or not the answer was filed:

       python tools/query.py --log-add "## [YYYY-MM-DD] query | <question>"

If the wiki is empty, say so and suggest ingesting a source first.
