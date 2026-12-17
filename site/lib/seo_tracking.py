"""Mandatory article keyword contract; shared by build and export."""
import json
import re
import unicodedata
from datetime import date
from pathlib import Path
from lib.md import parse_front_matter

MARKET = "JP"
LANGUAGE = "ja"
GROUP_PREFIX = "E"

def normalize(value):
    return " ".join(unicodedata.normalize("NFKC", value).casefold().split())

def read_tracking(meta, path):
    try:
        data = json.loads(meta["seo_tracking"])
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
        for key in ("group", "market", "language", "research_date", "volume_period", "source", "primary"):
            if not isinstance(data.get(key), str) or not data[key].strip():
                raise ValueError(f"missing or invalid {key}")
        if not re.fullmatch(GROUP_PREFIX + r"-\d{2}", data["group"]):
            raise ValueError("invalid stock group ID")
        if (data["market"], data["language"]) != (MARKET, LANGUAGE):
            raise ValueError("market/language do not match site")
        observed = date.fromisoformat(data["research_date"])
        period = data["volume_period"]
        if not re.fullmatch(r"\d{4}-\d{2}/\d{4}-\d{2}", period):
            raise ValueError("volume_period must be YYYY-MM/YYYY-MM")
        start, end = [date.fromisoformat(v + "-01") for v in period.split("/")]
        if start > end or end > observed:
            raise ValueError("invalid volume period")
        if not data["source"].startswith("docs/seo/keyword-stock.md"):
            raise ValueError("source must identify the repository keyword stock")
        if not isinstance(data.get("keywords"), list) or not data["keywords"]:
            raise ValueError("keywords must be a nonempty list")
        seen = set()
        for kw in data["keywords"]:
            query = kw["query"]
            if not isinstance(query, str) or not query.strip() or query != query.strip():
                raise ValueError("invalid query")
            key = normalize(query)
            if key in seen:
                raise ValueError(f"duplicate query {query}")
            seen.add(key)
            if type(kw["monthly_searches"]) is not int or kw["monthly_searches"] <= 0:
                raise ValueError(f"invalid monthly_searches for {query}")
            if type(kw["ads_competition"]) is not int or not 0 <= kw["ads_competition"] <= 100:
                raise ValueError(f"invalid ads_competition for {query}")
        if data["primary"] not in [kw["query"] for kw in data["keywords"]]:
            raise ValueError("primary must occur exactly in keywords")
        return data
    except (KeyError, TypeError, ValueError, AttributeError) as exc:
        raise ValueError(f"{path}: invalid required seo_tracking: {exc}") from exc

def collect(root):
    root = Path(root)
    base = json.loads((root / "site_config.json").read_text(encoding="utf-8"))["base_url"].rstrip("/")
    legacy = set(json.loads((root / "docs/seo/legacy-untracked.json").read_text(encoding="utf-8")))
    stock = (root / "docs/seo/keyword-stock.md").read_text(encoding="utf-8")
    groups = set(re.findall(r"^### ([EJ]-\d{2})\s*\|", stock, re.M))
    stock_queries = {}
    for query, volume, competition in re.findall(r"^\|\s*([^|]+?)\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", stock, re.M):
        stock_queries.setdefault(query.strip(), set()).add((int(volume), int(competition)))
    rows, owners, missing = [], {}, []
    for path in sorted((root / "content/blog").glob("*.md")):
        meta, _ = parse_front_matter(path.read_text(encoding="utf-8"))
        if meta.get("draft") == "true":
            continue
        if "seo_tracking" not in meta and path.stem in legacy:
            missing.append(path.stem)
            continue
        data = read_tracking(meta, path.name)
        if data["group"] not in groups:
            raise ValueError(f"{path.name}: unknown keyword stock group {data['group']}")
        for kw in data["keywords"]:
            if kw["query"] not in stock_queries:
                raise ValueError(f"{path.name}: keyword not found in stock: {kw['query']}")
        owner_key = normalize(data["primary"])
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
