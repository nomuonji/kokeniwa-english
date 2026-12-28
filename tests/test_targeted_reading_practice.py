import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from lib import targeted_reading_practice as practice

class TargetedPracticeTest(unittest.TestCase):
    def test_examples_match_published_sentences(self):
        rows = [json.loads(line) for line in
                (ROOT / "data/reading_problems.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
        by_id = {row["id"]: row for row in rows}
        self.assertGreaterEqual(len(practice.CASES), 7)
        examples = set()
        for ident, (_, prompt, example, answer) in practice.CASES.items():
            with self.subTest(id=ident):
                self.assertTrue(prompt and example and answer)
                self.assertNotIn(example, examples)
                examples.add(example)
                html = practice.render(by_id[ident])
                self.assertIn("<details>", html)
                self.assertIn("<section", html)

    def test_changed_source_requires_review(self):
        ident = next(iter(practice.CASES))
        with self.assertRaises(ValueError):
            practice.render({"id": ident, "sentence_en": "A different sentence."})

if __name__ == "__main__":
    unittest.main()
