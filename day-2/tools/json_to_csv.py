"""
json_to_csv.py — turn Firecrawl's extracted JSON into a clean, spreadsheet-ready CSV.

Firecrawl's `firecrawl_extract` returns structured records as JSON. This is the
deterministic step that flattens those records into a CSV (and a pretty-printed
JSON copy) — so the listings→CSV conversion is repeatable, not hand-built.

Accepts any of these input shapes:
  - a top-level array:            [ {..}, {..} ]
  - a wrapped array:              { "data": [ {..} ] }  |  { "records": [...] }
                                  | { "items": [...] }  |  { "results": [...] }
  - a single object:              { .. }  (treated as one row)

Behaviour:
  - Header = the UNION of keys across all records (so a field missing on one row
    just leaves an empty cell — we never fabricate values).
  - Nested dict/list values are flattened one level: {"a": {"b": 1}} -> column "a.b";
    lists of scalars are joined with " | "; lists of dicts are JSON-stringified.
  - Column order follows first appearance across the records.

CLI:
    python tools/json_to_csv.py examples/site-extract.json --out examples/site.csv
    # writes examples/site.csv  AND  examples/site.json (pretty-printed)
"""
import argparse
import csv
import json
import sys
from pathlib import Path

# keys we'll unwrap if the top-level JSON is an object wrapping the real list
LIST_KEYS = ("data", "records", "items", "results", "rows", "listings", "jobs")


def find_records(payload):
    """Return a list[dict] from whatever shape Firecrawl handed us."""
    if isinstance(payload, list):
        return payload
    if isinstance(payload, dict):
        for key in LIST_KEYS:
            val = payload.get(key)
            if isinstance(val, list):
                return val
        # a dict with exactly one list value -> use that list
        lists = [v for v in payload.values() if isinstance(v, list)]
        if len(lists) == 1:
            return lists[0]
        # otherwise treat the object itself as a single row
        return [payload]
    raise ValueError("Input JSON is not an object or array of records.")


def flatten(record, prefix=""):
    """Flatten one record one level deep into {column: scalar-string}."""
    flat = {}
    for key, val in record.items():
        col = f"{prefix}{key}"
        if isinstance(val, dict):
            flat.update(flatten(val, prefix=f"{col}."))
        elif isinstance(val, list):
            if all(not isinstance(x, (dict, list)) for x in val):
                flat[col] = " | ".join("" if x is None else str(x) for x in val)
            else:
                flat[col] = json.dumps(val, ensure_ascii=False)
        elif val is None:
            flat[col] = ""
        else:
            flat[col] = val
    return flat


def main():
    ap = argparse.ArgumentParser(description="Flatten Firecrawl extract JSON to CSV + clean JSON.")
    ap.add_argument("input", help="path to the raw extracted JSON")
    ap.add_argument("--out", required=True, help="output CSV path (a sibling .json is also written)")
    args = ap.parse_args()

    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    records = find_records(payload)
    if not records:
        sys.exit("No records found in input JSON.")

    rows = [flatten(r if isinstance(r, dict) else {"value": r}) for r in records]

    # header = union of keys, in first-seen order
    header = []
    for row in rows:
        for col in row:
            if col not in header:
                header.append(col)

    out_csv = Path(args.out)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    with out_csv.open("w", newline="", encoding="utf-8-sig") as f:
        writer = csv.DictWriter(f, fieldnames=header, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)

    out_json = out_csv.with_suffix(".json")
    out_json.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"Wrote {len(rows)} rows x {len(header)} cols -> {out_csv}")
    print(f"Clean JSON -> {out_json}")


if __name__ == "__main__":
    main()
