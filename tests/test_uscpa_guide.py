import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from lib import md
from templates import blog


class UscpaGuideTest(unittest.TestCase):
    def render(self, slug):
        source = (ROOT / "content" / "blog" / (slug + ".md")).read_text(encoding="utf-8")
        meta, body = md.render_article(source)
        article = {**meta, "slug": slug, "html": body}
        cfg = json.loads((ROOT / "site_config.json").read_text(encoding="utf-8"))
        cfg["build_version"] = "test"
        return blog.render_article(cfg, article)

    def test_guide_has_canonical_worksheet_and_official_sources(self):
        with patch("templates.blog.uscpa_course_ad", return_value=""):
            html = self.render("uscpa-eligibility-cost")
        self.assertIn('rel="canonical" href="https://en.kokeniwa.net/blog/uscpa-eligibility-cost/"', html)
        self.assertIn('id="budget-worksheet"', html)
        self.assertIn('id="uscpa-budget-fields"', html)
        self.assertIn('/static/uscpa-budget-worksheet.js', html)
        self.assertNotIn('<form id="uscpa-budget', html)
        self.assertIn('https://nasba.org/internationalexam/', html)
        self.assertIn('href="/blog/accounting-english-basics/"', html)
        self.assertNotIn('data-course-placement=', html)
        self.assertNotIn("{{uscpa-course-offers}}", html)

    def test_guide_compares_courses_with_official_sources(self):
        with patch("templates.blog.uscpa_course_ad", return_value=""):
            html = self.render("uscpa-eligibility-cost")
        self.assertIn("USCPA講座を比較する", html)
        self.assertIn('href="https://www.abitus.co.jp/uscpa/entry/tuition/"', html)
        self.assertIn('href="https://cpa-net.jp/course/uscpa/info/uscpa_courseoutline/"', html)
        self.assertNotIn('data-course-placement=', html)

    def test_accounting_article_links_to_guide_without_worksheet(self):
        html = self.render("accounting-english-basics")
        self.assertIn('href="/blog/uscpa-eligibility-cost/"', html)
        self.assertNotIn('id="uscpa-budget-fields"', html)
        self.assertNotIn('data-affiliate-placement="eligibility-guide"', html)

    def test_accounting_diagnostic_renders_answers_and_primary_sources(self):
        html = self.render("accounting-english-basics")
        self.assertIn("USCPAは英語ができないと無理", html)
        self.assertIn("FAR・時点と期間", html)
        self.assertIn("AUD・証拠と結論", html)
        self.assertIn("REG・必要条件", html)
        self.assertLess(html.index("解答と読み直す場所"), html.index("間違えた理由に合わせて復習する"))
        self.assertIn('href="https://www.aicpa-cima.com/resources/article/get-familiar-with-the-cpa-exam-by-practicing-with-our-sample-tests"', html)
        self.assertIn('href="/vocab/uscpa/"', html)
        self.assertIn('href="/blog/uscpa-eligibility-cost/"', html)

    def test_guide_uses_its_own_course_placement(self):
        with patch("templates.blog.uscpa_course_ad", return_value="<aside>approved</aside>") as ad:
            html = self.render("uscpa-eligibility-cost")
        ad.assert_called_once_with("https://en.kokeniwa.net", "eligibility-guide")
        self.assertIn("<aside>approved</aside>", html)
        self.assertLess(html.index("USCPA講座を比較する"), html.index("<aside>approved</aside>"))
        self.assertLess(html.index("<aside>approved</aside>"), html.index("講座が必要か迷う場合"))

    def test_guide_links_to_optional_uscpa_book(self):
        html = self.render("uscpa-eligibility-cost")
        self.assertEqual(html.count('data-affiliate-placement="eligibility-guide"'), 1)
        self.assertIn('href="https://www.amazon.co.jp/dp/B0HBJ6BKVZ?tag=kokeniwa-22"', html)
        self.assertIn('rel="sponsored noopener"', html)
        self.assertIn("無料カードを試したうえで", html)


if __name__ == "__main__":
    unittest.main()
