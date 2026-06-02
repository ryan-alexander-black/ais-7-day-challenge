"""
build_email_html.py — assemble an issue's content JSON into a branded, email-safe
HTML newsletter ("Signal").

Email reality: table-based layout, inline styles, ~600px content column, PNG images
by URL/path (Gmail strips SVG and blocks data-URI <img>). Web fonts mostly won't load
in email clients, so headings use a Sora/Inter stack with a clean system fallback; the
brand is carried by colour, layout, the green signature accent, and the (image-based)
charts. Colours come from brand/tokens via tools/brand_kit.

`hero.image_path` and each `charts[].image_path` are used verbatim as <img src>. For a
local preview pass these are file paths; for send, the orchestrator replaces them with
hosted URLs (e.g. KIE upload_asset / the KIE hero URL) before calling this again.

CLI:
    python tools/build_email_html.py .tmp/issue.json --out .tmp/issue.html
"""
import argparse
import html
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from tools.brand_kit import COLOR

FONT_DISPLAY = "'Sora','Segoe UI',Roboto,Helvetica,Arial,sans-serif"
FONT_BODY = "'Inter','Segoe UI',Roboto,Helvetica,Arial,sans-serif"


def _img_src(p):
    """Hosted URLs pass through; local paths become file:// URIs so the preview
    opens in a browser. (At send, image_path values are hosted URLs.)"""
    if not p:
        return p
    # hosted URLs and relative paths pass through (relative = deployable example);
    # only absolute local paths become file:// URIs for local preview.
    if p.startswith(("http://", "https://", "cid:")) or not os.path.isabs(p):
        return p
    return Path(p).resolve().as_uri()


def _wordmark(name):
    """Render the masthead wordmark. For 'Signal over Noise', 'over' is a small
    muted connector and the dot is the brand accent."""
    dot = f'<span style="color:{COLOR["green_bright"]};">.</span>'
    if name.strip().lower() == "signal over noise":
        return (
            f'Signal'
            f'<span style="color:{COLOR["ink_300"]};font-weight:600;font-size:0.66em;"> over </span>'
            f'Noise{dot}'
        )
    return f"{html.escape(name)}{dot}"


def _inline(text):
    """Escape HTML, then render **bold** and simple links [text](url)."""
    text = html.escape(text, quote=False)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"\[(.+?)\]\((https?://[^\s)]+)\)",
                  rf'<a href="\2" style="color:{COLOR["green_deep"]};">\1</a>', text)
    return text


def _paras(text, *, size=17, color=None, lh=1.65):
    color = color or COLOR["ink_700"]
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text.strip()) if b.strip()]
    out = []
    for b in blocks:
        # escape + format inline FIRST, then turn single newlines into <br>
        # (escaping after inserting <br> would turn it into &lt;br&gt;)
        body = _inline(b).replace("\n", "<br>")
        out.append(
            f'<p style="margin:0 0 16px;font-family:{FONT_BODY};font-size:{size}px;'
            f'line-height:{lh};color:{color};">{body}</p>'
        )
    return "".join(out)


