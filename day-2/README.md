# Day 2 — Firecrawl Scraper

Connect the **Firecrawl MCP server** to Claude Code and turn a real website into clean, structured
data — a listings page in, a tidy **CSV + JSON** out.

> **Real run:** scraped [mindrift.ai/apply](https://mindrift.ai/apply) → **42 live AI-training roles**
> into [`examples/mindrift-apply.csv`](examples/mindrift-apply.csv) (+ [`.json`](examples/mindrift-apply.json)).
> The raw schema-driven extract is in [`examples/mindrift-apply-extract.json`](examples/mindrift-apply-extract.json).
> A ranked/annotated view (roles sorted by fit to my profile) is in
> [`examples/mindrift-apply-ranked.csv`](examples/mindrift-apply-ranked.csv) — same converter, enriched JSON in.

## What it is
A small scraping project: Firecrawl does the fetching/extraction (via MCP, so you drive it in plain
English from Claude Code), and one tiny deterministic Python helper turns the extracted JSON into a
spreadsheet-ready CSV. The whole thing is documented by a **Firecrawl cheat sheet** so picking the
right tool is a glance, not a guess.

## The build
- **Stack:** Firecrawl MCP server + Claude Code (the agent) + a stdlib Python normalizer
  (`tools/json_to_csv.py`).
- **Key pieces:**
  - [`firecrawl-cheatsheet.md`](firecrawl-cheatsheet.md) — every Firecrawl tool + when to use it.
  - [`CLAUDE.md`](CLAUDE.md) — frames this folder as a scraping project and points at the cheat sheet.
  - [`tools/json_to_csv.py`](tools/json_to_csv.py) — flattens Firecrawl's extract JSON → clean CSV
    (+ pretty JSON). Deterministic and repeatable.

## Why it's built this way
Scraping is **probabilistic** (Firecrawl's LLM reads the page and pulls fields); the **CSV
conversion is deterministic** (code, not a model). That split is the point — the model handles the
messy reading, code guarantees the output is clean, repeatable, and never invents a value.

## Connect the MCP server
Run this once in your terminal with your own key (so the key never lands in chat or git), then
reload the window:

```bash
claude mcp add firecrawl -e FIRECRAWL_API_KEY=<your-fc-key> -- npx -y firecrawl-mcp
# then: Ctrl/Cmd+Shift+P -> "Developer: Reload Window"
# confirm:  /mcp   (firecrawl should show as connected)
```

Get a key at https://www.firecrawl.dev/app/api-keys. This registers Firecrawl at **local scope**
(stored in your private `~/.claude.json`, not committed). `.env.example` documents the key slot.

## Run it
```bash
# 1. (in Claude Code) scrape a page to confirm the connection returns markdown
#    e.g. "scrape mindrift.ai and show me the markdown"   -> firecrawl_scrape (1 credit)

# 2. (in Claude Code) map to find the real listings page, then extract against a JSON schema
#    e.g. firecrawl_map mindrift.ai -> /apply ; firecrawl_extract /apply with a {role, rate, status, url} schema
#    -> save the raw output to examples/mindrift-apply-extract.json

# 3. convert to a clean CSV (+ JSON):
python tools/json_to_csv.py examples/mindrift-apply-extract.json --out examples/mindrift-apply.csv

# 4. open examples/mindrift-apply.csv and check: row count matches the page, columns line up, no gaps.
```

## What I learned
- **Two configs, two reloads.** `claude mcp add` registers the server, but a running session only loads
  MCP tools at startup — so every config change needs a **window reload** to take effect. And **local
  scope didn't survive a reload** here; **user scope** (`--scope user`) is the durable choice.
- **Map before you guess.** The homepage had no job list — `firecrawl_map` surfaced `/apply` as the real
  listings page (and even previewed a role in the URL description). One cheap map call beat guessing URLs.
- **Scrape is cheap, extract is not.** A `firecrawl_scrape` cost **1 credit**; the schema-driven
  `firecrawl_extract` over the same page cost **133**. Scrape to explore, extract only when you need clean
  structured fields.
- **A tight schema = predictable columns.** Naming the exact fields (`role`, `max_hourly_rate_usd`,
  `status`, `apply_url`) made the output a clean table on the first pass — and the extractor correctly left
  one missing apply-link **blank instead of inventing it**.
- **Verify by counting.** The page showed 42 listings; the CSV had 42 rows. That count-match is the gate.

## Links
- **Code:** this folder.
- **Cheat sheet:** [`firecrawl-cheatsheet.md`](firecrawl-cheatsheet.md)

## Brand
Uses the AISA brand kit ([`../shared/brand/`](../shared/brand/)).

---
*Day 2 of a 7-day AI build challenge. Built with the WAT framework (Workflows · Agents · Tools).*
