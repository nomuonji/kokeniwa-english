"""On-demand public word search. No private or purchaser payloads."""
import json
from lib import config
from lib.render import esc
from templates import layout

def render(cfg):
    decks = []
    for key, meta in config.VOCAB_SETS.items():
        decks.append({"src": f"/static/data/{key}.json", "path": f"/vocab/{meta['slug']}/", "label": meta["title"]})
    for key, meta in config.TRAINING_SETS.items():
        decks.append({"src": f"/static/data/training-{meta['slug']}.json", "path": f"/training/{meta['slug']}/", "label": meta["title"]})
    title = "英単語を横断検索"
    intro = "公開中の一般英語・USCPA・法律英語の単語帳を、英単語や日本語の意味から探せます。該当カードを開いて復習しましょう。"
    content = f"""<h1>{title}</h1><p class="lead">{intro}</p>
<section id="kw-app" data-decks="{esc(json.dumps(decks, ensure_ascii=False))}">
<form class="kw-form"><label for="kw-query">単語・意味</label><div><input type="search" id="kw-query" maxlength="100" required placeholder="例：subject to、資産"><button class="kg-primary" type="submit">検索</button></div></form>
<p role="status" aria-live="polite"></p><ul class="kw-results"></ul>
<noscript>横断検索にはJavaScriptが必要です。 <a href="/vocab/">単語帳一覧</a></noscript>
</section><p><a href="/library/">教材ライブラリへ戻る →</a></p>"""
    return layout.page(cfg, title=title, description=intro, path="/word-search/", content=content, noindex=True, breadcrumbs=[("/vocab/", "専門英単語"), ("/word-search/", title)], extra_scripts=f'<script src="{layout.asset("/static/word-search.js")}" defer></script>')
