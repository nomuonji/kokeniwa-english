# Article SEO keyword tracking
Canonical assignment: each article's front matter in `content/blog/*.md`.
Use one single-line JSON object in `seo_tracking:` (the existing front matter parser does not support nested YAML).
Required keys: group (keyword stock group ID), market (ISO country), language, research_date (ISO date), volume_period, source, primary (exact query), keywords (array of objects with query, monthly_searches, ads_competition).
Keep primary distinct across tracked articles in the same market/language. Related keywords may overlap; check search intent before adding another URL. Do not sum search volumes across close variants.
Research values are snapshots from Google Ads, not organic difficulty or live GSC results. Do not replace historical estimates with GSC impressions. Preserve original research date and period; update only after an actual new research observation. Do not guess legacy targets. All new non-draft blog articles must carry this metadata. Only exact slugs in legacy-untracked.json (published before this gate) may omit it. Never add new articles to that list. Invalid metadata fails even for legacy slugs. The build and CI share the same validator; drafts are exempt until publication. The validator also checks stock group and exact query existence; the stored historical search-volume snapshot is intentionally not forced to equal subsequently updated stock values.
Export for reporting:
```sh
python scripts/export_seo_targets.py --format csv
python scripts/export_seo_targets.py --format json
python scripts/export_seo_targets.py --check
```
Join Search Console page + query + country to the exported URL + keyword + market. Keep date ranges and actual clicks/impressions/CTR/position in separate observations. Missing query rows are unknown (privacy thresholds and incomplete data), not guaranteed zero. Do not confuse planned targets with queries that actually appeared.
This metadata and export are internal editorial records, not public meta keywords, and are not copied into dist.
