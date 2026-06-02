# Day 1 — Newsletter Automation ("Signal over Noise")

Give it a **topic** and it produces a finished, on-brand newsletter: researched (with
citations), written in a defined brand voice, with **accurate data charts** and an editorial
hero image, assembled as an email-safe HTML email, verified by rendering, and sent.

![Signal over Noise — Issue 01](examples/signal-over-noise-01-preview.png)

> The image above is the real, unedited output of this pipeline (Issue 01). The full HTML is in
> [`examples/signal-over-noise-01.html`](examples/signal-over-noise-01.html) — open it in a browser.

## Why it's built this way
The pipeline is **probabilistic where it should be** and **deterministic where it must be** — that
split is what makes it reliable:

| Stage | How | Why |
|---|---|---|
| **Research** | Perplexity Sonar (`sonar-pro`) → cited synthesis + sources | real, current facts with attribution |
| **Write** | LLM reasoning → structured content JSON (brand voice) | the creative/judgment layer |
| **Charts** | **code** (Pillow + brand tokens) → PNG | diffusion image models garble numbers/labels — data viz must be exact |
| **Hero image** | an image API (editorial art only, no text) | the *one* place generative imagery fits |
| **Assemble** | content JSON → email-safe HTML (inline styles, tables, ~600px, hosted PNGs) | renders across email clients |
| **Verify** | headless Edge/Chrome → full-email PNG | nothing sends unseen |
| **Send** | test channel (Gmail) for drafts; an ESP for production | — |

Each provider is a **swappable slot** — the research engine, image generator, and send channel
are all replaceable without touching the architecture.

## The tools (`tools/`)
- `research_topic.py` — Perplexity Sonar → cited research JSON.
- `build_charts.py` — content JSON → on-brand PNG charts (real Sora/Inter fonts via Pillow).
- `build_email_html.py` — content JSON → responsive, email-safe HTML.
- `preview_email.py` — HTML → PNG via headless browser (the verify gate).
- `host_image.py` — local image → public URL (email needs hosted images, not local paths).
- `brand_kit.py` — loads the brand tokens + fonts (shared helper).

Brand colours/fonts come from the challenge's shared kit at [`../shared/brand/`](../shared/brand/)
(tokens are the source of truth). The content schema and full SOP are in [`workflow.md`](workflow.md).

## Run it
```bash
python -m venv .venv && .venv\Scripts\activate     # Windows
pip install -r requirements.txt
copy .env.example .env                              # add your PERPLEXITY_API_KEY

# Charts + HTML + preview run fully locally on the example (no keys needed):
python tools/build_charts.py examples/issue.json --outdir examples/assets
python tools/build_email_html.py examples/issue.json --out examples/out.html
python tools/preview_email.py examples/out.html --out examples/out.png

# Full run from a topic needs a Perplexity key:
python tools/research_topic.py --topic "Your topic here" --out .tmp/research.json
```

## Going to a real audience
A test send to your own inbox is **not** production. Before a real list you need: an ESP (not
personal Gmail), a working **unsubscribe** link, a **physical postal address** in the footer
(CAN-SPAM/GDPR/CASL), honest opt-in wording, an authenticated sending domain (SPF/DKIM/DMARC),
and **permanent image hosting** (generated-image URLs expire).

---
*Day 1 of a 7-day AI build challenge. Built with the WAT framework (Workflows · Agents · Tools).*
