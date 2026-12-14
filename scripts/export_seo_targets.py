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

from lib.seo_tracking import collect as collect_required

def collect(root=ROOT):
    return collect_required(root)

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
