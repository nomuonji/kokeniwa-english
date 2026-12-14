"""Build-time article navigation. Preserve existing anchors and the original body."""
import hashlib
import re
from html.parser import HTMLParser
from lib.render import esc

class Scan(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.text = []
    def handle_starttag(self, tag, attrs):
        for k, v in attrs:
            if k == "id" and v:
                self.ids.add(v)
    def handle_data(self, data):
        self.text.append(data)

HEADING = re.compile(r"<h([23])\b([^>]*)>(.*?)</h\1\s*>", re.I | re.S)

def article_navigation(body, ja):
    all_nodes = Scan()
    all_nodes.feed(body)
    ids = set(all_nodes.ids)
    items = []
    def replace(m):
        level, attrs, inner = m.groups()
        scan = Scan()
        scan.feed(inner)
        title = " ".join("".join(scan.text).split())
        if not title:
            return m.group(0)
        start = Scan()
        start.feed("<h" + level + attrs + ">")
        target = next(iter(start.ids), None)
        if target is None:
            base = "section-" + hashlib.sha256(title.encode("utf-8")).hexdigest()[:12]
            target = base
            n = 2
            while target in ids:
                target = f"{base}-{n}"
                n += 1
            ids.add(target)
            attrs += f' id="{target}"'
        items.append((level, target, title))
        return f"<h{level}{attrs}>{inner}</h{level}>"
    rendered = HEADING.sub(replace, body)
    if len(items) < 3:
        return rendered, ""
    label = "この記事の目次" if ja else "On this page"
    links = "".join(f'<li class="ke-toc-level-{level}"><a href="#{esc(target)}">{esc(title)}</a></li>'
                    for level, target, title in items)
    toc = f'<nav class="ke-toc" aria-label="{label}"><details><summary>{label}</summary><ol>{links}</ol></details></nav>'
    return rendered, toc
