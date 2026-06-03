# Scraping project — agent instructions

This folder is a **web-scraping project** powered by the **Firecrawl MCP server**. Its job: take a
real website (usually a listings page — jobs, products, a directory) and turn it into clean,
structured data (CSV + JSON).

## Source of truth
- **`firecrawl-cheatsheet.md`** — which Firecrawl tool to use and the gotchas. **Read it before
  scraping** and follow its "pick the right tool" guide:
  *one page → `firecrawl_scrape` · structured fields → `firecrawl_extract` · whole site →
  `firecrawl_map` then `firecrawl_crawl` · unknown URLs → `firecrawl_search`.*

## How to operate
1. **Map before you reach for crawl.** For multi-page listings, `firecrawl_map` to gather the URLs,
   then `firecrawl_extract` across them — don't fire a broad `crawl` unless it's truly needed.
2. **Extract against a tight JSON schema.** Name the exact fields and types so the columns are
   predictable. Model a list of items as an array of objects.
3. **Save the raw extract** to `examples/<site>-extract.json` (or `.tmp/` while iterating), then
   run the deterministic converter:
   `python tools/json_to_csv.py examples/<site>-extract.json --out examples/<site>.csv`
   (it also writes a pretty `examples/<site>.json`).
4. **Verify by opening the CSV** — row count matches the page, columns line up, no garbled or
   duplicated rows. If it's off, tighten the schema and re-run. (Same "verify by rendering" habit
   as the rest of the AISA work — never trust output unseen.)

## Rules
- **Respect robots.txt and the target site's Terms of Service.** Public data, reasonable rate,
  no hammering.
- **Never fabricate missing values** — a field with no data stays an empty cell, not a guess.
- **Mind the credits.** `scrape`/`map` are cheap; `extract`/`crawl` cost more — set a `limit` on
  crawls and confirm scope before big jobs.
- **Secrets:** `FIRECRAWL_API_KEY` lives in the MCP server config / `.env`, never in committed
  files or chat.

## Setup
The Firecrawl MCP server must be connected (see `README.md` → "Connect the MCP server"). After
connecting, **reload the window** so the tools load, then confirm with `/mcp`.
