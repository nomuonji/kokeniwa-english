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
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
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

if __name__ == "__main__":
    project = Path(__file__).resolve().parents[1]
    audit(project / "dist", json.loads((project / "site_config.json").read_text(encoding="utf-8"))["base_url"].rstrip("/"))
