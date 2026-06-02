# Workflow — Newsletter Automation ("Signal")

**Objective:** Take a single topic and produce + send a branded HTML newsletter for
non-technical **business owners**: research it (cited), write it in AISA brand voice,
generate on-brand data charts + an editorial hero image, assemble responsive HTML, and
send via email.

**Newsletter:** *Signal over Noise* — tagline "The AI signals worth acting on — and the noise
to skip." (Masthead renders "Noise" muted + struck-through so the wordmark performs the promise.)
For business owners who want AI that pays off, minus the hype. The pipeline is itself a portfolio
artifact (an end-to-end AI system Ryan architected), so favour clean, demonstrable architecture.

**Audience & voice:** Business owners who want to *use* AI in their org but don't need
the technical detail (that's what they hire someone like Ryan for). Follow `brand/BRAND.md`
tone: plain, concrete, outcome-first, zero hype/jargon. Litmus test: would a smart CEO who
hates fluff nod along?

---

## Inputs
- `topic` (string) — the issue's subject. *(Day-1: "Where to start with AI in your business: the 5 highest-ROI moves for 2026")*
- `issue_number` (int), `date` (ISO) — defaults: next number, today.
- `recipient` (email) — defaults to `NEWSLETTER_TEST_RECIPIENT` in `.env` for test sends.

## Required config (`.env`)
- `PERPLEXITY_API_KEY` — research engine (Perplexity Sonar). ~1¢/issue.
- KIE creative suite — hero image via the **TFS Creative Suite KIE** MCP server (already connected; no key in `.env`).
- Send — via the **Zapier** Gmail action (MCP, already connected). *(Backlog: replace with a Gmail API tool, `tools/send_email.py`.)*

---

## Pipeline (the agent orchestrates these in order)

1. **Research** — `tools/research_topic.py --topic "<topic>" --out .tmp/research.json`
   → cited synthesis + sources from Perplexity Sonar. Prompted to surface concrete
   **stats with numbers** (good for charts) and **real examples**.

2. **Write** — the agent (reasoning layer) turns `.tmp/research.json` into the
   **content JSON** (schema below) → `.tmp/issue.json`. Brand voice. Every stat used in a
   chart must trace to a research source. *(v1: agent writes. Upgrade path: a Claude-SDK
   `tools/write_issue.py` so the pipeline runs unattended / on cron.)*

3. **Charts** — `tools/build_charts.py .tmp/issue.json --outdir .tmp/charts`
   → renders each entry in `charts[]` to an on-brand PNG (Signal-green bars, Inter/Sora
   text as vector paths). Writes the PNG path back into each chart object.
   *Why code, not the image model: diffusion models garble numbers/labels — data viz must be
   deterministic and accurate.*

4. **Hero image** — KIE `generate_image` (MCP). Editorial/conceptual, NOT data.
   Model: `nano-banana` (nano-banana-pro, ~$0.12, 16:9) for the real hero; `z-image`
   (~$0.01) for cheap drafts. Use the `hero.image_prompt` from the content JSON; keep it
   abstract/architectural (node/graph/network motifs are on-brand) — never ask it to render
   charts or fine text. Save the returned image, set `hero.image_path`.

5. **Assemble** — first **host the chart PNGs** (Gmail won't render local paths or data-URIs):
   `tools/host_image.py <chart.png>` → temp public URL, then KIE `upload_asset(sourceUrl=…)`
   (MCP) → permanent KIE-blob URL. Write those URLs (and the KIE hero URL) into the issue
   JSON's `image_path` fields. Then `tools/build_email_html.py .tmp/issue.json --out
   .tmp/issue.html` (inline styles, table layout, brand tokens; hosted URLs pass through,
   local paths become file:// for preview).
   *Do NOT base64-upload chart bytes through the agent context — it truncates (~10k chars).
   host_image.py → upload_asset(sourceUrl) avoids that entirely.*

6. **Verify (gate)** — `tools/preview_email.py .tmp/issue.html --out .tmp/email_preview.png`
   (headless Edge/Chrome → full-email PNG) and inspect the chart PNGs, per the
   "verify visuals by rendering" rule. **Show Ryan; get explicit go before sending.**

7. **Send** — Zapier `execute_zapier_write_action`, action `message` (Gmail "Send Email").
   Params: `to`, `subject`=`subject_line`, `body`=the assembled HTML (minified), `body_type`=`html`,
   `from_name`=`Signal over Noise`. Gmail must be connected once (the enable step returns an auth URL).
   The HTML body (~14k chars) transmits fine through the param; confirm `status: SUCCESS` +
   message id in the result.

---

## Content JSON schema (the contract between Write and the builders)
```jsonc
{
  "newsletter_name": "Signal",
  "tagline": "Practical AI for business owners.",
  "issue_number": 1,
  "date": "2026-06-02",
  "topic": "…",
  "subject_line": "…",          // email subject (<~60 chars)
  "preview_text": "…",          // inbox preview snippet (<~110 chars)
  "hero": {
    "image_prompt": "…",        // for KIE — abstract/editorial, on-brand, no text
    "alt": "…",
    "image_path": ""            // filled after generation
  },
  "intro": "1–3 short paragraphs, plain language.",
  "sections": [
    { "heading": "…", "body": "…", "takeaway": "one-line bolded takeaway (optional)" }
  ],
  "charts": [
    {
      "id": "adoption",
      "type": "hbar",           // "hbar" (ranked, label-heavy) | "vbar"
      "title": "…",
      "caption": "…",           // optional sub-line
      "unit": "%",              // appended to value labels ("" for none)
      "axis_max": 100,          // optional — fixed bar ceiling (e.g. 100 for share-of-population %); omit to scale to the largest value
      "source": "…",            // attribution shown under the chart
      "data": [ { "label": "…", "value": 42 } ],
      "image_path": ""          // filled by build_charts.py
    }
  ],
  "cta": { "text": "…", "url": "https://…" },   // optional
  "sources": [ { "title": "…", "url": "https://…" } ]
}
```

---

## Edge cases & learnings
- **No numeric stats found?** Skip `charts[]` (don't fabricate numbers); lean on the hero +
  pull-quotes. Never invent data to fill a chart.
- **Stat with no source** → drop it. Every chart number must trace to `sources`.
- **Hero image off-brand / has gibberish text** → regenerate with a more abstract prompt
  (drop any words from the prompt) or fall back to `z-image`; worst case ship without a hero.
- **Email client quirks:** inline styles only, table-based layout, max ~600px content width,
  PNG (not SVG) for charts — Gmail strips SVG. Dark-mode: keep a light card on any bg.
- **Cost:** ~1¢ research + ~$0.12 hero ≈ **$0.13/issue**. Charts are free (code). Confirm with
  Ryan before re-running KIE on failure (paid credits).
- **Idempotent:** re-running rebuilds `.tmp/` artifacts; nothing sends without step 6's go.
