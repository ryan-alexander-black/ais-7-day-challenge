# AIS 7 Day Challenge — Ryan Alexander Black

Seven days, seven builds. One new project each day, shipped publicly as part of the **AIS** challenge (Skool). By day 7 it's seven portfolio pieces in one place.

> This is a standalone repo (its own git + GitHub), separate from the private AISA hub. Branded with the [AISA brand kit](shared/brand/BRAND.md) (a copy lives in `shared/brand/`).

## The days
| Day | Project | What it is | Status | Live |
|-----|---------|------------|--------|------|
| 1 | [Newsletter Automation](day-1/) — *"Signal over Noise"* | Topic → researched, brand-voiced, charted, sent HTML newsletter | ✅ | [example](day-1/examples/signal-over-noise-01.html) |
| 2 | [Firecrawl Scraper](day-2/) | Connect the Firecrawl MCP server → scrape a listings site → clean CSV + JSON | ✅ | [example CSV](day-2/examples/mindrift-apply.csv) |
| 3 | _tbd_ | — | ⬜ | — |
| 4 | _tbd_ | — | ⬜ | — |
| 5 | _tbd_ | — | ⬜ | — |
| 6 | _tbd_ | — | ⬜ | — |
| 7 | _tbd_ | — | ⬜ | — |

## Structure
```
ais-7-day-challenge/
  shared/brand/      # the brand kit, shared by every day (tokens + logos + guide)
  _day-template/     # copy this to start a new day
  day-1/ … day-7/    # one folder per day
```

## Start a new day
1. Copy the template: `cp -r _day-template day-N`
2. Build the day's project inside it.
3. Fill in `day-N/README.md` (what it is, the stack, what you learned, live link).
4. Commit: `git add -A && git commit -m "Day N: <project>"`
5. Update the table above.

## Branding a day
- **Static/simple day:** reference `../shared/brand/` directly.
- **Deployed day (Vercel etc.):** copy the needed token files from `shared/brand/tokens/` **into** that day's folder (a deploy only uploads its own folder). Use `shared/brand/BRAND.md` as the guide.

## Deploying a single day
Each day can deploy on its own — on Vercel, set the project **root directory** to `day-N/`. No need to split the repo.
