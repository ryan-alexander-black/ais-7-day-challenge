"""
preview_email.py — render an HTML email to a PNG using headless Edge/Chrome.

Powers the "verify before send" gate: see the assembled newsletter as an image
before anything goes out. Local image paths in the HTML must already be file://
URIs or absolute (build_email_html.py handles this for previews).

CLI:
    python tools/preview_email.py .tmp/issue.html --out .tmp/email_preview.png
"""
import argparse
import os
import shutil
import subprocess
import sys
import tempfile
import uuid
from pathlib import Path

_CANDIDATES = [
    os.path.expandvars(r"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"),
    os.path.expandvars(r"%ProgramFiles%\Microsoft\Edge\Application\msedge.exe"),
    os.path.expandvars(r"%ProgramFiles%\Google\Chrome\Application\chrome.exe"),
    os.path.expandvars(r"%ProgramFiles(x86)%\Google\Chrome\Application\chrome.exe"),
]


def _find_browser():
    for c in _CANDIDATES:
        if c and os.path.exists(c):
            return c
    for name in ("msedge", "chrome", "chromium", "google-chrome"):
        p = shutil.which(name)
        if p:
            return p
    return None


def preview(html_path, out_path, width=680, height=2700, scale=2):
    browser = _find_browser()
    if not browser:
        sys.exit("ERROR: no Edge/Chrome found for headless rendering. Open the HTML manually.")
    uri = Path(html_path).resolve().as_uri()
    profile = os.path.join(tempfile.gettempdir(), f"edge_{uuid.uuid4().hex}")
    out_path = str(Path(out_path).resolve())
    try:
        subprocess.run(
            [browser, "--headless=new", "--disable-gpu", "--no-sandbox",
             "--hide-scrollbars", f"--force-device-scale-factor={scale}",
             f"--user-data-dir={profile}", f"--screenshot={out_path}",
             f"--window-size={width},{height}", uri],
            timeout=90, check=False,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
    finally:
        shutil.rmtree(profile, ignore_errors=True)
    if not os.path.exists(out_path):
        sys.exit("ERROR: headless render produced no PNG.")
    return out_path


def main():
    ap = argparse.ArgumentParser(description="Render an HTML email to PNG (headless Edge/Chrome).")
    ap.add_argument("html")
    ap.add_argument("--out", default=None)
    ap.add_argument("--width", type=int, default=680)
    ap.add_argument("--height", type=int, default=2700)
    a = ap.parse_args()
    out = a.out or a.html.replace(".html", "_preview.png")
    preview(a.html, out, a.width, a.height)
    print(f"OK — preview -> {out}")


if __name__ == "__main__":
    main()
