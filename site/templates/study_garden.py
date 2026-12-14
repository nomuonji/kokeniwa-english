"""Personal study workspace. No account, no private material, no search indexing."""
from templates import layout
from lib.render import esc

def render(cfg):
    ja = cfg["lang"] == "ja"
    title = "わたしの苔庭" if ja else "My study garden"
    intro = ("学んだページを記録し、もう一度確認したい教材を復習する。少しずつ、続けるための場所。"
             if ja else "Keep track of what you study and return to resources you want to review. Grow your garden one session at a time.")
    content = f"""
<section class="kg-dashboard">
  <div class="kg-dashboard-heading">
    <p class="kg-kicker">KOKENIWA · {"学習の記録" if ja else "YOUR STUDY SPACE"}</p>
    <h1>{title}</h1>
    <p>{esc(intro)}</p>
    <a class="kg-primary" href="/library/">{"教材を探す" if ja else "Find something to study"} →</a>
  </div>
  <noscript><p>{"学習記録にはJavaScriptが必要です。教材は登録なしで利用できます。" if ja else "Enable JavaScript to use your study record. All learning resources remain available without an account."}</p></noscript>
  <div id="kg-workspace" hidden>
    <p id="kg-status" role="status"></p>
    <div id="kg-week"></div>
    <section class="kg-panel"><h2>{"今日の復習" if ja else "Review today"}</h2><div id="kg-due"></div></section>
    <section class="kg-panel"><h2>{"次回の復習" if ja else "Coming up"}</h2><div id="kg-upcoming"></div></section>
    <section class="kg-panel"><h2>{"最近の学習" if ja else "Recently studied"}</h2><div id="kg-recent"></div></section>
    <section class="kg-panel"><h2>{"保存した教材" if ja else "Saved resources"}</h2><div id="kg-bookmarks"></div></section>
    <p class="kg-local-note">{"記録はこの端末・ブラウザのみに保存されます。習熟度の自動判定ではありません。" if ja else "Records stay on this device and browser. They are self-reported, not an assessment of mastery."}</p>
    <button class="kg-secondary" id="kg-reset" type="button">{"学習記録を消去" if ja else "Clear study history"}</button>
  </div>
</section>
"""
    return layout.page(cfg, title=title, description=intro, path="/my-study/", content=content,
                       breadcrumbs=[("/my-study/", title)], active_nav="/my-study/", noindex=True, wide=True)
