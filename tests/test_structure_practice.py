"""Checks for original sentence-structure practice."""
import sys
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "site"))
from lib import structure_practice


class QuizParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.answers = []
        self.choices = []

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "data-quiz" in attrs:
            self.answers.append(int(attrs["data-answer"]))
            self.choices.append([])
        if tag == "button" and attrs.get("class") == "choice":
            self.choices[-1].append(int(attrs["data-index"]))


class StructurePracticeTest(unittest.TestCase):
    def test_all_questions_have_a_selectable_answer_and_explanation(self):
        html = structure_practice.render()
        parser = QuizParser()
        parser.feed(html)
        self.assertEqual(len(parser.answers), len(structure_practice.CASES))
        self.assertGreaterEqual(len(parser.answers), 4)
        for case, answer, choices in zip(structure_practice.CASES, parser.answers, parser.choices):
            self.assertEqual(choices, list(range(len(case[2]))))
            self.assertIn(answer, choices)
            self.assertEqual(answer, case[3])
            self.assertIn(case[4], html)

    def test_examples_are_distinct_and_include_transfer(self):
        sentences = [case[0] for case in structure_practice.CASES]
        self.assertEqual(len(sentences), len(set(sentences)))
        self.assertIn("notes", sentences[-1])
        self.assertIn("did publish", structure_practice.render())


if __name__ == "__main__":
    unittest.main()
