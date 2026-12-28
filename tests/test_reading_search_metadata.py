import json
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from templates import reading


class SearchPage(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.titles, self.descriptions, self.headings = [], [], []
        self.current = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ("title", "h1"):
            self.current = tag
            (self.titles if tag == "title" else self.headings).append("")
        if tag == "meta" and attrs.get("name") == "description":
            self.descriptions.append(attrs.get("content", ""))

    def handle_endtag(self, tag):
        if tag == self.current:
            self.current = None

    def handle_data(self, data):
        if self.current in ("title", "h1"):
            (self.titles if self.current == "title" else self.headings)[-1] += data


class ReadingSearchMetadataTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads((ROOT / "site_config.json").read_text())
        cls.config["build_version"] = "test"
        cls.problems = [json.loads(line) for line in
                        (ROOT / "data/reading_problems.jsonl").read_text().splitlines() if line.strip()]

    def test_public_exercises_have_distinct_descriptive_metadata(self):
        titles, descriptions = set(), set()
        for index, problem in enumerate(self.problems):
            page = SearchPage(reading.render_problem(self.config, self.problems, index))
            with self.subTest(id=problem["id"]):
                self.assertEqual(len(page.titles), 1)
                self.assertEqual(len(page.descriptions), 1)
                self.assertEqual(len(page.headings), 1)
                self.assertIn(problem["point"], page.titles[0])
                self.assertIn(problem["point"], page.headings[0])
                self.assertIn(problem["point"], page.descriptions[0])
                self.assertNotIn(page.titles[0], titles)
                self.assertNotIn(page.descriptions[0], descriptions)
            titles.add(page.titles[0])
            descriptions.add(page.descriptions[0])

    def test_structure_hub_has_independent_practice_only_on_that_hub(self):
        structure = reading.render_category(self.config, self.problems, "構文把握")
        other = reading.render_category(self.config, self.problems, "比較")
        self.assertIn('id="structure-mini-practice"', structure)
        self.assertIn("That the library closed early surprised the evening class.", structure)
        self.assertIn("The seats reserved for visitors were still empty.", structure)
        self.assertNotIn('id="structure-mini-practice"', other)

    def test_counterfactual_quiz_does_not_assert_a_present_outcome(self):
        problem = next(p for p in self.problems if p["id"] == 88)
        page = reading.render_problem(self.config, self.problems, self.problems.index(problem))
        self.assertEqual(problem["choices"][problem["answer_index"]],
                         "もし1世紀前なら、そのエッセイが騒ぎを起こしただろう")
        self.assertIn("もし1世紀前なら", page)
        self.assertNotIn("現代ではスキャンダルになっていない", page)

    def test_category_navigation_skips_unrelated_questions(self):
        first = dict(self.problems[0])
        unrelated = dict(self.problems[1], category="比較")
        following = dict(self.problems[2], category=first["category"])
        html = reading._category_continuation([first, unrelated, following], 0)
        self.assertIn(f'href="/reading/{following["id"]}/"', html)
        self.assertNotIn(f'href="/reading/{unrelated["id"]}/"', html)
        self.assertNotIn("data-category-next", reading._category_continuation([first], 0))


class ReadingCategoryPracticeTest(unittest.TestCase):
    def test_public_category_examples_render_and_link_to_structure(self):
        from lib import config
        bank = (ROOT / "data/reading_problems.jsonl").read_text()
        problems = [json.loads(line) for line in bank.splitlines() if line.strip()]
        cfg = json.loads((ROOT / "site_config.json").read_text())
        cfg["build_version"] = "test"
        for category in ("関係詞・挿入", "分詞構文", "仮定法・助動詞", "否定"):
            with self.subTest(category=category):
                self.assertIn(category, config.CATEGORY_SLUGS)
                html = reading.render_category(cfg, problems, category)
                self.assertIn('href="/reading/category/structure/"', html)
                self.assertGreaterEqual(html.count('<details>'), 2)


if __name__ == "__main__":
    unittest.main()
