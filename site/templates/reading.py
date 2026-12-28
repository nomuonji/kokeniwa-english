"""英文解釈問題のページ群（個別・一覧・カテゴリ別）。

■ 難易度（B2/C1/C2）を表示しない理由（重要・戻さないこと）
データ上の difficulty と体感の難しさが合っていないという指摘を受けたため、
サイト上の難易度表示（バッジ・レベル別ページ・レベル絞り込み）を廃止した。
データ側の difficulty フィールドは編集用に残してある。
"""
from lib import config, reading_public_cues, targeted_reading_practice
from lib.render import esc
from templates import layout

QUIZ_SCRIPT = f'<script src="{layout.asset("/static/quiz.js")}" defer></script>'


def category_url(category):
    return f"/reading/category/{config.CATEGORY_SLUGS[category]}/"


def problem_url(problem):
    return f"/reading/{problem['id']}/"


def _badges(p, link_category=True):
    cat = (f'<a class="badge badge-cat" href="{category_url(p["category"])}">{esc(p["category"])}</a>'
           if link_category else f'<span class="badge badge-cat">{esc(p["category"])}</span>')
    fmt = "選択式" if p["format"] == "quiz" else "和訳"
    return f'{cat}<span class="badge">{fmt}</span>'


def _clip(text, limit=90):
    """英文を語の切れ目で詰める（meta descriptionが単語の途中で切れないように）。"""
    if len(text) <= limit:
        return text
    head = text[:limit].rsplit(" ", 1)[0].rstrip(",.;:")
    return head + "…"


def _list_items(problems):
    items = []
    for p in problems:
        items.append(
            f'<a class="list-item" href="{problem_url(p)}">'
            f'<div class="meta"><span class="num">No.{p["id"]}</span>{_badges(p, link_category=False)}'
            f'<span class="num">{esc(p["point"])}</span></div>'
            f'<div class="en">{esc(p["sentence_en"])}</div>'
            f'</a>')
    return "\n".join(items)


def _category_chips(problems, active=None):
    counts = {}
    for p in problems:
        counts[p["category"]] = counts.get(p["category"], 0) + 1
    chips = ['<a class="chip" href="/reading/">すべての問題</a>']
    for cat, slug in config.CATEGORY_SLUGS.items():
        if cat not in counts:
            continue
        cls = ' active' if cat == active else ''
        chips.append(f'<a class="chip{cls}" href="/reading/category/{slug}/">'
                     f'{esc(cat)}<span class="count">{counts[cat]}</span></a>')
    return f'<div class="chip-row">{"".join(chips)}</div>'


def render_index(cfg, problems):
    content = f"""
<h1>英文解釈トレーニング</h1>
<p class="lead">一文をどこまで正確に読めるか。構文・語法・論理の急所を突く全{len(problems)}問。
1問1ページ、その場で答え合わせと全文訳が読めます。</p>
<p class="scope-note">この問題集は答えと全文訳まで無料です。構文や語彙の解説も読みたいときは、<a href="/reading/articles/">解説つきの長文精読</a>へ。</p>
<p><a class="follow-btn" href="{problem_url(problems[0])}">最初の問題を解く →</a></p>
<h2>カテゴリで選ぶ</h2>
{_category_chips(problems)}
<h2>全問題</h2>
{_list_items(problems)}
"""
    return layout.page(
        cfg, title="英文解釈トレーニング",
        description=f"英文解釈の練習問題{len(problems)}問。構文把握・倒置・省略など21カテゴリ。1問ごとに全文訳つき。",
        path="/reading/", content=content, og_image="reading",
        breadcrumbs=[("/reading/", "英文解釈")], active_nav="/reading/")


