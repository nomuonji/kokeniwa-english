"""Protect public reading cues and the separation from book explanations."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from lib import reading_public_cues
from templates import reading


class PublicReadingCueTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.config = json.loads((ROOT / "site_config.json").read_text(encoding="utf-8"))
        cls.config["build_version"] = "test"
        cls.problems = [json.loads(line) for line in
                        (ROOT / "data/reading_problems.jsonl").read_text(encoding="utf-8").splitlines()
                        if line.strip()]

    def test_each_cue_points_to_its_own_sentence(self):
        by_id = {p["id"]: p for p in self.problems}
        self.assertEqual(len(by_id), len(self.problems))
        prompts = set()
        for ident, (focus, prompt) in reading_public_cues.CUES.items():
            with self.subTest(id=ident):
                self.assertIn(ident, by_id)
                self.assertIn(focus, by_id[ident]["sentence_en"])
                self.assertTrue(prompt.strip())
                self.assertNotIn(prompt, prompts)
                prompts.add(prompt)

    def test_public_page_keeps_book_explanation_private(self):
        for index, p in enumerate(self.problems):
            with self.subTest(id=p["id"]):
                source = dict(p, explanation_ja="BOOK_ONLY_SENTINEL")
                html = reading.render_problem(self.config, self.problems[:index] + [source] +
                                              self.problems[index + 1:], index)
                self.assertNotIn("BOOK_ONLY_SENTINEL", html)
                self.assertIn(p["translation_ja"], html)
                if p["id"] in reading_public_cues.CUES:
                    self.assertIn("考える手がかり", html)
                else:
                    self.assertNotIn("考える手がかり", html)

    def test_changed_sentence_requires_cue_review(self):
        ident = next(iter(reading_public_cues.CUES))
        with self.assertRaisesRegex(ValueError, "no longer matches"):
            reading_public_cues.render({"id": ident, "sentence_en": "A different sentence."})


if __name__ == "__main__":
    unittest.main()
