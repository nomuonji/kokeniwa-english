"""Regression tests for contextual study guide navigation."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "site"))
from lib import study_guides


class StudyGuideTests(unittest.TestCase):
    def test_links_follow_intro_and_escape_titles(self):
        hub, slugs = next(iter(study_guides.GUIDES.items()))
        articles = [{"slug": slug, "title": f"Guide & {slug}"} for slug in slugs]
        page = '<main><h1>Practice</h1><p class="lead">Introduction.</p><div>Questions</div></main>'
        result = study_guides.add_links(hub, page, articles, "en")
        self.assertIn("Guide &amp;", result)
        self.assertLess(result.index("Introduction."), result.index("Related study guides"))
        self.assertLess(result.index("Related study guides"), result.index("Questions"))
        for slug in slugs:
            self.assertIn(f'href="/blog/{slug}/"', result)

    def test_unmapped_pages_are_unchanged(self):
        page = "<main><h1>Other</h1></main>"
        self.assertEqual(study_guides.add_links("/other/", page, [], "en"), page)

    def test_missing_or_noindex_destination_fails(self):
        all_paths = set(study_guides.GUIDES)
        all_paths.update(f"/blog/{slug}/" for slugs in study_guides.GUIDES.values() for slug in slugs)
        study_guides.validate(all_paths)
        target = next(f"/blog/{slug}/" for slugs in study_guides.GUIDES.values() for slug in slugs)
        all_paths.remove(target)
        with self.assertRaisesRegex(ValueError, "not indexable"):
            study_guides.validate(all_paths)

    def test_missing_published_article_fails(self):
        hub = next(iter(study_guides.GUIDES))
        with self.assertRaisesRegex(ValueError, "Missing published"):
            study_guides.add_links(hub, "<main><h1>Practice</h1></main>", [], "en")


if __name__ == "__main__":
    unittest.main()
