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

def check_font_styles(browser, base):
    """Check the font stylesheet activates with and without page JavaScript."""
    for javascript in (True, False):
        context = browser.new_context(java_script_enabled=javascript)
        def serve_font_css(route):
            url = route.request.url
            if url.startswith("https://fonts.googleapis.com/"):
                # A deterministic CSS marker avoids depending on the external font service.
                route.fulfill(status=200, content_type="text/css",
                              body=":root { --font-css-test: loaded; }")
            elif url.startswith(base + "/"):
                route.continue_()
            else:
                route.abort()
        context.route("**/*", serve_font_css)
        page = context.new_page()
        response = page.goto(base + "/", wait_until="load")
        assert response and response.ok
        marker = page.locator("html").evaluate(
            "(el) => getComputedStyle(el).getPropertyValue('--font-css-test').trim()")
        assert marker == "loaded", (javascript, marker)
        context.close()


def main():
    server = ThreadingHTTPServer(("127.0.0.1", 0), partial(QuietHandler, directory=str(ROOT / "dist")))
    Thread(target=server.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{server.server_port}"
    urls = ET.parse(ROOT / "dist" / "sitemap.xml").findall(".//{http://www.sitemaps.org/schemas/sitemap/0.9}loc")
    articles = [urlsplit(x.text).path for x in urls if x.text and urlsplit(x.text).path.startswith("/blog/") and urlsplit(x.text).path.count("/") == 3]
    try:
        with sync_playwright() as p:
            browser = p.chromium.launch()
            check_font_styles(browser, base)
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
                inspect(page,base+"/blog/accounting-english-basics/","accounting-tables-"+name)
                tables=page.locator(".markdown-table")
                assert tables.count() == 2
                assert tables.first.locator("thead th").count() == 4
                assert tables.first.locator("tbody tr").count() >= 5
                dimensions=tables.first.evaluate("(el) => ({scroll:el.scrollWidth, client:el.clientWidth, overflow:getComputedStyle(el).overflowX})")
                assert dimensions["overflow"] == "auto", dimensions
                if width == 390:
                    assert dimensions["scroll"] > dimensions["client"], dimensions
                inspect(page,base+"/blog/uscpa-eligibility-cost/","uscpa-budget-"+name)
                form=page.locator("#uscpa-budget-fields")
                form.wait_for(state="visible")
                for field, value in {"course":"300000","units":"100000","other":"10000",
                                     "evaluation":"250","domestic":"1000","international":"390",
                                     "attempts":"4","rate":"150"}.items():
                    form.locator(f'[name="{field}"]').fill(value)
                assert "831,500" in page.locator("#uscpa-budget-result").inner_text()
                assert page.evaluate("document.documentElement.scrollWidth <= document.documentElement.clientWidth + 2")
                form.get_by_role("button",name="入力をリセット").click()
                page.wait_for_function("document.querySelector('#uscpa-budget-result').textContent.includes('入力')")
                context.close()
            browser.close()
    finally:
        server.shutdown()
    print("Browser acceptance: home, library search, responsive navigation and article links OK")

if __name__ == "__main__":
    main()
