# Ingest

Add a source document to the wiki.

**Supported formats:** `.md` is ingested directly. Everything else — `.pdf`,
`.docx`, `.pptx`, `.xlsx`, `.html`, `.txt`, `.csv`, `.json`, `.xml`, `.rst`,
`.rtf`, `.epub`, `.ipynb`, `.yaml`, `.yml`, `.tsv`, `.wav`, `.mp3`, plus arXiv
IDs and URLs — goes through `tools/converter.py`, which picks the backend:
arxiv2md for arXiv papers, pymupdf4llm for PDFs, markitdown for the rest.

## Steps

1. **Convert the source.**

       python tools/converter.py <file>

   The last line printed is the path of the `.md`. Read **that** file using the Read tool, never the
   original. For an arXiv paper prefer passing the ID (`2401.12345`) over a
   downloaded PDF — the converter fetches the structured source, which is far
   cleaner than any PDF extraction.

2. Read `wiki/index.md` and `wiki/overview.md` for current wiki context.

3. Write `wiki/sources/<slug>.md`. The slug is the document title in kebab-case.
   Pick the template that matches what the source is — a textbook, a diary and a
   meeting transcript deserve different sections. They are in
   [page-formats.md](page-formats.md); fall back to the default only when none
   fits. Set `source_file:` to the `.md` produced in step 1, never to the
   original PDF.

4. Update `wiki/index.md` — add the entry under the Sources section.

5. Update `wiki/overview.md` - revise synthesis if warranted.

6. Create or update entity pages `wiki/entities/` for the people, companies, projects mentioned and
   products discussed. **Read the existing page first and enrich it** — these
   pages accumulate across sources.

   Create a page only when there is something to accumulate: an entity whose
   ideas or actions the source engages with, or one that already appears
   elsewhere in the wiki. Someone mentioned only as "wrote this book" belongs in
   the source page, not in a page of their own — a cluster of authors and
   publishers created from a single book only ever links to itself.

7. Create or update concept pages `wiki/concepts/` for the key ideas and frameworks discussed. Same rule.

8. Flag any contradiction with what the wiki already says, in the
   `## Contradictions` section of the source page.

9. Record the operation:

       python tools/ingest.py --log-add "## [YYYY-MM-DD] ingest | <Title>"

10. Validate:

        python tools/ingest.py --validate-only

    It reports broken `[[wikilinks]]` and pages missing from the `index.md` across
    the whole wiki. Then print a change
    summary: what was created, what was updated, and any contradictions found.

11. Record the source as ingested, so `/wiki refresh` can tell later whether it
    changed:

        python tools/refresh.py --mark <path of the .md from step 1>

    This goes last: if the ingest stops halfway, the source stays marked as
    pending, which is the correct outcome.


