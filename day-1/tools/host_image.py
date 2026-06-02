"""
host_image.py — upload a local image to a public URL host.

Used by the newsletter pipeline to turn locally-rendered chart PNGs into public
URLs (which can then be re-hosted onto the KIE blob, or used directly as <img>
src in email HTML). Avoids pushing base64 through the agent context.

Tries catbox.moe (permanent), falls back to 0x0.st. Prints the public URL.

CLI:
    python tools/host_image.py .tmp/charts/chart_spend_web.png
"""
import argparse
import sys

import requests


def host(path):
    ua = {"User-Agent": "Mozilla/5.0 aisa-newsletter/1.0"}

    # 1) tmpfiles.org — no auth (temporary; re-host onto a permanent CDN after).
    try:
        with open(path, "rb") as f:
            r = requests.post("https://tmpfiles.org/api/v1/upload",
                              files={"file": f}, headers=ua, timeout=60)
        if r.status_code == 200:
            url = r.json()["data"]["url"]
            # convert viewer link -> direct-download link
            return url.replace("tmpfiles.org/", "tmpfiles.org/dl/", 1)
    except Exception as e:
        print(f"  tmpfiles failed: {e}", file=sys.stderr)

    # 2) catbox.moe — permanent, no auth (fallback)
    try:
        with open(path, "rb") as f:
            r = requests.post("https://catbox.moe/user/api.php",
                              data={"reqtype": "fileupload"},
                              files={"fileToUpload": f}, headers=ua, timeout=60)
        if r.status_code == 200 and r.text.strip().startswith("http"):
            return r.text.strip()
        raise RuntimeError(f"catbox {r.status_code}: {r.text[:200]}")
    except Exception as e:
        sys.exit(f"ERROR hosting {path}: {e}")


def main():
    ap = argparse.ArgumentParser(description="Upload an image to a public URL host.")
    ap.add_argument("path")
    a = ap.parse_args()
    print(host(a.path))


if __name__ == "__main__":
    main()
