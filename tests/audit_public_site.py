"""Check the generated site, not only the source templates."""
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit, unquote
import xml.etree.ElementTree as ET
import json

class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.canonical = []
        self.robots = []
        self.toc = []
        self.ids = {}
        self.in_toc = False
        self.title = False
        self.title_text = []
        self.descriptions = []
        self.font_styles = []
        self.in_noscript = False
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "noscript":
            self.in_noscript = True
        if (tag == "link" and "stylesheet" in (a.get("rel") or "").split()
                and (a.get("href") or "").startswith("https://fonts.googleapis.com/")):
            self.font_styles.append((self.in_noscript, a.get("href"), a.get("media"), a.get("onload")))
        if a.get("id"):
            self.ids[a["id"]] = self.ids.get(a["id"], 0) + 1
        if tag == "title":
            self.title = True
        if tag == "link" and "canonical" in (a.get("rel") or "").split():
            self.canonical.append(a.get("href"))
        if tag == "meta":
            if (a.get("name") or "").lower() == "robots":
                self.robots.append(a.get("content") or "")
            if (a.get("name") or "").lower() == "description":
                self.descriptions.append(a.get("content") or "")
        if tag == "nav" and "ke-toc" in (a.get("class") or "").split():
            self.in_toc = True
        if self.in_toc and tag == "a" and (a.get("href") or "").startswith("#"):
            self.toc.append(unquote(a["href"][1:]))
    def handle_endtag(self, tag):
        if tag == "noscript":
            self.in_noscript = False
        if tag == "nav":
            self.in_toc = False
        if tag == "title":
            self.title = False
    def handle_data(self, data):
        if self.title:
            self.title_text.append(data)

def audit(root, base):
    errors = []
    sitemap = ET.parse(root / "sitemap.xml")
    urls = [e.text for e in sitemap.findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")]
    seen = set()
    for url in urls:
        if not url or not url.startswith(base + "/") or url in seen:
            errors.append(f"Invalid or duplicate sitemap URL: {url}")
            continue
        seen.add(url)
        path = urlsplit(url).path
        if path.startswith(("/kindle/", "/downloads/", "/my-study/")):
            errors.append(f"Excluded route in sitemap: {path}")
        file = root / path.lstrip("/")
        if path.endswith("/"):
            file /= "index.html"
        if not file.is_file():
            errors.append(f"Missing sitemap file: {path}")
            continue
        doc = Page()
        doc.feed(file.read_text(encoding="utf-8"))
        # Google Fonts must not block rendering, and must work without JavaScript.
        active = [f for f in doc.font_styles if not f[0]]
        fallback = [f for f in doc.font_styles if f[0]]
        if (len(active) != 1 or active[0][2:] != ("print", "this.media='all'")
                or len(fallback) != 1 or fallback[0][1] != active[0][1]
                or fallback[0][2] is not None):
            errors.append(f"{path}: invalid nonblocking font stylesheet or noscript fallback")
        if doc.canonical != [url]:
            errors.append(f"{path}: canonical mismatch {doc.canonical}")
        if any("noindex" in r.lower() for r in doc.robots):
            errors.append(f"{path}: indexed noindex page")
        if not "".join(doc.title_text).strip():
            errors.append(f"{path}: missing title")
        for target in doc.toc:
            if doc.ids.get(target) != 1:
                errors.append(f"{path}: invalid table of contents link #{target}")
    if base + "/library/" not in seen:
        errors.append("Library missing from sitemap")
    library = (root / "library" / "index.html").read_text(encoding="utf-8")
    if any(x in library for x in ['data-resource="/kindle/', 'data-resource="/downloads/', 'data-resource="/my-study/']):
        errors.append("Excluded route in library")
    # Public practice decks are deliberately searchable inside the site, not in sitemap.
    if 'data-resource="/vocab/adult/' in library:
        errors.append("Excluded mature vocabulary in library")
    expected = ("/vocab/uscpa/", "/vocab/legal/", "/training/eiken-pre1/", "/training/idioms/")
    for route in expected:
        if f'data-resource="{route}"' not in library:
            errors.append(f"Public practice missing from library: {route}")
    if (root / "my-study" / "index.html").exists():
        errors.append("Personal workspace must not be published")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"SEO audit: {len(seen)} sitemap URLs; canonical, noindex and article TOC targets OK")


