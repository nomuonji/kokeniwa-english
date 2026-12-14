"""Regression tests for public library inclusion and metadata safety."""
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "site"))
from templates.library import collect

class LibraryTests(unittest.TestCase):
    def test_only_indexable_and_most_specific_group(self):
        cfg = {"site_name": "Test"}
        groups = [("/reading/", "Reading", ""), ("/reading/articles/", "Long", "")]
        doc = '<title>Example &amp; test｜Test</title><meta name="description" content="An example">'
        pages = {"/reading/1/": doc, "/reading/articles/a/": doc, "/reading/bonus/": doc}
        result = collect(cfg, pages, {"/reading/1/", "/reading/articles/a/"}, groups)
        self.assertEqual(result["/reading/"], [("/reading/1/", "Example & test", "An example")])
        self.assertEqual(result["/reading/articles/"][0][0], "/reading/articles/a/")

    def test_inconsistent_noindex_rejected(self):
        with self.assertRaisesRegex(ValueError, "noindex"):
            collect({"site_name":"Test"}, {"/reading/a/": '<title>Example</title><meta name="robots" content="noindex,follow">'}, {"/reading/a/"}, [("/reading/", "Reading", "")])

if __name__ == "__main__":
    unittest.main()
