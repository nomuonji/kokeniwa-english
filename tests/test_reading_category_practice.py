"""Regression checks for the public reading-category exercises."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "site"))
from lib import config
from templates.reading import _category_practice, category_url


class ReadingCategoryPracticeTest(unittest.TestCase):
    def test_guides_have_distinct_examples_and_valid_destination(self):
        cases = {
            "省略・共通関係": ("ellipsis-mini-practice", "others [prefer]", "the designer can"),
            "名詞構文・無生物主語": ("nominal-mini-practice", "delay in approval", "value of the payment"),
        }
        for category, (heading, first, second) in cases.items():
            with self.subTest(category=category):
                html = _category_practice(category)
                self.assertIn(heading, html)
                self.assertIn(first, html)
                self.assertIn(second, html)
                self.assertEqual(html.count("<details>"), 2)
                self.assertIn('href="' + category_url("構文把握") + '"', html)

    def test_other_categories_do_not_receive_unrelated_examples(self):
        self.assertIn("structure-mini-practice", _category_practice("構文把握"))
        self.assertEqual(_category_practice("比較"), "")
        self.assertEqual(config.CATEGORY_SLUGS["省略・共通関係"], "ellipsis")
        self.assertEqual(config.CATEGORY_SLUGS["名詞構文・無生物主語"], "nominal-constructions")


if __name__ == "__main__":
    unittest.main()
