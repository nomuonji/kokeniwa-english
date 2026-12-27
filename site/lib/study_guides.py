"""Curated links between practice hubs and existing editorial guides."""
import re

from lib.render import esc


GUIDES = {
    "/reading/": [
        "eibun-kaishaku-how-to",
        "english-long-reading-method"
    ],
    "/reading/category/structure/": [
        "english-sentence-structure",
        "sentence-parsing-how-to",
        "eibun-kaishaku-how-to"
    ],
    "/reading/category/nominal-constructions/": [
        "inanimate-subject"
    ],
    "/reading/category/long-sentences/": [
        "english-long-reading-method",
        "english-extensive-reading"
    ],
    "/vocab/": [
        "accounting-english-basics",
        "legal-english-first-steps"
    ],
    "/training/": [
        "how-to-memorize-english-words",
        "eiken-pre1-vocabulary-study",
        "english-phrasal-verbs-study"
    ]
}


def validate(indexable):
    """Fail the build if a curated link points to a missing or noindex page."""
    for hub, slugs in GUIDES.items():
        if hub not in indexable:
            raise ValueError(f"Study guide hub is not indexable: {hub}")
        if len(slugs) != len(set(slugs)):
            raise ValueError(f"Duplicate study guide for {hub}")
        for slug in slugs:
            target = f"/blog/{slug}/"
            if target not in indexable:
                raise ValueError(f"Study guide is not indexable: {hub} -> {target}")


def add_links(path, html, articles, lang):
    """Place relevant guides after the introduction, before the exercise lists."""
    if path not in GUIDES:
        return html
    titles = {article["slug"]: article["title"] for article in articles}
    links = []
    for slug in GUIDES[path]:
        if slug not in titles:
            raise ValueError(f"Missing published study guide: {slug}")
        links.append(f'<li><a href="/blog/{esc(slug)}/">{esc(titles[slug])}</a></li>')
    heading = "関連する学習ガイド" if lang == "ja" else "Related study guides"
    section = (f'<section class="scope-note" aria-label="{heading}"><h2>{heading}</h2>'
               f'<ul>{"".join(links)}</ul></section>')
    main = html.find("<main")
    h1 = html.find("</h1>", main)
    if main < 0 or h1 < 0:
        raise ValueError(f"Missing page heading for study guide hub: {path}")
    intro = re.match(r"\s*<p(?:\s[^>]*)?>.*?</p>", html[h1 + len("</h1>"):], re.S)
    pos = h1 + len("</h1>") + (intro.end() if intro else 0)
    return html[:pos] + section + html[pos:]