def audit_keyword_stock(project, root, base):
    """Guard the stock's single-owner mapping and registration of new articles."""
    import re
    import unicodedata
    stock = (project / "docs/seo/keyword-stock.md").read_text(encoding="utf-8")
    errors, owners, covered, exceptions = [], {}, set(), set()
    row_count = 0
    in_exceptions = False
    sitemap = {e.text for e in ET.parse(root / "sitemap.xml").findall(
        ".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")}
    for number, line in enumerate(stock.splitlines(), 1):
        if line.startswith("## "):
            in_exceptions = line == "## Existing articles without covered stock keywords"
        if in_exceptions and line.startswith("- `content/blog/"):
            match = re.fullmatch(r"- `(content/blog/[^/]+\.md)` — (.+)", line)
            if not match or not match[2].strip() or match[1] in exceptions:
                errors.append(f"Invalid/duplicate article exception at line {number}")
            else:
                exceptions.add(match[1])
        if not re.match(r"^\|\s*[^|]+\|\s*\d+\s*\|", line):
            continue
        row_count += 1
        fields = [x.strip() for x in line.strip().strip("|").split("|")]
        if len(fields) != 5 or not fields[2].isdigit() or fields[3] not in {"covered", "review", "unassigned"}:
            errors.append(f"Malformed keyword ownership row at line {number}")
            continue
        kw, _, _, status, link = fields
        key = " ".join(unicodedata.normalize("NFKC", kw).casefold().split())
        if key in owners:
            errors.append(f"Duplicate normalized keyword: {kw}")
        owners[key] = status, link
        if status == "unassigned":
            if link != "—":
                errors.append(f"Unassigned keyword has a URL: {kw}")
            continue
        match = re.fullmatch(r"\[(/[^\s?#()]*?/?)\]\((https://[^\s?#()]+)\)", link)
        if not match:
            errors.append(f"Missing or malformed page link: {kw}")
            continue
        route, url = match.groups()
        if not route.endswith("/") or ".." in route.split("/") or url != base + route:
            errors.append(f"Noncanonical or foreign page link: {kw}: {link}")
            continue
        if not (root / route.lstrip("/") / "index.html").is_file():
            errors.append(f"Missing generated destination: {kw}: {route}")
        if status == "covered":
            if url not in sitemap:
                errors.append(f"Covered destination is not in public sitemap: {kw}: {route}")
            if re.fullmatch(r"/blog/[^/]+/", route):
                covered.add("content/blog/" + route.split("/")[2] + ".md")
    if not row_count:
        errors.append("Keyword stock has no managed rows")
    articles = {p.relative_to(project).as_posix() for p in (project / "content/blog").glob("*.md")}
    for p in sorted(articles - covered - exceptions):
        errors.append(f"Unregistered article: {p}; link a covered keyword in stock or document the non-SEO exception")
    for p in sorted(exceptions - articles):
        errors.append(f"Stale article exception: {p}")
    for p in sorted(exceptions & covered):
        errors.append(f"Remove obsolete exception for linked article: {p}")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Keyword stock audit: {row_count} keyword rows, {len(articles)} registered articles")

if __name__ == "__main__":
    project = Path(__file__).resolve().parents[1]
    audit(project / "dist", json.loads((project / "site_config.json").read_text(encoding="utf-8"))["base_url"].rstrip("/"))
    audit_keyword_stock(project, project / "dist", json.loads((project / "site_config.json").read_text(encoding="utf-8"))["base_url"].rstrip("/"))
