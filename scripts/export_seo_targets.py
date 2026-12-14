#!/usr/bin/env python3
"""Export article-level keyword assignments for joining with Search Console query/page data.
No network calls. Research snapshots are not current ranks or impressions.
"""
import argparse
import csv
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from lib.md import parse_front_matter

FIELDS = ["url", "slug", "keyword", "role", "group", "market", "language",
          "research_date", "volume_period", "monthly_searches", "ads_competition", "source"]

def read_tracking(meta, path):
    if "seo_tracking" not in meta:
        return None  # Legacy articles are not retroactively assigned guessed keywords.
    data = json.loads(meta["seo_tracking"])
    for key in ("group", "market", "language", "research_date", "volume_period", "source", "primary", "keywords"):
        if not data.get(key):
            raise ValueError(f"{path}: seo_tracking missing {key}")
    date.fromisoformat(data["research_date"])
    if not isinstance(data["keywords"], list):
        raise ValueError(f"{path}: keywords must be a list")
    seen = set()
    for kw in data["keywords"]:
        query = kw["query"]
        if not isinstance(query, str) or not query.strip() or query != query.strip():
            raise ValueError(f"{path}: invalid query")
        normalized = query.casefold()
        if normalized in seen:
            raise ValueError(f"{path}: duplicate query {query}")
        seen.add(normalized)
        if type(kw["monthly_searches"]) is not int or kw["monthly_searches"] < 0:
            raise ValueError(f"{path}: invalid monthly_searches for {query}")
        if type(kw["ads_competition"]) is not int or not 0 <= kw["ads_competition"] <= 100:
            raise ValueError(f"{path}: invalid ads_competition for {query}")
    if data["primary"] not in [kw["query"] for kw in data["keywords"]]:
        raise ValueError(f"{path}: primary must occur in keywords")
    return data

def collect(root=ROOT):
    base = json.loads((root / "site_config.json").read_text(encoding="utf-8"))["base_url"].rstrip("/")
    rows, owners, missing = [], {}, []
    for path in sorted((root / "content/blog").glob("*.md")):
        meta, _ = parse_front_matter(path.read_text(encoding="utf-8"))
        if meta.get("draft") == "true":
            continue
        data = read_tracking(meta, path.name)
        if data is None:
            missing.append(path.stem)
            continue
        owner_key = (data["market"], data["language"], data["primary"].casefold())
        if owner_key in owners:
            raise ValueError(f"Duplicate primary target: {path.name} and {owners[owner_key]}")
        owners[owner_key] = path.name
        for kw in data["keywords"]:
            rows.append({
                "url": f"{base}/blog/{path.stem}/", "slug": path.stem,
                "keyword": kw["query"], "role": "primary" if kw["query"] == data["primary"] else "secondary",
                **{key: data[key] for key in ("group", "market", "language", "research_date", "volume_period", "source")},
                "monthly_searches": kw["monthly_searches"], "ads_competition": kw["ads_competition"],
            })
    return rows, missing

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--format", choices=["json", "csv"], default="json")
    parser.add_argument("--check", action="store_true", help="Validate metadata; list legacy articles without targets")
    args = parser.parse_args()
    rows, missing = collect()
    if args.check:
        print(f"SEO targets: {len(rows)} keyword assignments; {len(missing)} legacy articles without metadata")
        return
    if args.format == "csv":
        writer = csv.DictWriter(sys.stdout, fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    else:
        print(json.dumps({"assignments": rows, "untracked_articles": missing}, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
