# Firecrawl MCP — cheat sheet

Firecrawl turns websites into clean, LLM-ready data. Connected as an **MCP server**, its tools
show up inside Claude Code so you can scrape, crawl, and extract by just asking. This is the
quick reference for *which tool to reach for* and the gotchas that bite.

## Pick the right tool in one line
| You want… | Use | Why |
|---|---|---|
| **One page's content** (text/markdown) | `firecrawl_scrape` | fastest, one URL in → clean markdown out |
| **Specific fields as structured data** (price, title, etc.) | `firecrawl_extract` | LLM pulls fields against a schema → JSON records |
| **Every URL on a site** | `firecrawl_map` | discovers links fast; run this *before* a crawl |
| **Many pages' content under a domain** | `firecrawl_crawl` | follows links across the site (async, heavy) |
| **Status of a running crawl** | `firecrawl_check_crawl_status` | poll the job id |
| **Find pages you don't have URLs for** | `firecrawl_search` | web search, optionally scrapes the hits |

Rule of thumb: **one page → scrape · structured fields → extract · whole site → map then crawl ·
don't know the URLs → search.**

---

## `firecrawl_scrape` — single page → markdown
The workhorse. Give it one URL, get back clean content (markdown by default; html/links/screenshot
optional). Use it to read a page, grab an article, or sanity-check that Firecrawl can reach a site.
- **Key params:** `url`, `formats` (`["markdown"]`, `["html"]`, `["links"]`…), `onlyMainContent`
  (strips nav/footer — usually `true`), `waitFor` (ms, for JS-heavy pages).
- **Cost/notes:** ~1 credit/page. Renders JS, so SPA content comes through. If a page looks empty,
  bump `waitFor` or drop `onlyMainContent`.

## `firecrawl_extract` — structured fields → JSON  ⭐ the CSV deliverable
Point it at one or more URLs **plus a JSON schema (or a prompt)** describing the fields you want;
its LLM returns clean records matching that shape. This is what we use to turn a listings page
into rows.
- **Key params:** `urls` (array), `schema` (JSON Schema of the fields), `prompt` (plain-English
  alternative/supplement), `enableWebSearch` (let it look beyond the page — usually `false`).
- **Cost/notes:** pricier than scrape (it runs an LLM). Define the schema tightly — name the exact
  fields and types so columns are predictable. For a list of items, model it as an **array of
  objects** (e.g. `{ "listings": [ { "title": "string", "price": "number", "url": "string" } ] }`).
  Missing field on a page → leave it null; **never invent values**.

## `firecrawl_map` — discover all URLs
Returns the site's URLs quickly (sitemap + link discovery). Use it to scope a job before crawling,
or to gather the list of listing-detail pages you'll then `extract` over.
- **Key params:** `url`, `search` (filter URLs by keyword), `limit`.
- **Cost/notes:** cheap and fast — it doesn't fetch full page content, just URLs.

## `firecrawl_crawl` — many pages under a domain
Follows links from a starting URL and scrapes each page. Powerful but **async and token-heavy** —
it can return a lot. Prefer `map` + targeted `scrape`/`extract` unless you genuinely need the whole
site.
- **Key params:** `url`, `limit` (cap pages — always set this), `maxDepth`, `includePaths` /
  `excludePaths`, `scrapeOptions`.
- **Cost/notes:** returns a **job id**; poll with `check_crawl_status`. Set a `limit` to avoid a
  surprise credit bill and a flood of tokens. Confirm scope before launching a big crawl.

## `firecrawl_check_crawl_status` — poll a crawl
Give it the crawl **job id** to see progress / collect results once `completed`.

## `firecrawl_search` — find pages
Web search that can also scrape the results in one call. Use when you don't already have the URLs.
- **Key params:** `query`, `limit`, `scrapeOptions` (scrape each result or just return links).

---

## Gotchas (the stuff that actually bites)
- **Respect robots.txt and the site's Terms of Service.** Scrape public data, throttle, and don't
  hammer. This is the professional + legal line.
- **Don't fabricate missing fields.** If a listing has no price, the cell stays empty — a blank is
  honest, a guess is a bug.
- **Pagination:** a listings page often shows only page 1. Use `firecrawl_map` (or pass multiple
  page URLs) to cover all items, then `extract` across them.
- **JS-rendered pages** render fine, but if content is missing increase `waitFor` or turn off
  `onlyMainContent`.
- **Credits cost money.** `scrape`/`map` are cheap; `extract` and `crawl` cost more. Set `limit` on
  crawls and confirm scope before big jobs.
- **Verify the output, don't trust it.** Open the CSV: row count should match the page, columns
  should line up, no garbled or duplicated rows. Re-run with a tighter schema if not.
