# Refresh

Find the wiki pages whose source document has changed since it was ingested —
the page no longer reflects what it was written from.

## Steps

1. Run:

       python tools/refresh.py

   For each source page it reads `source_file:` from the frontmatter, hashes
   that file, and compares the hash against the one recorded at ingest time in
   `graph/.refresh_cache.json`. Deterministic, read-only, no API calls.

2. For each page listed, ask the user whether to re-ingest it with
   `/wiki ingest`. Do not re-ingest without being asked to, and never with
   `--reingest`: that flag goes through the standalone API path instead of
   through this skill.

3. If nothing is listed, say the wiki is in sync with its sources and stop.

Do not log this operation: it reports, it does not change anything.