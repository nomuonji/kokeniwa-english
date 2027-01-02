import unittest
from html.parser import HTMLParser
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "site"))
from lib.affiliate import LEGAL_ASIN, USCPA_ASIN, amazon_url, legal_book_cta, uscpa_book_cta
from lib.uscpa_course import approved_creative, course_ad_html, uscpa_course_ad


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.append(dict(attrs))


class UscpaAffiliateTest(unittest.TestCase):
    def test_contextual_links_and_disclosure(self):
        for placement in ("accounting-article", "uscpa-vocab", "eligibility-guide"):
            with self.subTest(placement=placement):
                html = uscpa_book_cta(placement)
                parser = Links()
                parser.feed(html)
                direct = [link for link in parser.links if link.get("data-affiliate-placement") == placement]
                self.assertEqual(len(direct), 1)
                self.assertEqual(direct[0]["href"], amazon_url(USCPA_ASIN))
                self.assertIn("tag=kokeniwa-22", direct[0]["href"])
                self.assertIn("sponsored", direct[0]["rel"].split())
                self.assertIn("noopener", direct[0]["rel"].split())
                self.assertIn("Amazon.co.jp アソシエイト", html)
                self.assertIn("/books/#book-uscpa", [link["href"] for link in parser.links])

    def test_reject_unrelated_placement(self):
        with self.assertRaises(ValueError):
            uscpa_book_cta("legal-vocab")

class UscpaCourseAdTest(unittest.TestCase):
    SITE = "https://en.kokeniwa.net"
    CODE = ('<a href="https://h.accesstrade.net/sp/cc?rk=Test123456" '
            'rel="nofollow">アビタス USCPA</a>'
            '<img src="https://h.accesstrade.net/sp/rr?rk=Test123456" width="1" height="1">')

    def offer(self, **changes):
        return dict({"provider": "accesstrade", "program_id": "548908", "site_url": self.SITE, "status": "approved",
                     "verified_on": "2026-12-27", "link_code": self.CODE}, **changes)

    def test_preserves_approved_creative(self):
        self.assertEqual(approved_creative(self.offer(), self.SITE), self.CODE)

    def test_guide_placement_requires_approval_and_preserves_code(self):
        html = course_ad_html(self.offer(), self.SITE, "eligibility-guide")
        self.assertIn('data-course-placement="eligibility-guide"', html)
        self.assertIn(self.CODE, html)
        self.assertIn("広告", html)
        self.assertEqual(course_ad_html(self.offer(status="pending"), self.SITE, "eligibility-guide"), "")
        with self.assertRaises(ValueError):
            course_ad_html(self.offer(), self.SITE, "unrelated")

    def test_pending_or_other_site_never_renders(self):
        for change in ({"status": "pending"}, {"site_url": "https://ja.kokeniwa.net"},
                       {"program_id": "other"}, {"provider": "other"}, {"site_url": None}, {"verified_on": None},
                       {"verified_on": "2026-02-31"}):
            with self.subTest(change=change):
                self.assertEqual(approved_creative(self.offer(**change), self.SITE), "")

    def test_rejects_modified_or_unsafe_creative(self):
        for code in (self.CODE.replace("h.accesstrade.net", "h.accesstrade.net.example"),
                     self.CODE.replace('rel="nofollow"', 'onclick="alert(1)"'),
                     self.CODE.replace("rk=Test123456", "rk=Other123456", 1),
                     self.CODE + "<script>alert(1)</script>", self.CODE + self.CODE,
                     '<a href="javascript:alert(1)">x</a>'):
            with self.subTest(code=code):
                self.assertEqual(approved_creative(self.offer(link_code=code), self.SITE), "")

    def test_current_pending_configuration_has_no_ad(self):
        import json
        from lib.uscpa_course import OFFER_FILE
        offer = json.loads(OFFER_FILE.read_text(encoding="utf-8"))
        if offer["status"] == "pending":
            self.assertEqual(uscpa_course_ad(self.SITE), "")


class LegalAffiliateTest(unittest.TestCase):
    def test_contextual_links_and_disclosure(self):
        for placement in ("legal-vocab", "legal-contract-article", "legal-first-steps-article"):
            with self.subTest(placement=placement):
                html = legal_book_cta(placement)
                parser = Links()
                parser.feed(html)
                direct = [a for a in parser.links if a.get("data-affiliate-placement") == placement]
                self.assertEqual(len(direct), 1)
                self.assertEqual(direct[0]["href"], amazon_url(LEGAL_ASIN))
                self.assertEqual(direct[0]["data-affiliate-book"], "legal")
                self.assertTrue({"sponsored", "noopener"}.issubset(direct[0]["rel"].split()))
                self.assertIn("Amazon.co.jp アソシエイト", html)
                self.assertIn("/books/#book-legal", [a["href"] for a in parser.links])
        with self.assertRaises(ValueError):
            legal_book_cta("uscpa-vocab")

    def test_only_related_pages_render_the_link(self):
        import json
        from lib import md
        from templates import blog, vocab
        root = Path(__file__).resolve().parents[1]
        cfg = json.loads((root / "site_config.json").read_text(encoding="utf-8"))
        cfg["build_version"] = "test"
        for slug, placement in (("legal-english-contract-terms", "legal-contract-article"),
                                ("legal-english-first-steps", "legal-first-steps-article")):
            with self.subTest(slug=slug):
                source = (root / "content" / "blog" / (slug + ".md")).read_text(encoding="utf-8")
                meta, body = md.render_article(source)
                html = blog.render_article(cfg, {**meta, "slug": slug, "html": body})
                self.assertIn('data-affiliate-placement="' + placement + '"', html)
        legal = vocab.render_trainer(cfg, "legal", {"contracts": [{}]})
        uscpa = vocab.render_trainer(cfg, "uscpa", {"far": [{}]})
        self.assertIn('data-affiliate-placement="legal-vocab"', legal)
        self.assertNotIn('data-affiliate-placement="legal-vocab"', uscpa)
        self.assertIn('data-affiliate-placement="uscpa-vocab"', uscpa)
        self.assertIn('href="/blog/uscpa-eligibility-cost/"', uscpa)
        self.assertNotIn('href="/blog/uscpa-eligibility-cost/"', legal)


if __name__ == "__main__":
    unittest.main()
