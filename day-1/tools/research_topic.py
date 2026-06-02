"""
research_topic.py — research a newsletter topic with Perplexity Sonar.

One job: given a topic, return a cited, business-owner-focused synthesis with
concrete stats (numbers, suitable for charts) and real examples → JSON file.

Reads PERPLEXITY_API_KEY from .env. ~1¢/call (paid — confirm before re-running on failure).

CLI:
    python tools/research_topic.py --topic "Where to start with AI in your business" \
        --out .tmp/research.json [--model sonar-pro]
"""
import argparse
import datetime
import json
import os
import sys

import requests
from dotenv import load_dotenv

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
load_dotenv(os.path.join(ROOT, ".env"))

API_URL = "https://api.perplexity.ai/chat/completions"

SYSTEM_PROMPT = (
    "You are a research analyst preparing source material for a newsletter aimed at "
    "non-technical business owners. Be concrete and current. Prioritise: (1) hard "
    "statistics with the actual numbers (adoption %, ROI, time saved, $ figures) — these "
    "will become charts, so state the number, the metric, and the year plainly; "
    "(2) real, named examples of businesses using the technology; (3) practical, "
    "jargon-free takeaways. Avoid hype and vendor marketing language. Every statistic must "
    "be attributable to a source. Prefer data from the last 12-18 months."
)


def research(topic, model="sonar-pro"):
    api_key = os.getenv("PERPLEXITY_API_KEY", "").strip()
    if not api_key:
        sys.exit(
            "ERROR: PERPLEXITY_API_KEY is not set in .env.\n"
            "Get a key at https://www.perplexity.ai/settings/api, paste it into .env, and retry."
        )

    user_prompt = (
        f"Research this topic for a business-owner audience: \"{topic}\".\n\n"
        "Return a well-structured brief covering: the current state and why it matters now; "
        "5-8 specific statistics WITH their numbers and source/year; 3-5 concrete real-world "
        "examples; and the practical 'so what' for a business owner. Plain language throughout."
    )

    resp = requests.post(
        API_URL,
        headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        json={
            "model": model,
            "messages": [
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": user_prompt},
            ],
        },
        timeout=120,
    )
    if resp.status_code != 200:
        sys.exit(f"ERROR: Perplexity API {resp.status_code}: {resp.text[:1000]}")

    data = resp.json()
    choice = data["choices"][0]["message"]["content"]
    return {
        "topic": topic,
        "model": model,
        "generated_at": datetime.datetime.now().isoformat(timespec="seconds"),
        "content": choice,
        "citations": data.get("citations", []),
        "search_results": data.get("search_results", []),
        "usage": data.get("usage", {}),
    }


def main():
    ap = argparse.ArgumentParser(description="Research a topic with Perplexity Sonar.")
    ap.add_argument("--topic", required=True)
    ap.add_argument("--out", default=os.path.join(ROOT, ".tmp", "research.json"))
    ap.add_argument("--model", default="sonar-pro", help="sonar | sonar-pro")
    a = ap.parse_args()

    result = research(a.topic, a.model)
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    n_src = len(result["citations"]) or len(result["search_results"])
    print(f"OK — researched '{a.topic}'")
    print(f"  {len(result['content'])} chars, {n_src} sources, model={a.model}")
    print(f"  -> {a.out}")


if __name__ == "__main__":
    main()