# Independent examples for the categories with observed search interest.
CATEGORY_PRACTICE = {
    "関係詞・挿入": """
<section class="scope-note"><h2>関係詞が文のどこを説明するか確かめる</h2>
<p>関係詞の前の名詞と節の中の動詞をつなぎ、主節の動詞も探しましょう。</p>
<details><summary lang="en">The editor who checked the figures asked for a correction.</summary><p>who checked the figures は editor を限定します。主節の動詞は asked です。数字を確認した編集者が訂正を求めました。</p></details>
<details><summary lang="en">The report, which arrived on Friday, is already online.</summary><p>カンマで囲まれた which 節は report への補足です。主節の The report is already online だけでも文が成立します。</p></details>
<p><a href="/reading/category/structure/">主節の骨格を読む練習へ →</a></p></section>
""",
    "分詞構文": """
<section class="scope-note"><h2>分詞の動作と主節の主語を結びつける</h2>
<p>分詞句の動作を誰が行うか確認し、主節との時間関係を考えます。</p>
<details><summary lang="en">Having checked the address, Maya sent the parcel.</summary><p>Having checked は主節より前に確認を終えたことを示します。確認したのも発送したのも Maya です。</p></details>
<details><summary lang="en">Walking past the station, he noticed a closed shop.</summary><p>Walking の動作主は he です。駅のそばを歩いている間に、閉まった店に気づきました。</p></details>
<p><a href="/reading/category/structure/">主節の骨格を読む練習へ →</a></p></section>
""",
    "仮定法・助動詞": """
<section class="scope-note"><h2>仮定の時点と結果を分けて読む</h2>
<p>if 節の形と助動詞を比べ、現在の想定か過去の反実仮想かを確認します。</p>
<details><summary lang="en">If the room were larger, we could hold the meeting here.</summary><p>were larger は現在の部屋をより広いと仮定しています。could hold はその場合に会議ができることを示します。</p></details>
<details><summary lang="en">If she had saved the file, we would have had a copy.</summary><p>had saved は過去に保存していた場合を想定します。would have had はその場合にコピーがあったはずだという過去の結果です。</p></details>
<p><a href="/reading/category/structure/">主節の骨格を読む練習へ →</a></p></section>
""",
    "否定": """
<section class="scope-note"><h2>否定がどこまで掛かるかを確認する</h2>
<p>not と数量を表す語の位置を見て、全体を否定しているのか一部を否定しているのか考えます。</p>
<details><summary lang="en">Not all the seats were occupied.</summary><p>not all は「全席が埋まっていたわけではない」。空席があったことは分かりますが、全席が空いていたとは言えません。</p></details>
<details><summary lang="en">None of the seats were occupied.</summary><p>none of the seats は一席も埋まっていなかったことを示します。not all より強い否定です。</p></details>
<p><a href="/reading/category/structure/">主節の骨格を読む練習へ →</a></p></section>
""",
    "省略・共通関係": """
<section class="scope-note" aria-labelledby="ellipsis-mini-practice">
<h2 id="ellipsis-mini-practice">省略された語を補って読む</h2>
<p>接続詞やセミコロンの前後を比べ、後半にない動詞を前半から補ってみましょう。</p>
<details>
<summary>The editor can review the draft today, and the designer can tomorrow.</summary>
<p>後半は <em>the designer can [review the draft] tomorrow</em>。今日確認できるのは編集者、明日確認できるのはデザイナーです。<em>can</em> の後ろに共通の動詞句を補います。</p>
</details>
<details>
<summary>Some readers prefer the audio; others, the transcript.</summary>
<p>セミコロンの後は <em>others [prefer] the transcript</em>。前半の <em>prefer</em> を補うと、音声を好む人と文字起こしを好む人の対比になります。</p>
</details>
<p><a href="/reading/category/structure/">主節の骨格を読む練習へ →</a></p>
</section>
""",
    "名詞構文・無生物主語": """
<section class="scope-note" aria-labelledby="nominal-mini-practice">
<h2 id="nominal-mini-practice">名詞を動詞に戻して読む</h2>
<p>英語の主語をそのまま人の動作として訳せないときは、名詞が表す出来事と、その結果を分けてみましょう。</p>
<details>
<summary>The delay in approval pushed the launch into June.</summary>
<p><em>delay in approval</em> は「承認が遅れたこと」。その結果、開始時期が6月にずれ込みました。<em>pushed</em> の主語は人ではなく、承認の遅れです。</p>
</details>
<details>
<summary>A change in the exchange rate reduced the value of the payment.</summary>
<p><em>change in the exchange rate</em> を「為替レートが変わったこと」と言い換えます。何が減ったのかは <em>the value of the payment</em>。支払額そのものが減ったとは限りません。</p>
</details>
<p><a href="/reading/category/structure/">主語と述語を見分ける練習へ →</a></p>
</section>
""",
}


def _category_practice(category):
    """Independent public examples for the structure hub."""
    if category in CATEGORY_PRACTICE:
        return CATEGORY_PRACTICE[category]
    if category != "構文把握":
        return ""
    return """
<section class="scope-note" aria-labelledby="structure-mini-practice">
<h2 id="structure-mini-practice">構文把握のミニ練習</h2>
<p>次の文で、主節の主語と動詞を探してください。答えを開くと確認できます。</p>
<details>
<summary>That the library closed early surprised the evening class.</summary>
<p>主語は <em>That the library closed early</em> 全体、主節の動詞は <em>surprised</em> です。<em>closed</em> は that 節の中の動詞です。図書館が早く閉まったことが、夜間クラスの人たちを驚かせました。</p>
</details>
<details>
<summary>The seats reserved for visitors were still empty.</summary>
<p>主語は <em>The seats</em>、主節の動詞は <em>were</em> です。<em>reserved for visitors</em> は seats を後ろから説明します。来客用に確保された席は、まだ空いていました。</p>
</details>
</section>
"""


def render_category(cfg, problems, category):
    slug = config.CATEGORY_SLUGS[category]
    subset = [p for p in problems if p["category"] == category]
    path = f"/reading/category/{slug}/"
    content = f"""
<h1>英文解釈「{esc(category)}」</h1>
<p class="lead">「{esc(category)}」を扱う問題 全{len(subset)}問。</p>
{_category_chips(problems, active=category)}
{_category_practice(category)}
{_list_items(subset)}
"""
    return layout.page(
        cfg, title=f"英文解釈「{category}」の問題一覧",
        description=f"「{category}」がテーマの英文解釈問題{len(subset)}問。1問ごとに全文訳つき。",
        path=path, content=content, og_image="reading",
        breadcrumbs=[("/reading/", "英文解釈"), (path, category)],
        active_nav="/reading/")


