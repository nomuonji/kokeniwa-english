import unittest
from html.parser import HTMLParser
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "site"))
from lib.affiliate import USCPA_ASIN, amazon_url, uscpa_book_cta


class Links(HTMLParser):
    def __init__(self):
        super().__init__()
        self.links = []

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.links.append(dict(attrs))


class UscpaAffiliateTest(unittest.TestCase):
    def test_contextual_links_and_disclosure(self):
        for placement in ("accounting-article", "uscpa-vocab"):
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


if __name__ == "__main__":
    unittest.main()
