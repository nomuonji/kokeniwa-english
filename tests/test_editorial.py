import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "site"))
from templates.editorial import article_navigation

class EditorialTest(unittest.TestCase):
    def test_stable_unique_and_preserved(self):
        html = '<h2 id="existing">Original</h2><h2>A &amp; B</h2><h3>A &amp; B</h3><p>body</p>'
        result, toc = article_navigation(html, False)
        self.assertIn('href="#existing"', toc)
        self.assertIn("A &amp; B", toc)
        self.assertIn('<p>body</p>', result)
        import re
        ids = re.findall(r'id="([^"]+)"', result)
        self.assertEqual(len(ids), len(set(ids)))
        for id_ in ids:
            self.assertIn('href="#' + id_ + '"', toc)
        self.assertEqual((result, toc), article_navigation(html, False))
    def test_short_article_no_toc(self):
        self.assertEqual(article_navigation("<h2>One</h2>", True)[1], "")
    def test_existing_unrelated_anchor_collision(self):
        first, _ = article_navigation("<h2>One</h2>", True)
        import re
        id_ = re.search(r'id="([^"]+)"', first).group(1)
        second, _ = article_navigation(f'<div id="{id_}"></div><h2>One</h2>', True)
        self.assertIn(f'id="{id_}-2"', second)

if __name__ == "__main__":
    unittest.main()
