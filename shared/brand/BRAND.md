# AISA Brand Guide — Ryan Alexander Black

**Palette:** Signal Green · **Version:** 1.0.0 · **Owner:** Ryan Alexander Black

The single human-readable reference for the brand. Hex/font values here mirror [`tokens/brand.json`](tokens/brand.json) — **tokens are the source of truth**; if anything ever disagrees, the token files win.

---

## 1. Foundation

**Who:** Ryan Alexander Black — an AI-native builder architecting whole systems, on the path to **AI Solutions Architect**.

**Positioning line:**
> *Business-strong builder who architects whole systems — turning ideas into working AI software, end to end.*

**Personality (5 adjectives):** Architectural · Precise · Fresh · Confident · Human.

**Tone of voice**
- **Do:** speak plainly and concretely; lead with the outcome; show the system thinking; sound senior and calm.
- **Don't:** hype, buzzword-stack ("revolutionary AI-powered synergy"), over-promise, or hide behind jargon.
- **Litmus test:** would this sound right said out loud to a smart CTO who hates fluff? If yes, ship it.

---

## 2. Logo

| Asset | File | Use |
|---|---|---|
| **Primary mark ("A")** | [`logo/logo-mark.svg`](logo/logo-mark.svg) | The identity stamp — favicon, avatar, header lockup, anywhere small or official. Default mark. |
| Secondary "systems" mark | [`logo/logo-mark-systems.svg`](logo/logo-mark-systems.svg) | The conceptual/illustrative mark — hero graphics, slide dividers, social banners, loading states. Use at **≥40px** only (it gets muddy small). |
| Wordmark lockup | [`logo/logo-wordmark.svg`](logo/logo-wordmark.svg) | Headers, CV, decks, email signature — the primary signature |
| Monogram | [`logo/monogram-rab.svg`](logo/monogram-rab.svg) | Avatars, GitHub, social, favicons where "RAB" is preferred |
| Favicon | [`logo/favicon.svg`](logo/favicon.svg) | Browser tab / PWA icon (the "A" mark on ink) |

**Two marks, one family.** Both are a triangle built from connected nodes in Signal green — structure (triangle/trinity) + systems (nodes).
- The **primary mark** is three connected nodes forming an upward triangle that reads as an **A** — *Architect* and *Alexander*. It's the distilled identity mark: simple, scales flawlessly to 16px, ties to the name. **Use this by default.**
- The **systems mark** is the constellation triangle with a centre-to-apex spine — a connected system seen whole (the holistic, end-to-end story). Richer, so reserve it for larger sizes.

**Naming forms**
- **Formal wordmark:** *Ryan Alexander Black* — CV, contracts, portfolio header.
- **Short lockup:** *Ryan Black* — conversational, bylines, tight spaces.
- **Monogram:** *RAB* — avatars/icons.
- **Tagline:** *AI Solutions Architect* (the AISA concept).

**Clear space:** keep padding ≥ the height of one node around the mark. **Min size:** mark ≥ 24px; wordmark ≥ 160px wide (drop the tagline below ~200px wide).

**Don't:** recolour the mark off-brand, stretch it, add shadows/outlines, rotate it, or place the green mark on a low-contrast green/teal background.

**Outlined (font-free) versions** — for print, Canva, Google Slides, or any machine without Sora/Inter, use these (text is already converted to vector paths, so they render identically anywhere):
- [`logo/logo-wordmark-outlined.svg`](logo/logo-wordmark-outlined.svg) — for **light** backgrounds (name in ink).
- [`logo/logo-wordmark-outlined-dark.svg`](logo/logo-wordmark-outlined-dark.svg) — for **dark** backgrounds (name in light, bright-green tagline).
- [`logo/monogram-rab-outlined.svg`](logo/monogram-rab-outlined.svg).

> Regenerate them after any wordmark/font/colour change: `python tools/build_outlined_logos.py` (uses [`tools/text_to_svg_paths.py`](../tools/text_to_svg_paths.py); fetches the fonts on first run). The plain `logo-wordmark.svg` / `monogram-rab.svg` keep live, editable text — edit those, then re-run the build to refresh the outlined copies.

---

## 3. Colour

### Signature green
| Token | Hex | Where |
|---|---|---|
| `green.brand` | `#11D38B` | Core brand green (signal emerald) — **fills, buttons, the mark**. *Not for small text on white.* |
| `green.bright` | `#2EE6A6` | Accent/glow on **dark** backgrounds; AA as text on dark (~12:1) |
| `green.deep` | `#047857` | Accent **text & links on light** backgrounds (AA, 5.5:1) |