def build_html(issue):
    name = issue.get("newsletter_name", "Signal")
    tagline = issue.get("tagline", "")
    num = issue.get("issue_number", "")
    date = issue.get("date", "")
    meta = f"Issue {int(num):02d} &nbsp;·&nbsp; {date}" if str(num).isdigit() else date

    parts = []

    # ---- masthead -------------------------------------------------------
    parts.append(f"""
      <tr><td style="height:6px;background:{COLOR['green_brand']};font-size:0;line-height:0;">&nbsp;</td></tr>
      <tr><td style="padding:32px 40px 8px;background:{COLOR['ink_900']};">
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
          <td style="font-family:{FONT_DISPLAY};font-size:30px;font-weight:800;letter-spacing:-0.5px;color:{COLOR['white']};">
            {_wordmark(name)}
          </td>
          <td align="right" style="font-family:{FONT_BODY};font-size:12px;letter-spacing:1px;text-transform:uppercase;color:{COLOR['ink_300']};">{meta}</td>
        </tr></table>
        <div style="font-family:{FONT_BODY};font-size:13px;color:{COLOR['ink_300']};padding-top:4px;">{html.escape(tagline)}</div>
      </td></tr>""")

    # ---- hero -----------------------------------------------------------
    hero = issue.get("hero", {})
    if hero.get("image_path"):
        parts.append(f"""
      <tr><td style="background:{COLOR['ink_900']};padding:20px 40px 0;">
        <img src="{html.escape(_img_src(hero['image_path']))}" width="520" alt="{html.escape(hero.get('alt',''))}"
             style="display:block;width:100%;max-width:520px;height:auto;border-radius:12px;">
      </td></tr>""")
    parts.append(f'<tr><td style="height:8px;background:{COLOR["ink_900"]};font-size:0;">&nbsp;</td></tr>')

    # ---- topic + intro --------------------------------------------------
    parts.append(f"""
      <tr><td style="padding:36px 40px 8px;">
        <h1 style="margin:0 0 18px;font-family:{FONT_DISPLAY};font-size:30px;line-height:1.25;font-weight:800;letter-spacing:-0.5px;color:{COLOR['ink_900']};">{_inline(issue.get('topic',''))}</h1>
        {_paras(issue.get('intro',''), size=18)}
      </td></tr>""")

    # ---- charts: "By the numbers" --------------------------------------
    charts = [c for c in issue.get("charts", []) if c.get("image_path")]
    if charts:
        rows = ""
        for c in charts:
            rows += f"""
          <img src="{html.escape(_img_src(c['image_path']))}" width="520" alt="{html.escape(c.get('title',''))}"
               style="display:block;width:100%;max-width:520px;height:auto;border:1px solid {COLOR['ink_100']};border-radius:14px;margin:0 0 20px;">"""
        parts.append(f"""
      <tr><td style="padding:8px 40px 4px;">
        <div style="font-family:{FONT_BODY};font-size:12px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;color:{COLOR['green_deep']};margin-bottom:14px;">By the numbers</div>
        {rows}
      </td></tr>""")

    # ---- sections -------------------------------------------------------
    for s in issue.get("sections", []):
        block = f"""
      <tr><td style="padding:16px 40px 0;">
        <h2 style="margin:0 0 12px;font-family:{FONT_DISPLAY};font-size:22px;line-height:1.3;font-weight:700;color:{COLOR['ink_900']};">{_inline(s.get('heading',''))}</h2>
        {_paras(s.get('body',''))}"""
        if s.get("takeaway"):
            block += f"""
        <table role="presentation" width="100%" cellpadding="0" cellspacing="0"><tr>
          <td style="border-left:4px solid {COLOR['green_brand']};background:{COLOR['ink_50']};padding:14px 18px;border-radius:6px;">
            <div style="font-family:{FONT_BODY};font-size:16px;line-height:1.5;color:{COLOR['ink_800']};"><strong>Takeaway:</strong> {_inline(s['takeaway'])}</div>
          </td></tr></table>"""
        block += "\n      </td></tr>"
        parts.append(block)

    # ---- CTA ------------------------------------------------------------
    cta = issue.get("cta") or {}
    if cta.get("text") and cta.get("url"):
        parts.append(f"""
      <tr><td style="padding:28px 40px 8px;">
        <table role="presentation" cellpadding="0" cellspacing="0"><tr>
          <td style="background:{COLOR['green_brand']};border-radius:10px;">
            <a href="{html.escape(cta['url'])}" style="display:inline-block;padding:14px 28px;font-family:{FONT_BODY};font-size:16px;font-weight:700;color:{COLOR['ink_900']};text-decoration:none;">{html.escape(cta['text'])} &rarr;</a>
          </td></tr></table>
      </td></tr>""")

    # ---- sources --------------------------------------------------------
    sources = issue.get("sources", [])
    if sources:
        items = "".join(
            f'<li style="margin:0 0 6px;"><a href="{html.escape(s.get("url",""))}" style="color:{COLOR["ink_400"]};">{_inline(s.get("title", s.get("url","")))}</a></li>'
            for s in sources
        )
        parts.append(f"""
      <tr><td style="padding:24px 40px 0;">
        <div style="font-family:{FONT_BODY};font-size:12px;font-weight:700;letter-spacing:1.5px;text-transform:uppercase;color:{COLOR['ink_400']};margin-bottom:8px;">Sources</div>
        <ul style="margin:0;padding:0 0 0 18px;font-family:{FONT_BODY};font-size:13px;line-height:1.5;color:{COLOR['ink_400']};">{items}</ul>
      </td></tr>""")

    # ---- footer ---------------------------------------------------------
    parts.append(f"""
      <tr><td style="padding:32px 40px;border-top:1px solid {COLOR['ink_100']};margin-top:16px;">
        <div style="font-family:{FONT_BODY};font-size:13px;line-height:1.6;color:{COLOR['ink_400']};">
          <strong style="color:{COLOR['ink_700']};">{html.escape(name)}</strong> — practical AI for business owners, by Ryan Alexander Black.<br>
          You're receiving this because you signed up for {html.escape(name)}.
          &nbsp;<a href="#" style="color:{COLOR['ink_400']};">Unsubscribe</a>
        </div>
      </td></tr>""")

    preheader = html.escape(issue.get("preview_text", ""))
    body_rows = "".join(parts)
    return f"""<!DOCTYPE html>
<html lang="en"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="color-scheme" content="light only">
<title>{html.escape(issue.get('subject_line', issue.get('topic','')))}</title>
</head>
<body style="margin:0;padding:0;background:{COLOR['ink_100']};">
<span style="display:none;max-height:0;overflow:hidden;opacity:0;">{preheader}</span>
<table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:{COLOR['ink_100']};">
  <tr><td align="center" style="padding:24px 12px;">
    <table role="presentation" width="600" cellpadding="0" cellspacing="0" style="width:600px;max-width:600px;background:{COLOR['white']};border-radius:18px;overflow:hidden;box-shadow:0 12px 32px -8px rgba(10,15,13,0.18);">
      {body_rows}
    </table>
  </td></tr>
</table>
</body></html>
"""


def main():
    ap = argparse.ArgumentParser(description="Assemble issue JSON into branded email HTML.")
    ap.add_argument("issue_json")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    with open(a.issue_json, encoding="utf-8") as f:
        issue = json.load(f)
    out = a.out or a.issue_json.replace(".json", ".html")
    html_str = build_html(issue)
    with open(out, "w", encoding="utf-8") as f:
        f.write(html_str)
    print(f"OK — assembled email HTML ({len(html_str)} chars) -> {out}")


if __name__ == "__main__":
    main()
