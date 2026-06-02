"""
brand_kit.py — shared brand helpers for the execution layer.

Single source of truth is brand/tokens/brand.json; this module loads it and
exposes the colour map + the brand fonts (fetched on first use) so generated
graphics (charts, etc.) stay on-brand.

Importable:
    from tools.brand_kit import COLOR, FONTS, ensure_fonts
"""
import json
import os
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Brand tokens are shared across the challenge at <repo>/shared/brand/tokens.
TOKENS_PATH = os.path.join(ROOT, "..", "shared", "brand", "tokens", "brand.json")
FONT_DIR = os.path.join(ROOT, ".tmp", "fonts")

_FONT_URLS = {
    "Sora": "https://raw.githubusercontent.com/google/fonts/main/ofl/sora/Sora%5Bwght%5D.ttf",
    "Inter": "https://raw.githubusercontent.com/google/fonts/main/ofl/inter/Inter%5Bopsz,wght%5D.ttf",
}


def _load_tokens():
    with open(TOKENS_PATH, encoding="utf-8") as f:
        return json.load(f)


_T = _load_tokens()

# Flat, convenient colour map (mirrors brand/tokens/brand.json — tokens win).
COLOR = {
    "green_brand": _T["color"]["green"]["brand"]["value"],    # #11D38B fills
    "green_bright": _T["color"]["green"]["bright"]["value"],   # #2EE6A6 dark accent
    "green_deep": _T["color"]["green"]["deep"]["value"],       # #047857 text on light
    "ink_50": _T["color"]["ink"]["50"]["value"],
    "ink_100": _T["color"]["ink"]["100"]["value"],
    "ink_200": _T["color"]["ink"]["200"]["value"],
    "ink_300": _T["color"]["ink"]["300"]["value"],
    "ink_400": _T["color"]["ink"]["400"]["value"],
    "ink_500": _T["color"]["ink"]["500"]["value"],
    "ink_600": _T["color"]["ink"]["600"]["value"],
    "ink_700": _T["color"]["ink"]["700"]["value"],
    "ink_800": _T["color"]["ink"]["800"]["value"],
    "ink_900": _T["color"]["ink"]["900"]["value"],
    "white": "#FFFFFF",
}
FONTS = {}  # populated by ensure_fonts(): {"Sora": path, "Inter": path}
TOKENS = _T


def ensure_fonts():
    """Download Sora + Inter variable fonts to .tmp/fonts on first use; cache after."""
    os.makedirs(FONT_DIR, exist_ok=True)
    for name, url in _FONT_URLS.items():
        path = os.path.join(FONT_DIR, f"{name}.ttf")
        if not (os.path.exists(path) and os.path.getsize(path) > 50000):
            print(f"  downloading {name}.ttf …")
            urllib.request.urlretrieve(url, path)
        FONTS[name] = path
    return FONTS