### Neutrals — green-tinted charcoal ("ink")
`50 #F5F8F6` · `100 #E6EBE8` · `200 #CDD6D1` · `300 #9FB0A8` · `400 #5C6B64` · `500 #3A4742` · `600 #2A3530` · `700 #1E2723` · `800 #121917` · `900 #0A0F0D` · plus `white #FFFFFF`.

### Theme mapping (semantic — use these, not raw hex, in product UI)
| Role | Light | Dark |
|---|---|---|
| `bg` | `#FFFFFF` | `#0A0F0D` |
| `surface` | `#F5F8F6` | `#121917` |
| `elevated` | `#FFFFFF` | `#1E2723` |
| `border` | `#E6EBE8` | `#1E2723` |
| `text` | `#0A0F0D` | `#E8F0EC` |
| `text-muted` | `#5C6B64` | `#9FB0A8` |
| `accent` (text/links) | `#047857` | `#2EE6A6` |
| `accent-solid` (fills) | `#11D38B` | `#11D38B` |
| `accent-contrast` (label on green fill) | `#0A0F0D` | `#0A0F0D` |

### Semantic status (functional only)
`success #11D38B/#2EE6A6` · `warning #B45309/#FBBF24` · `error #DC2626/#F87171` · `info #0F766E/#2DD4BF` (teal, **not** blue).
**Red is reserved for true error states only — it is never a brand colour** (a deliberate break from past black/grey/red brands).

### The three contrast rules that matter
1. **Body text** = `text` on `bg` (light 19:1, dark 16:1). ✓
2. **Links/accent text** = `accent` (`#047857` light / `#2EE6A6` dark). **Never `#11D38B` as small text on white** — it's 2.0:1 and fails.
3. **Label on a green button** = dark `accent-contrast` `#0A0F0D` (9.9:1), **never white** (2.0:1, fails). Dark-text-on-bright-green is the intended button look.

All values verified against **WCAG 2.1 AA**. See the live ratios in [`preview/index.html`](preview/index.html).

---

## 4. Typography

| Role | Font | Weights | Notes |
|---|---|---|---|
| Display / headings | **Sora** | 600–800 | Bold, geometric, distinctive. Tighten tracking `-0.02em` on large sizes. |
| Body / UI | **Inter** | 400–600 | Neutral, highly legible workhorse. |
| Mono / specs | **JetBrains Mono** | 400–500 | Code, data labels, technical detail — leans into the architect identity. |

All three are free (Google Fonts / open source) and travel into any project. Load:
```html
<link href="https://fonts.googleapis.com/css2?family=Sora:wght@500;600;700;800&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap" rel="stylesheet">
```

**Type scale:** 12 · 14 · 16 (base) · 18 · 24 · 32 · 48 · 64. Headings = Sora; body ≥16px = Inter; technical/labels = JetBrains Mono. Pairing rule: **one display line, calm body** — let Sora headlines carry the personality and keep body neutral.

---

## 5. Look & feel

- **Spacing scale:** 4 · 8 · 12 · 16 · 24 · 32 · 48 · 64.
- **Radius:** `sm 6` · `md 10` · `lg 16` · `xl 24` · `full`. Default to `md`/`lg` — soft but not pill-round.
- **Elevation:** subtle neutral shadows on light; on dark prefer **borders + the green `glow`** over heavy shadows.
- **Signature move:** dark surface + a single bright-green accent (button, line, the mark) with a soft glow. Use green as a *signal*, not wallpaper — roughly one confident green moment per view.
- **Imagery/iconography:** thin-to-medium line icons, geometric, rounded joins (matching the mark). Node/graph/architecture motifs are on-brand.

---

## 6. Files in this kit
```
brand/
  BRAND.md                 ← you are here
  README.md                ← 60-second "use this in a new project"
  tokens/
    brand.json             ← source of truth (all values)
    brand-tokens.css       ← CSS variables (light + dark)
    tailwind.brand.js      ← Tailwind preset
  logo/  (logo-mark "A", logo-mark-systems, wordmark, monogram, favicon — all SVG)
         (+ *-outlined.svg = font-free versions for print/Canva/Slides)
  preview/index.html       ← open in a browser to see everything
tools/   build_outlined_logos.py, text_to_svg_paths.py  ← regenerate the outlined logos
```

**Versioning:** bump the version in this file + `brand.json` together when colours/fonts change. Treat the brand kit as a dependency of every project.
