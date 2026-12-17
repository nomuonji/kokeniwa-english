"""Browser acceptance checks for the static public site; no production calls."""
from functools import partial
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
from threading import Thread
from urllib.parse import urlsplit
import xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "browser-review"
OUT.mkdir(exist_ok=True)
class QuietHandler(SimpleHTTPRequestHandler):
    def log_message(self, *args):
        pass

def inspect(page, path, label):
    response = page.goto(path, wait_until="domcontentloaded")
    assert response and response.ok, (path, response.status if response else None)
    page.locator("main").wait_for()
    page.evaluate("document.fonts.ready")
    page.screenshot(path=str(OUT / (label + ".png")), full_page=False)
    width = page.evaluate("({scroll:document.documentElement.scrollWidth, viewport:document.documentElement.clientWidth})")
    assert width["scroll"] <= width["viewport"] + 2, (label, width)

def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT / "dist")))
    Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    urls = ET.parse(ROOT / "dist" / "sitemap.xml").findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
    articles = [urlsplit(x.text).path for x in urls if x.text and urlsplit(x.text).path.startswith("/blog/") and urlsplit(x.text).path.count("/") == 3]
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            for width, height, theme in [(390,844,"light"),(1440,1000,"light"),(390,844,"dark")]:
                name=f"{width}-{theme}"
                context=browser.new_context(viewport={"width":width,"height":height}, color_scheme=theme, reduced_motion="reduce")
                # The local acceptance test never needs remote fonts, analytics or external destinations.
                context.route("**/*", lambda route: route.continue_() if route.request.url.startswith(base+"/") else route.abort())
                page=context.new_page()
                inspect(page,base+"/","home-"+name)
                lesson=page.locator(".kg-lesson details")
                assert lesson.count() == 1
                lesson.locator("summary").click()
                assert lesson.get_attribute("open") is not None
                assert lesson.locator("p").is_visible()
                assert page.locator(".kg-facts a").count() == 3
                lesson.locator("summary").click()
                question=page.locator(".kg-lesson>a").get_attribute("href")
                if width==390:
                    toggle=page.locator(".menu-toggle")
                    toggle.click()
                    assert page.locator("#main-nav").is_visible()
                    toggle.click()
                    assert not page.locator("#main-nav").is_visible()
                inspect(page,base+"/library/","library-"+name)
                search=page.locator("#kl-search")
                search.wait_for(state="visible")
                first=page.locator(".kl-item a strong").first.text_content().strip()
                search.fill(first)
                assert page.locator(".kl-item:not([hidden])").count()>0
                search.fill("zzzz_no_match_0837")
                assert page.locator(".kl-item:not([hidden])").count()==0
                page.locator("#kl-clear").click()
                assert page.locator(".kl-item:not([hidden])").count()>0
                inspect(page,base+"/training/","practice-"+name)
                word=page.locator(".ks-word").first
                word.locator("summary").click()
                assert word.get_attribute("open") is not None
                assert word.locator("p").is_visible()
                word.locator("summary").click()
                assert word.get_attribute("open") is None
                inspect(page,base+question,"question-"+name)
                quiz=page.locator(".quiz")
                answer=quiz.locator(".answer-panel")
                assert not answer.is_visible()
                if quiz.get_attribute("data-quiz") is not None:
                    choices=quiz.locator(".choice")
                    correct=int(quiz.get_attribute("data-answer"))
                    choices.nth(correct).click()
                    assert "correct" in choices.nth(correct).get_attribute("class")
                    assert answer.is_visible()
                    quiz.locator(".quiz-retry").click()
                    assert not answer.is_visible()
                    assert choices.nth(correct).is_enabled()
                else:
                    reveal=quiz.locator("[data-reveal]")
                    reveal.click()
                    assert answer.is_visible()
                    reveal.click()
                    assert not answer.is_visible()
                inspect(page,base+"/vocab/uscpa/","deck-"+name)
                cell=page.locator(".fc-cell").first
                cell.wait_for(state="visible")
                cell.click()
                assert "flipped" in cell.get_attribute("class")
                cell.click()
                assert "flipped" not in cell.get_attribute("class")
                page.screenshot(path=str(OUT / ("deck-loaded-"+name+".png")))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                inspect(page,base+"/word-search/","word-search-"+name)
                assert page.locator('meta[name="robots"]').get_attribute("content").startswith("noindex")
                assert "adult" not in page.locator("#kw-app").get_attribute("data-decks")
                page.locator("#kw-query").fill("accounts receivable")
                page.locator("#kw-app button").click()
                hit=page.locator(".kw-results a").first
                hit.wait_for(state="visible")
                assert "#w" in hit.get_attribute("href")
                hit.click()
                page.locator(".fc-cell.target").wait_for(state="visible")
                inspect(page,base+"/books/","books-"+name)
                assert page.locator(".kg-choose-grid a").count() >= 3
                covers=page.locator(".kg-shelf img")
                assert covers.count() == page.locator(".kg-shelf .kg-choose-grid a").count()
                for cover in covers.all():
                    cover.scroll_into_view_if_needed()
                    cover.evaluate("(img)=>img.decode()")
                    assert cover.evaluate("(img)=>img.naturalWidth > 0")
                if articles:
                    inspect(page,base+articles[0],"article-"+name)
                    toc=page.locator(".ke-toc details")
                    if toc.count():
                        assert (toc.get_attribute("open") is not None) == (width >= 940)
                        if width < 940:
                            toc.locator("summary").click()
                            assert toc.get_attribute("open") is not None
                    for link in page.locator(".ke-toc a").all():
                        href=link.get_attribute("href")
                        assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",href),href
                inspect(page,base+"/blog/subject-to-meaning/","seo-guide-"+name)
                assert "/blog/subject-to-meaning/" in articles
                diagram=page.locator(".kw-concept")
                assert diagram.count()==1
                assert diagram.locator(".kw-diagram-row").count()==3
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                page.screenshot(path=str(OUT / ("seo-guide-diagram-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                assert page.locator(".article-body table").count()>=3
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is not None
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                for link in page.locator(".ke-toc a").all():
                    href=link.get_attribute("href")
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",href),href
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-guide-exercise-"+name+".png")))
                inspect(page,base+"/blog/eibun-kaishaku-necessary/","seo-next-"+name)
                assert "/blog/eibun-kaishaku-necessary/" in articles
                diagram=page.locator(".kw-concept")
                assert diagram.count()==1 and diagram.locator(".kw-diagram-row").count()==3
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/eibun-kaishaku-necessary.png" in og
                assert page.request.get(base+"/static/og/blog/eibun-kaishaku-necessary.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-next-exercise-"+name+".png")))
                inspect(page,base+"/blog/in-accordance-with-pursuant-to/","seo-third-"+name)
                assert "/blog/in-accordance-with-pursuant-to/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/in-accordance-with-pursuant-to.png" in og
                assert page.request.get(base+"/static/og/blog/in-accordance-with-pursuant-to.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-third-exercise-"+name+".png")))
                inspect(page,base+"/blog/english-sarcasm-phrases/","seo-fourth-"+name)
                assert "/blog/english-sarcasm-phrases/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/english-sarcasm-phrases.png" in og
                assert page.request.get(base+"/static/og/blog/english-sarcasm-phrases.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-fourth-exercise-"+name+".png")))
                inspect(page,base+"/blog/english-reading-nothing-sticks/","seo-fifth-"+name)
                assert "/blog/english-reading-nothing-sticks/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/english-reading-nothing-sticks.png" in og
                assert page.request.get(base+"/static/og/blog/english-reading-nothing-sticks.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-fifth-exercise-"+name+".png")))
                inspect(page,base+"/blog/whereas-meaning/","seo-sixth-"+name)
                assert "/blog/whereas-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/whereas-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/whereas-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-sixth-exercise-"+name+".png")))
                inspect(page,base+"/blog/herein-hereof-thereof-meaning/","seo-seventh-"+name)
                assert "/blog/herein-hereof-thereof-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/herein-hereof-thereof-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/herein-hereof-thereof-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-seventh-exercise-"+name+".png")))
                inspect(page,base+"/blog/deemed-meaning/","seo-eighth-"+name)
                assert "/blog/deemed-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/deemed-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/deemed-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-eighth-exercise-"+name+".png")))
                inspect(page,base+"/blog/indemnify-hold-harmless-meaning/","seo-ninth-"+name)
                assert "/blog/indemnify-hold-harmless-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/indemnify-hold-harmless-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/indemnify-hold-harmless-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-ninth-exercise-"+name+".png")))
                inspect(page,base+"/blog/uscpa-english-level-diagnosis/","seo-tenth-"+name)
                assert "/blog/uscpa-english-level-diagnosis/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                translation=page.locator(".diagnostic-translation")
                assert translation.count()==1 and translation.get_attribute("open") is None
                translation.locator("summary").click()
                assert translation.locator("li").count()==8 and translation.locator("li").first.is_visible()
                assert all(d.get_attribute("open") is None for d in exercises.all())
                translation.locator("summary").click()
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/uscpa-english-level-diagnosis.png" in og
                assert page.request.get(base+"/static/og/blog/uscpa-english-level-diagnosis.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-tenth-exercise-"+name+".png")))
                inspect(page,base+"/blog/debit-credit-how-to-remember/","seo-eleventh-"+name)
                assert "/blog/debit-credit-how-to-remember/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original T-account for Cash"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-eleventh-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/debit-credit-how-to-remember.png" in og
                assert page.request.get(base+"/static/og/blog/debit-credit-how-to-remember.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-eleventh-exercise-"+name+".png")))
                inspect(page,base+"/blog/accrual-accounting-meaning/","seo-twelfth-"+name)
                assert "/blog/accrual-accounting-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original accrual timeline"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-twelfth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/accrual-accounting-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/accrual-accounting-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-twelfth-exercise-"+name+".png")))
                inspect(page,base+"/blog/partial-double-negation-english/","seo-thirteenth-"+name)
                assert "/blog/partial-double-negation-english/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original negation diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-thirteenth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/partial-double-negation-english.png" in og
                assert page.request.get(base+"/static/og/blog/partial-double-negation-english.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-thirteenth-exercise-"+name+".png")))
                inspect(page,base+"/blog/shall-not-meaning/","seo-fourteenth-"+name)
                assert "/blog/shall-not-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original decision diagram for a contractual disclosure restriction"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-fourteenth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/shall-not-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/shall-not-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-fourteenth-exercise-"+name+".png")))
                inspect(page,base+"/blog/insofar-as-meaning/","seo-fifteenth-"+name)
                assert "/blog/insofar-as-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original scope diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-fifteenth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/insofar-as-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/insofar-as-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-fifteenth-exercise-"+name+".png")))
                inspect(page,base+"/blog/as-applicable-meaning/","seo-seventeenth-"+name)
                assert "/blog/as-applicable-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original contract branching diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-seventeenth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/as-applicable-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/as-applicable-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-seventeenth-exercise-"+name+".png")))
                inspect(page,base+"/blog/including-but-not-limited-to-meaning/","seo-eighteenth-"+name)
                assert "/blog/including-but-not-limited-to-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original inclusion diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-eighteenth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/including-but-not-limited-to-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/including-but-not-limited-to-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-eighteenth-exercise-"+name+".png")))
                inspect(page,base+"/blog/reasonable-efforts-meaning/","seo-nineteenth-"+name)
                assert "/blog/reasonable-efforts-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original effort-obligation timeline"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-nineteenth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/reasonable-efforts-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/reasonable-efforts-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-nineteenth-exercise-"+name+".png")))
                inspect(page,base+"/blog/material-breach-meaning/","seo-twentieth-"+name)
                assert "/blog/material-breach-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original cure-period timeline"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-twentieth-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/material-breach-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/material-breach-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-twentieth-exercise-"+name+".png")))
                inspect(page,base+"/blog/unless-otherwise-specified-meaning/","seo-unless-otherwise-specified-meaning-"+name)
                assert "/blog/unless-otherwise-specified-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original default-and-exception diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-unless-otherwise-specified-meaning-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/unless-otherwise-specified-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/unless-otherwise-specified-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-unless-otherwise-specified-meaning-exercise-"+name+".png")))
                inspect(page,base+"/blog/in-the-event-that-meaning/","seo-in-the-event-that-meaning-"+name)
                assert "/blog/in-the-event-that-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original event-trigger timeline"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-in-the-event-that-meaning-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/in-the-event-that-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/in-the-event-that-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-in-the-event-that-meaning-exercise-"+name+".png")))
                inspect(page,base+"/blog/for-and-on-behalf-of-meaning/","seo-for-and-on-behalf-of-meaning-"+name)
                assert "/blog/for-and-on-behalf-of-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original signature-role diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-for-and-on-behalf-of-meaning-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/for-and-on-behalf-of-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/for-and-on-behalf-of-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-for-and-on-behalf-of-meaning-exercise-"+name+".png")))
                inspect(page,base+"/blog/without-prejudice-meaning/","seo-without-prejudice-meaning-"+name)
                assert "/blog/without-prejudice-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original rights-reservation diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-without-prejudice-meaning-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/without-prejudice-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/without-prejudice-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-without-prejudice-meaning-exercise-"+name+".png")))
                inspect(page,base+"/blog/hereinafter-meaning/","seo-hereinafter-meaning-"+name)
                assert "/blog/hereinafter-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original defined-term map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-hereinafter-meaning-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/hereinafter-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/hereinafter-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-hereinafter-meaning-exercise-"+name+".png")))
                inspect(page,base+"/blog/for-the-avoidance-of-doubt-meaning/","seo-for-the-avoidance-of-doubt-meaning-"+name)
                assert "/blog/for-the-avoidance-of-doubt-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original clarification map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-for-the-avoidance-of-doubt-meaning-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/for-the-avoidance-of-doubt-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/for-the-avoidance-of-doubt-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-for-the-avoidance-of-doubt-meaning-exercise-"+name+".png")))
                inspect(page,base+"/blog/provided-however-that-meaning/","seo-provided-however-that-meaning-"+name)
                assert "/blog/provided-however-that-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original proviso decision map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-provided-however-that-meaning-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/provided-however-that-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/provided-however-that-meaning.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-provided-however-that-meaning-exercise-"+name+".png")))
                inspect(page,base+"/blog/shall-vs-will-contract/","seo-shall-vs-will-contract-"+name)
                assert "/blog/shall-vs-will-contract/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original obligation and event map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-shall-vs-will-contract-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/shall-vs-will-contract.png" in og
                assert page.request.get(base+"/static/og/blog/shall-vs-will-contract.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-shall-vs-will-contract-exercise-"+name+".png")))
                inspect(page,base+"/blog/contract-capitalized-terms/","seo-contract-capitalized-terms-"+name)
                assert "/blog/contract-capitalized-terms/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original capitalized term scope diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-contract-capitalized-terms-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/contract-capitalized-terms.png" in og
                assert page.request.get(base+"/static/og/blog/contract-capitalized-terms.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-contract-capitalized-terms-exercise-"+name+".png")))
                inspect(page,base+"/blog/english-slash-reading/","seo-english-slash-reading-"+name)
                assert "/blog/english-slash-reading/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original chunk attachment diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-english-slash-reading-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/english-slash-reading.png" in og
                assert page.request.get(base+"/static/og/blog/english-slash-reading.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-english-slash-reading-exercise-"+name+".png")))
                inspect(page,base+"/blog/english-sarcastic-jokes/","seo-english-sarcastic-jokes-"+name)
                assert "/blog/english-sarcastic-jokes/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original joke expectation diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-english-sarcastic-jokes-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/english-sarcastic-jokes.png" in og
                assert page.request.get(base+"/static/og/blog/english-sarcastic-jokes.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-english-sarcastic-jokes-exercise-"+name+".png")))
                inspect(page,base+"/blog/interesting-english-idioms/","seo-interesting-english-idioms-"+name)
                assert "/blog/interesting-english-idioms/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original idiom meaning map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-interesting-english-idioms-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/interesting-english-idioms.png" in og
                assert page.request.get(base+"/static/og/blog/interesting-english-idioms.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-interesting-english-idioms-exercise-"+name+".png")))
                inspect(page,base+"/blog/english-idiom-quiz/","seo-english-idiom-quiz-"+name)
                assert "/blog/english-idiom-quiz/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original idiom error diagnosis map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-english-idiom-quiz-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/english-idiom-quiz.png" in og
                assert page.request.get(base+"/static/og/blog/english-idiom-quiz.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-english-idiom-quiz-exercise-"+name+".png")))
                inspect(page,base+"/blog/eiken-pre1-vocabulary-test/","seo-eiken-pre1-vocabulary-test-"+name)
                assert "/blog/eiken-pre1-vocabulary-test/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original vocabulary diagnostic map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-eiken-pre1-vocabulary-test-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/eiken-pre1-vocabulary-test.png" in og
                assert page.request.get(base+"/static/og/blog/eiken-pre1-vocabulary-test.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-eiken-pre1-vocabulary-test-exercise-"+name+".png")))
                inspect(page,base+"/blog/english-participle-clause-exercises/","seo-english-participle-clause-exercises-"+name)
                assert "/blog/english-participle-clause-exercises/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original participle clause subject map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-english-participle-clause-exercises-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/english-participle-clause-exercises.png" in og
                assert page.request.get(base+"/static/og/blog/english-participle-clause-exercises.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-english-participle-clause-exercises-exercise-"+name+".png")))
                inspect(page,base+"/blog/english-relative-pronoun-exercises/","seo-english-relative-pronoun-exercises-"+name)
                assert "/blog/english-relative-pronoun-exercises/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original relative clause gap map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-english-relative-pronoun-exercises-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/english-relative-pronoun-exercises.png" in og
                assert page.request.get(base+"/static/og/blog/english-relative-pronoun-exercises.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-english-relative-pronoun-exercises-exercise-"+name+".png")))
                inspect(page,base+"/blog/english-conditional-exercises/","seo-english-conditional-exercises-"+name)
                assert "/blog/english-conditional-exercises/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original conditional time map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-english-conditional-exercises-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/english-conditional-exercises.png" in og
                assert page.request.get(base+"/static/og/blog/english-conditional-exercises.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-english-conditional-exercises-exercise-"+name+".png")))
                inspect(page,base+"/blog/english-reading-backtracking/","seo-english-reading-backtracking-"+name)
                assert "/blog/english-reading-backtracking/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original reading backtracking decision map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-english-reading-backtracking-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/english-reading-backtracking.png" in og
                assert page.request.get(base+"/static/og/blog/english-reading-backtracking.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-english-reading-backtracking-exercise-"+name+".png")))
                inspect(page,base+"/blog/english-sentence-parsing-exercises/","seo-english-sentence-parsing-exercises-"+name)
                assert "/blog/english-sentence-parsing-exercises/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original sentence parsing diagnostic map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-english-sentence-parsing-exercises-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    paragraphs=detail.locator("p")
                    assert paragraphs.count()==3
                    assert all(p.is_visible() for p in paragraphs.all())
                    assert "構造1点：" in paragraphs.nth(1).inner_text()
                    assert "意味1点：" in paragraphs.nth(2).inner_text()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                    assert all(not p.is_visible() for p in paragraphs.all())
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/english-sentence-parsing-exercises.png" in og
                assert page.request.get(base+"/static/og/blog/english-sentence-parsing-exercises.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-english-sentence-parsing-exercises-exercise-"+name+".png")))
                inspect(page,base+"/blog/therein-meaning/","seo-therein-meaning-"+name)
                assert "/blog/therein-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original therein antecedent diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-therein-meaning-panel-"+name+".png")))
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4),(".therein-cases details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p").first
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/therein-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/therein-meaning.png").ok
                inspect(page,base+"/blog/subject-to-change-meaning/","seo-subject-to-change-meaning-"+name)
                assert "/blog/subject-to-change-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original subject to change diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-subject-to-change-meaning-panel-"+name+".png")))
                cases=page.locator(".change-cases details")
                assert cases.count()==4
                for detail in cases.all():
                    answer=detail.locator("p").first
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/subject-to-change-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/subject-to-change-meaning.png").ok
                inspect(page,base+"/blog/provided-that-meaning/","seo-provided-that-meaning-"+name)
                assert "/blog/provided-that-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original provided that diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-provided-that-meaning-panel-"+name+".png")))
                cases=page.locator(".provided-cases details")
                assert cases.count()==4
                for detail in cases.all():
                    answer=detail.locator("p").first
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/provided-that-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/provided-that-meaning.png").ok
                inspect(page,base+"/blog/to-the-extent-meaning/","seo-to-the-extent-meaning-"+name)
                assert "/blog/to-the-extent-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original extent diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-to-the-extent-meaning-panel-"+name+".png")))
                cases=page.locator(".extent-cases details")
                assert cases.count()==4
                for detail in cases.all():
                    answer=detail.locator("p").first
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/to-the-extent-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/to-the-extent-meaning.png").ok
                inspect(page,base+"/blog/notwithstanding-meaning/","seo-notwithstanding-meaning-"+name)
                assert "/blog/notwithstanding-meaning/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original notwithstanding clause decision diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-notwithstanding-meaning-panel-"+name+".png")))
                cases=page.locator(".notwithstanding-cases details")
                assert cases.count()==4
                for detail in cases.all():
                    answer=detail.locator("p").first
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/notwithstanding-meaning.png" in og
                assert page.request.get(base+"/static/og/blog/notwithstanding-meaning.png").ok
                inspect(page,base+"/blog/eiken-pre1-vocabulary-list/","seo-eiken-pre1-vocabulary-list-"+name)
                assert "/blog/eiken-pre1-vocabulary-list/" in articles
                assert page.locator("table td strong[lang=en]").count()==36
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original vocabulary diagram distinguishing imply from infer"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-eiken-pre1-vocabulary-list-panel-"+name+".png")))
                cards=page.locator(".eiken-recall details")
                assert cards.count()==36
                assert page.locator(".eiken-recall").count()==6
                words=page.locator("table td strong[lang=en]").all_text_contents()
                assert page.locator(".eiken-recall details strong[lang=en]").all_text_contents()==words
                for detail in cards.all():
                    answer=detail.locator("p").first
                    assert not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert not answer.is_visible()
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/eiken-pre1-vocabulary-list.png" in og
                assert page.request.get(base+"/static/og/blog/eiken-pre1-vocabulary-list.png").ok
                inspect(page,base+"/blog/uscpa-vocabulary-list/","seo-uscpa-vocabulary-list-"+name)
                assert "/blog/uscpa-vocabulary-list/" in articles
                assert page.locator("table td strong[lang=en]").count()==48
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original USCPA revenue and cash timing diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-uscpa-vocabulary-list-panel-"+name+".png")))
                recall=page.locator(".uscpa-recall details")
                assert recall.count()==6
                for detail in recall.all():
                    answer=detail.locator("p")
                    assert not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert not answer.is_visible()
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/uscpa-vocabulary-list.png" in og
                assert page.request.get(base+"/static/og/blog/uscpa-vocabulary-list.png").ok
                inspect(page,base+"/blog/funny-english-mishearings/","seo-funny-english-mishearings-"+name)
                assert "/blog/funny-english-mishearings/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                panel=page.locator('svg[aria-label^="Original word boundary diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                assert page.locator("#soramimi-lab button[data-say]").count()==24
                assert page.locator("#soramimi-lab input[type=text]").count()==8
                assert page.request.get(base+"/static/soramimi-listening.js").ok
                page.evaluate("""() => {
                    window.__speechCalls = [];
                    Object.defineProperty(window, 'speechSynthesis', {configurable:true,value:{
                        cancel(){ window.__speechCalls.push('cancel'); },
                        getVoices(){return [];},
                        speak(u){window.__speechCalls.push([u.text,u.lang,u.rate]); u.onstart(); u.onend();}
                    }});
                    Object.defineProperty(window,'SpeechSynthesisUtterance',{configurable:true,value:class {
                        constructor(text){this.text=text;}
                    }});
                }""")
                first=page.locator("#soramimi-lab .editorial-practice li").first
                first.locator(':scope > .soramimi-controls button[data-rate="1"]').click()
                first.locator('button[data-rate="0.75"]').click()
                assert page.evaluate("window.__speechCalls")==["cancel",["Show you.","en-US",1],"cancel",["Show you.","en-US",0.75]]
                assert page.locator("[data-speech-status]").inner_text()=="再生終了。"
                first.locator("input").fill("しょうゆ？")
                first.locator("details summary").click()
                first.locator("details button[data-say]").click()
                assert page.evaluate("window.__speechCalls.slice(-2)")==["cancel",["I'll show you the photo.","en-US",1]]
                assert first.locator("input").input_value()=="しょうゆ？"
                first.locator("details summary").click()
                page.locator("[data-stop-speech]").click()
                assert page.locator("[data-speech-status]").inner_text()=="停止しました。"
                page.evaluate("() => { window.speechSynthesis.speak = u => u.onerror(); }")
                first.locator(':scope > .soramimi-controls button[data-rate="1"]').click()
                assert "再生できませんでした" in page.locator("[data-speech-status]").inner_text()
                page.evaluate("Object.defineProperty(window,'speechSynthesis',{configurable:true,value:undefined})")
                first.locator(':scope > .soramimi-controls button[data-rate="1"]').click()
                assert "この環境では" in page.locator("[data-speech-status]").inner_text()
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p").first
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/funny-english-mishearings.png" in og
                assert page.request.get(base+"/static/og/blog/funny-english-mishearings.png").ok
                inspect(page,base+"/blog/english-idioms-list/","seo-english-idioms-list-"+name)
                assert "/blog/english-idioms-list/" in articles
                assert page.locator("table td strong[lang=en]").count()==48
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original idiom response map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-english-idioms-list-panel-"+name+".png")))
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/english-idioms-list.png" in og
                assert page.request.get(base+"/static/og/blog/english-idioms-list.png").ok
                inspect(page,base+"/blog/accounting-account-titles-english/","seo-accounting-account-titles-english-"+name)
                assert "/blog/accounting-account-titles-english/" in articles
                assert page.locator("table td strong[lang=en]").count()==42
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original accounting diagram contrasting seller receivable"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-accounting-account-titles-english-panel-"+name+".png")))
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                balance=page.locator("table").filter(has=page.get_by_role("columnheader",name="Balance sheet",exact=True))
                assert balance.count()==1
                amounts=[int(x.inner_text()) for x in balance.locator("tbody tr td:nth-child(2)").all()]
                assert sum(amounts[:5])==amounts[5]==sum(amounts[6:12])==amounts[12]
                income=page.locator("table").filter(has=page.get_by_role("columnheader",name="Income statement",exact=True))
                assert income.count()==1
                values=[int(x.inner_text()) for x in income.locator("tbody tr td:nth-child(2)").all()]
                assert values[0]-values[1]==values[2] and values[2]-values[3]==values[4] and values[4]-values[5]-values[6]==values[7]
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/accounting-account-titles-english.png" in og
                assert page.request.get(base+"/static/og/blog/accounting-account-titles-english.png").ok
                inspect(page,base+"/blog/english-phrasal-verbs-list/","seo-english-phrasal-verbs-list-"+name)
                assert "/blog/english-phrasal-verbs-list/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                assert page.locator("table td strong[lang=en]").count()==36
                diagram=page.locator(".kw-concept")
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original phrasal verb decision map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-english-phrasal-verbs-list-panel-"+name+".png")))
                for selector,count in [(".editorial-practice details",8),(".transfer-practice details",4)]:
                    exercises=page.locator(selector)
                    assert exercises.count()==count
                    for detail in exercises.all():
                        answer=detail.locator("p")
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                        detail.locator("summary").click()
                        assert answer.is_visible()
                        detail.locator("summary").click()
                        assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/english-phrasal-verbs-list.png" in og
                assert page.request.get(base+"/static/og/blog/english-phrasal-verbs-list.png").ok
                inspect(page,base+"/blog/english-contract-reading-practice/","seo-english-contract-reading-practice-"+name)
                assert "/blog/english-contract-reading-practice/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original contract timeline"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-english-contract-reading-practice-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    answer=detail.locator("p")
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                for detail in page.locator("details").filter(has=page.locator("summary",has_text="の訳を見る")).all():
                    paragraphs=detail.locator("p")
                    assert paragraphs.count()>=3 and all(not p.is_visible() for p in paragraphs.all())
                    detail.locator("summary").click()
                    assert all(p.is_visible() for p in paragraphs.all())
                    detail.locator("summary").click()
                    assert all(not p.is_visible() for p in paragraphs.all())
                transfer=page.locator(".transfer-practice details")
                assert transfer.count()==4
                for detail in transfer.all():
                    answer=detail.locator("p")
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/english-contract-reading-practice.png" in og
                assert page.request.get(base+"/static/og/blog/english-contract-reading-practice.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-english-contract-reading-practice-exercise-"+name+".png")))
                inspect(page,base+"/blog/english-long-reading-practice/","seo-english-long-reading-practice-"+name)
                assert "/blog/english-long-reading-practice/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original evidence and inference map"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-english-long-reading-practice-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail, expected in zip(exercises.all(), ["B", "A", "D", "C", "A", "D", "B", "C"]):
                    answer=detail.locator("p")
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible() and answer.inner_text().startswith(expected+"。")
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                translations=page.locator("details").filter(has=page.locator("summary",has_text="全訳を見る"))
                assert translations.count()==3
                for detail in translations.all():
                    paragraphs=detail.locator("p")
                    assert paragraphs.count()==4 and all(not p.is_visible() for p in paragraphs.all())
                    detail.locator("summary").click()
                    assert all(p.is_visible() for p in paragraphs.all())
                    detail.locator("summary").click()
                    assert all(not p.is_visible() for p in paragraphs.all())
                transfer=page.locator(".transfer-practice details")
                assert transfer.count()==4
                for detail in transfer.all():
                    answer=detail.locator("p")
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                    detail.locator("summary").click()
                    assert answer.is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None and not answer.is_visible()
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/english-long-reading-practice.png" in og
                assert page.request.get(base+"/static/og/blog/english-long-reading-practice.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-english-long-reading-practice-exercise-"+name+".png")))
                inspect(page,base+"/blog/english-subject-verb-identification/","seo-twentyfirst-"+name)
                assert "/blog/english-subject-verb-identification/" in articles
                assert page.locator(".kw-diagram-row").count()==3
                diagram=page.locator(".kw-concept")
                diagram.scroll_into_view_if_needed()
                assert diagram.evaluate("(el)=>el.scrollWidth <= el.clientWidth + 2")
                panel=page.locator('svg[aria-label^="Original syntactic diagram"]')
                assert panel.count()==1 and panel.is_visible()
                assert panel.evaluate("(el)=>el.getBoundingClientRect().width <= document.documentElement.clientWidth")
                panel.scroll_into_view_if_needed()
                page.screenshot(path=str(OUT / ("seo-twentyfirst-panel-"+name+".png")))
                exercises=page.locator(".editorial-practice details")
                assert exercises.count()==8
                for detail in exercises.all():
                    assert detail.get_attribute("open") is None
                    detail.locator("summary").click()
                    assert detail.locator("p").is_visible()
                    detail.locator("summary").click()
                    assert detail.get_attribute("open") is None
                for link in page.locator(".ke-toc a").all():
                    assert page.evaluate("(h)=>!!document.getElementById(h.slice(1))",link.get_attribute("href"))
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                og=page.locator('meta[property="og:image"]').get_attribute("content")
                assert "/static/og/blog/english-subject-verb-identification.png" in og
                assert page.request.get(base+"/static/og/blog/english-subject-verb-identification.png").ok
                exercises.first.scroll_into_view_if_needed()
                exercises.first.locator("summary").click()
                page.screenshot(path=str(OUT / ("seo-twentyfirst-exercise-"+name+".png")))
                context.close()
            browser.close()
    finally:
        server.shutdown()
    print("Browser acceptance: home, library search, responsive navigation and article links OK")

if __name__ == "__main__":
    main()
