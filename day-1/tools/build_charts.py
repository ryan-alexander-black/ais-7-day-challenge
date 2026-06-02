"""
build_charts.py — render an issue's charts[] to on-brand PNG images.

Why code (not an image model): diffusion models garble numbers and labels. Data
viz must be deterministic and accurate. Colours come from brand/tokens via
tools/brand_kit; text is the real Sora/Inter (variable) fonts rasterised with
Pillow (clean glyphs, exact brand type). Rendered 2x and downscaled for crispness.

Reads the content JSON (see workflows/newsletter_automation.md), renders each chart,
and writes the PNG path back into each chart object ("image_path").

CLI:
    python tools/build_charts.py .tmp/issue.json --outdir .tmp/charts
"""
import argparse
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from PIL import Image, ImageDraw, ImageFont

from tools.brand_kit import COLOR, FONTS, ensure_fonts

SS = 2              # supersample factor (render 2x, downscale → crisp)
W = 1200            # logical width (≈2x a 600px email column)
PAD = 56
TITLE_SIZE = 32
CAP_SIZE = 17
LABEL_SIZE = 19
VALUE_SIZE = 19
SRC_SIZE = 15
ROW_LABEL_H = 30
ROW_GAP = 12
BAR_H = 38
ROW_AFTER = 30
VALUE_GUTTER = 120
BAR_RADIUS = 8

_font_cache = {}


def _font(family, size, weight):
    key = (family, size, weight)
    if key in _font_cache:
        return _font_cache[key]
    f = ImageFont.truetype(FONTS[family], size)
    try:
        for ax_vals in [f.get_variation_axes()]:
            vals = []
            for ax in ax_vals:
                name = ax["name"]
                name = name.decode() if isinstance(name, (bytes, bytearray)) else name
                low = name.lower()
                if "weight" in low:
                    vals.append(weight)
                elif "optical" in low:
                    vals.append(size)
                else:
                    vals.append(ax.get("default", ax.get("minimum", 0)))
            f.set_variation_by_axes(vals)
    except Exception:
        pass  # static font or no fvar — size/weight already applied
    _font_cache[key] = f
    return f


def _fmt(value, unit):
    num = int(value) if float(value).is_integer() else round(float(value), 1)
    unit = (unit or "").strip()
    if unit.startswith("$"):
        return f"{unit}{num}"
    return f"{num}{unit}"


def render_chart(chart, out_path):
    ensure_fonts()
    data = chart["data"]
    unit = chart.get("unit", "")
    title = chart.get("title", "")
    caption = chart.get("caption", "")
    source = chart.get("source", "")

    values = [float(d["value"]) for d in data]
    # Bars scale to the largest value by default; set "axis_max" (e.g. 100 for a
    # share-of-population %) when bars should be read against a fixed ceiling.
    axis_max = float(chart["axis_max"]) if chart.get("axis_max") else max(values)
    axis_max = axis_max or 1.0

    # ---- vertical layout (logical px) ----
    y = PAD + TITLE_SIZE
    title_baseline_block = y
    y += 10
    cap_y = None
    if caption:
        y += CAP_SIZE + 4
        cap_y = y
    y += 34
    rows = []
    for d in data:
        label_y = y
        bar_top = y + ROW_LABEL_H + ROW_GAP
        rows.append((d, label_y, bar_top))
        y = bar_top + BAR_H + ROW_AFTER
    src_y = None
    if source:
        y += 6
        src_y = y
        y += SRC_SIZE
    height = int(y + PAD)

    # ---- draw at SS scale ----
    img = Image.new("RGB", (W * SS, height * SS), COLOR["white"])
    dr = ImageDraw.Draw(img)

    def text(s, x, yb, size, family, weight, fill, anchor="ls"):
        dr.text((x * SS, yb * SS), s, font=_font(family, size * SS, weight),
                fill=fill, anchor=anchor)

    def rrect(x0, y0, x1, y1, r, fill):
        dr.rounded_rectangle([x0 * SS, y0 * SS, x1 * SS, y1 * SS], radius=r * SS, fill=fill)

    plot_x0, plot_x1 = PAD, W - PAD
    bar_track_w = (plot_x1 - plot_x0) - VALUE_GUTTER

    # title (Sora bold) — anchor "ls" = left baseline
    text(title, PAD, title_baseline_block, TITLE_SIZE, "Sora", 700, COLOR["ink_900"])
    if cap_y:
        text(caption, PAD, cap_y, CAP_SIZE, "Inter", 400, COLOR["ink_400"])

    for d, label_y, bar_top in rows:
        val = float(d["value"])
        text(str(d["label"]), plot_x0, label_y + LABEL_SIZE, LABEL_SIZE, "Inter", 600,
             COLOR["ink_900"])
        rrect(plot_x0, bar_top, plot_x0 + bar_track_w, bar_top + BAR_H, BAR_RADIUS,
              COLOR["ink_100"])
        fill_w = max(BAR_H, (val / axis_max) * bar_track_w)  # >= BAR_H so the rounded cap looks right
        rrect(plot_x0, bar_top, plot_x0 + fill_w, bar_top + BAR_H, BAR_RADIUS,
              COLOR["green_brand"])
        text(_fmt(val, unit), plot_x0 + fill_w + 14, bar_top + BAR_H / 2, VALUE_SIZE,
             "Sora", 700, COLOR["green_deep"], anchor="lm")

    if src_y:
        text(f"Source: {source}", PAD, src_y + SRC_SIZE, SRC_SIZE, "Inter", 400,
             COLOR["ink_400"])

    img = img.resize((W, height), Image.LANCZOS)
    img.save(out_path)
    return out_path


def main():
    ap = argparse.ArgumentParser(description="Render issue charts[] to on-brand PNGs.")
    ap.add_argument("issue_json")
    ap.add_argument("--outdir", default=None)
    a = ap.parse_args()

    with open(a.issue_json, encoding="utf-8") as f:
        issue = json.load(f)
    outdir = a.outdir or os.path.join(os.path.dirname(a.issue_json), "charts")
    os.makedirs(outdir, exist_ok=True)

    charts = issue.get("charts", [])
    if not charts:
        print("No charts[] in issue — nothing to render.")
        return
    for chart in charts:
        out = os.path.join(outdir, f"chart_{chart['id']}.png")
        render_chart(chart, out)
        chart["image_path"] = out
        print(f"  rendered chart '{chart['id']}' -> {out}")

    with open(a.issue_json, "w", encoding="utf-8") as f:
        json.dump(issue, f, indent=2, ensure_ascii=False)
    print(f"OK — {len(charts)} chart(s); image_path written back to {a.issue_json}")


if __name__ == "__main__":
    main()
