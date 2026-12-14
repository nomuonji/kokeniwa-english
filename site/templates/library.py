"""Searchable, server-rendered public resource library (no private deck metadata)."""
from html.parser import HTMLParser
from lib.render import esc
from templates import layout


class Metadata(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.title = []
        self.in_title = False
        self.description = ""
        self.noindex = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self.in_title = True
        if tag == "meta":
            name = (attrs.get("name") or "").lower()
            value = attrs.get("content") or ""
            if name == "description":
                self.description = value
            if name == "robots" and "noindex" in value.lower():
                self.noindex = True

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title.append(data)


def collect(cfg, pages, indexable, groups):
    result = {prefix: [] for prefix, _, _ in groups}
    for path in sorted(indexable):
        group = next((prefix for prefix, _, _ in sorted(groups, key=lambda g: -len(g[0]))
                      if path.startswith(prefix)), None)
        if group is None or path not in pages or not path.startswith("/") or path.startswith("//"):
            continue
        meta = Metadata()
        meta.feed(pages[path])
        if meta.noindex:
            raise ValueError("noindex page incorrectly marked indexable: " + path)
        title = "".join(meta.title).removesuffix("｜" + cfg["site_name"]).strip()
        if not title:
            raise ValueError("Missing library title: " + path)
        result[group].append((path, title, meta.description))
    return result


def render(cfg, pages, indexable):
    ja = cfg["lang"] == "ja"
    groups = (
        [("/reading/articles/", "長文精読", "一文ずつ対訳を確かめ、まとまった文章を読む。"),
         ("/reading/", "英文解釈", "構文・語法・論理の問題から選ぶ。"),
         ("/training/", "一般英単語", "英検・ニュース・ドラマなどの語彙を練習する。"),
         ("/vocab/", "専門英語", "USCPA・法律英語の学習入口。"),
         ("/blog/", "学習ガイド", "つまずきや勉強法から学ぶ。"),
         ("/books/", "書籍", "さらに詳しい解説や例文を読みたい方へ。")]
        if ja else
        [("/vocab/", "Vocabulary", "Find a free vocabulary set by level or interest."),
         ("/quiz/", "Grammar quizzes", "Practice grammar and check your understanding."),
         ("/reading/articles/", "Long reading", "Read Japanese in context, with translations."),
         ("/reading/", "Sentence practice", "Work through individual Japanese sentences."),
         ("/blog/", "Culture & language", "Explore language in everyday situations."),
         ("/fans/", "Fan guides", "Navigate Japanese fan culture and merchandise."),
         ("/books/", "Books", "Go deeper with companion workbooks and examples.")])
    catalog = collect(cfg, pages, indexable, groups)
    title = "学習ライブラリ" if ja else "Study library"
    description = ("英文解釈・長文精読・英単語・専門英語の教材と学習ガイドを目的別に探せるKokeniwaの学習ライブラリ。"
                   if ja else "Explore Japanese vocabulary, grammar quizzes, reading practice, culture guides and books in one searchable study library.")
    total = sum(len(items) for items in catalog.values())
    sections = []
    for prefix, name, intro in groups:
        items = catalog[prefix]
        if not items:
            continue
        cards = []
        for path, label, desc in items:
            cards.append(f'<li class="kl-item" data-resource="{esc(path)}"><a href="{esc(path)}">'
                         f'<strong>{esc(label)}</strong><span>{esc(desc)}</span></a>'
                         f'<button class="kl-save" type="button" hidden aria-pressed="false" '
                         f'aria-label="{esc(("保存: " if ja else "Save: ") + label)}">'
                         f'{"保存" if ja else "Save"}</button></li>')
        root = next((i for i in items if i[0] == prefix), None)
        link = (f'<a class="kl-hub" href="{esc(prefix)}">{"カテゴリを開く" if ja else "Explore section"} →</a>'
                if root else "")
        sections.append(f'<section class="kl-section" data-group="{esc(prefix)}">'
                        f'<header><h2>{esc(name)}</h2><p>{esc(intro)}</p>{link}</header>'
                        f'<details><summary>{len(items)} {"ページを見る" if ja else "resources"}</summary>'
                        f'<ul class="kl-items">{"".join(cards)}</ul></details></section>')
    content = f"""
<section class="kl-hero">
  <p class="kl-kicker">KOKENIWA / {"学びの入口" if ja else "YOUR STUDY COMPANION"}</p>
  <h1>{title}</h1><p>{esc(description)}</p>
  <p class="kl-count">{total} {"件の公開リソース" if ja else "public resources"}</p>
</section>
<div class="kl-controls" hidden>
  <label for="kl-search">{"教材・記事を検索" if ja else "Find a resource"}</label>
  <input id="kl-search" type="search" autocomplete="off" placeholder="{"英文解釈・法律・句動詞…" if ja else "Grammar, reading, JLPT…"}">
  <label class="kl-only"><input id="kl-saved" type="checkbox">{"保存済みだけ" if ja else "Saved only"}</label>
  <p id="kl-status" role="status" aria-live="polite"></p>
</div>
<div class="kl-catalog" data-save="{"保存" if ja else "Save"}" data-saved="{"保存済み" if ja else "Saved"}"
 data-count="{"件の教材・記事" if ja else "matching resources"}"
 data-error="{"このブラウザでは保存できません。" if ja else "Saving is unavailable in this browser."}">
  {"".join(sections)}
</div>
<p class="kl-foot">{"保存はこのブラウザ内に記録されます。書籍の読者特典はライブラリに含まれません。" if ja else "Saved resources stay in this browser. Purchaser-only bonus pages are not listed."}</p>
"""
    return layout.page(cfg, title=title, description=description, path="/library/", content=content,
                       breadcrumbs=[("/library/", title)], active_nav="/library/", wide=True,
                       extra_scripts=f'<script src="{esc(layout.asset("/static/library.js"))}" defer></script>')
