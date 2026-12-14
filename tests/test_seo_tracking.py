import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "site"))
from lib import seo_tracking as s

class TrackingTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        (self.root / "docs/seo").mkdir(parents=True)
        (self.root / "content/blog").mkdir(parents=True)
        (self.root / "site_config.json").write_text('{"base_url":"https://example.com"}')
        (self.root / "docs/seo/legacy-untracked.json").write_text('["legacy"]')
        (self.root / "docs/seo/keyword-stock.md").write_text(f"### {s.GROUP_PREFIX}-01 | Test\n| example | 100 | 0 |\n")
        self.meta = dict(group=s.GROUP_PREFIX+"-01", market=s.MARKET, language=s.LANGUAGE, research_date="2026-12-14", volume_period="2025-12/2026-11", source="docs/seo/keyword-stock.md", primary="example", keywords=[dict(query="example", monthly_searches=100, ads_competition=0)])
    def article(self, slug, meta=None, draft=False):
        content = "---\ntitle: Test\ndate: 2020-01-01\n"
        if draft:
            content += "draft: true\n"
        if meta is not None:
            content += "seo_tracking: "+json.dumps(meta)+"\n"
        (self.root / "content/blog" / (slug+".md")).write_text(content+"---\nBody")
    def test_new_missing_fails_even_backdated(self):
        self.article("new")
        with self.assertRaisesRegex(ValueError, "required seo_tracking"):
            s.collect(self.root)
    def test_legacy_and_draft_exempt(self):
        self.article("legacy")
        self.article("draft", draft=True)
        self.article("new", self.meta)
        rows, missing = s.collect(self.root)
        self.assertEqual(missing, ["legacy"])
        self.assertEqual(rows[0]["url"], "https://example.com/blog/new/")
    def test_missing_field_and_wrong_type(self):
        for key, value in [("primary", ""), ("market", "ZZ"), ("volume_period", "2027-01/2027-02"), ("keywords", [])]:
            with self.subTest(key=key):
                self.article("new", dict(self.meta, **{key:value}))
                with self.assertRaises(ValueError):
                    s.collect(self.root)
    def test_duplicate_primary(self):
        self.article("a", self.meta)
        self.article("b", self.meta)
        with self.assertRaisesRegex(ValueError, "Duplicate primary"):
            s.collect(self.root)
    def test_unknown_stock_query_and_group(self):
        self.article("new", dict(self.meta, group=s.GROUP_PREFIX+"-99"))
        with self.assertRaisesRegex(ValueError, "unknown keyword stock group"):
            s.collect(self.root)
        self.article("new", dict(self.meta, primary="unknown", keywords=[dict(query="unknown", monthly_searches=10, ads_competition=0)]))
        with self.assertRaisesRegex(ValueError, "keyword not found"):
            s.collect(self.root)
    def test_invalid_legacy_metadata_fails(self):
        self.article("legacy", {})
        with self.assertRaises(ValueError):
            s.collect(self.root)

if __name__ == "__main__":
    unittest.main()