def _answer_panel_body(p):
    """解答パネルの中身。

    ■ 解説をサイトに出さない理由（重要・戻さないこと）
    Kindle版『英文解釈トレーニング200問』を KDP セレクトに登録しているため、
    本の内容を Amazon 以外で公開すると独占条件と衝突する。
    サイトでは英文と全文訳までにとどめ、詳しい解説は書籍にのみ残す。
    （語彙の例文を配布CSVから除いているのと同じ方針。[[kdp-select-exclusivity]]）
    """
    return f"""
<h2>全文訳</h2>
<p>{esc(p["translation_ja"])}</p>
<div class="note-box">
<p>📘 この英文の<strong>詳しい解説</strong>は、Kindle版
<a href="/books/#book-reading">『英文解釈トレーニング200問』</a>に収録しています。</p>
</div>
"""


def _category_continuation(problems, index):
    """Offer the next exercise in the same category, with the category index."""
    current = problems[index]
    subset = [p for p in problems if p["category"] == current["category"]]
    position = next(i for i, p in enumerate(subset) if p["id"] == current["id"])
    category = category_url(current["category"])
    if position + 1 < len(subset):
        following = subset[position + 1]
        next_link = (f'<p><a class="follow-btn" data-category-next href="{problem_url(following)}">'
                     f'同じカテゴリの次の問題へ → No.{following["id"]} {esc(following["point"])}</a></p>')
    else:
        next_link = "<p>このカテゴリの最後の問題です。</p>"
    return (f'<section class="note-box" aria-label="同じカテゴリの練習">'
            f'<h2>{esc(current["category"])}を続けて練習</h2>'
            f'<p>カテゴリ内 {position + 1} / {len(subset)} 問</p>{next_link}'
            f'<p><a href="{category}">このカテゴリの問題一覧</a></p></section>')


def render_problem(cfg, problems, index):
    p = problems[index]
    path = problem_url(p)
    panel_id = f"answer-{p['id']}"
    cue = reading_public_cues.get_cue(p)
    search_prompt = cue[1] if cue else p["question_ja"]

    if p["format"] == "quiz":
        choices = "".join(
            f'<li><button type="button" class="choice" data-index="{i}">'
            f'<span class="marker">{chr(65 + i)}</span><span class="label">{esc(c)}</span>'
            f'</button></li>'
            for i, c in enumerate(p["choices"]))
        interaction = f"""
<p class="question-ja">Q. {esc(p["question_ja"])}</p>
<ul class="choices">{choices}</ul>
<p class="verdict" role="status"></p>
<div class="answer-panel" id="{panel_id}">{_answer_panel_body(p)}</div>
"""
        quiz_attrs = f' data-quiz data-answer="{p["answer_index"]}"'
    else:
        interaction = f"""
<p class="question-ja">Q. {esc(p["question_ja"])}</p>
<p><button type="button" class="reveal-btn" data-reveal="{panel_id}">全文訳を表示</button></p>
<div class="answer-panel" id="{panel_id}">{_answer_panel_body(p)}</div>
"""
        quiz_attrs = ""

    prev_link = next_link = ""
    if index > 0:
        q = problems[index - 1]
        prev_link = (f'<a class="prev" href="{problem_url(q)}">'
                     f'<span class="dir">← 前の問題</span>No.{q["id"]} {esc(q["point"])}</a>')
    if index < len(problems) - 1:
        q = problems[index + 1]
        next_link = (f'<a class="next" href="{problem_url(q)}">'
                     f'<span class="dir">次の問題 →</span>No.{q["id"]} {esc(q["point"])}</a>')

    content = f"""
<h1>英文解釈「{esc(p["point"])}」 No.{p["id"]}</h1>
<article class="quiz"{quiz_attrs}>
  <div class="quiz-meta">{_badges(p)}</div>
  <p class="sentence-en" lang="en">{esc(p["sentence_en"])}</p>
  {reading_public_cues.render(p)}
  {interaction}
</article>
{targeted_reading_practice.render(p)}
{_category_continuation(problems, index)}
<nav class="pager">{prev_link}{next_link}</nav><p><a href="/reading/">問題一覧へ戻る →</a></p>
"""
    jsonld = {
        "@context": "https://schema.org",
        "@type": "Quiz",
        "name": f"英文解釈 No.{p['id']}: {p['point']}",
        "about": p["category"],
        "inLanguage": "ja",
    }
    return layout.page(
        cfg, title=f"英文解釈「{p['point']}」の練習問題 No.{p['id']}",
        description=f"{p['category']}「{p['point']}」の英文解釈を練習。"
                    f"{_clip(p['sentence_en'], 70)}　{search_prompt} 全文訳つき・無料。",
        path=path, content=content, jsonld=jsonld, og_image="reading",
        breadcrumbs=[("/reading/", "英文解釈"),
                     (category_url(p["category"]), p["category"]),
                     (path, f"No.{p['id']}")],
        active_nav="/reading/", extra_scripts=QUIZ_SCRIPT)
