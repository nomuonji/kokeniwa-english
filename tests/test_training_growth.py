"""Offline regression coverage for the general-English training experiment."""
import copy
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import auto_post as ap
import format_training_post as ftp
from format_referral import build_referral


class TrainingGrowthTest(unittest.TestCase):
    def test_data_and_all_cursor_formats(self):
        words = ftp.load_words("idioms")
        self.assertEqual([r["id"] for r in words], list(range(1, 101)))
        self.assertEqual(len({r["word"].casefold().replace("’", "'") for r in words}), 100)
        for row in words:
            self.assertTrue(all(row[k].strip() for k in ("word", "meaning", "example", "example_ja")))
        for cursor in range(len(words)):
            rows = ftp.pick_chunk(words, cursor)
            self.assertEqual(len(rows), 6)
            for variant in ftp.IDIOM_VARIANTS:
                with self.subTest(cursor=cursor, variant=variant):
                    text = ftp.build_post("idioms", rows, variant)
                    self.assertLessEqual(len(text), 500)
                    self.assertTrue(text.endswith("#イディオム"))
                    for row in rows:
                        self.assertIn(row["word"], text)
                    if variant == "quiz":
                        self.assertIn(rows[0]["example"], text)
                        self.assertNotIn(f"・{rows[0]['word']} = {rows[0]['meaning']}", text)
                        self.assertIn("答えは次回", text)

    def test_legacy_rotation_preserves_next_category_and_custom_rotation(self):
        for old_index, cat in enumerate(ftp.LEGACY_ROTATION):
            acc = {"rotation": list(ftp.LEGACY_ROTATION), "rot_index": old_index,
                   "cursors": {"idioms": 24, "news": 12}}
            before = copy.deepcopy(acc)
            rotation, index = ftp.resolve_rotation(acc)
            self.assertEqual(rotation[index], cat)
            self.assertEqual(Counter(rotation),
                             {"idioms": 4, "phrasal": 2, "drama": 2, "news": 1, "eiken_pre1": 1})
            self.assertEqual(acc, before)
        custom = {"rotation": ["news", "idioms"], "rot_index": 1}
        self.assertEqual(ftp.resolve_rotation(custom), (["news", "idioms"], 1))

    def test_training_variants_and_referral_and_ig_payload(self):
        acc = {"content": "training", "rotation": ["idioms"], "cursors": {"idioms": 24}}
        for expected in ftp.IDIOM_VARIANTS:
            cur = ap.training_pick(acc)
            self.assertEqual(cur["meta"]["format_variant"], expected)
            self.assertEqual(len(cur["card_rows"]), 6)
            self.assertEqual(cur["ig_text"], ftp.build_post("idioms", cur["rows"]))
            referral = build_referral(cur["kind"], cur["meta"])
            self.assertIn(f"/training/idioms/#w{cur['meta']['first_id']}", referral)
            self.assertNotIn("/kindle/", referral)
            self.assertLessEqual(len(referral), 500)
            if expected == "quiz":
                self.assertIn(cur["rows"][0]["meaning"], referral)
                self.assertIn(cur["rows"][0]["example_ja"], referral)
        self.assertEqual(acc["cursors"]["idioms"], 42)
        self.assertEqual(acc["training_format_counts"]["idioms"], 3)

    def test_old_referral_meta_works(self):
        result = build_referral("training", {"slug": "idioms", "first_id": 1,
                                             "words": ["meet halfway"], "total": 25})
        self.assertIn("/training/idioms/#w1", result)

    def test_failed_post_does_not_advance_training_state(self):
        acc = {"content": "training", "user_id": "test", "token": "dummy",
               "rotation": list(ftp.LEGACY_ROTATION), "rot_index": 3,
               "cursors": {"idioms": 24}, "training_format_counts": {"idioms": 2}}
        before = copy.deepcopy(acc)
        with patch.object(ap, "DRY_RUN", False), patch.object(ap.tc, "post_thread", side_effect=RuntimeError("offline failure")):
            with self.assertRaises(RuntimeError):
                ap.post_account("training", acc)
        self.assertEqual(acc, before)
        with patch.object(ap, "DRY_RUN", False), patch.object(ap.tc, "post_thread", return_value=["test-id"]):
            ap.post_account("training", acc)
        self.assertEqual(acc["cursors"]["idioms"], 30)
        self.assertEqual(acc["training_format_counts"]["idioms"], 3)
        self.assertEqual(acc["last_post"]["meta"]["format_variant"], "quiz")

    def test_other_training_categories_unchanged(self):
        for cat in ftp.TRAINING:
            if cat == "idioms":
                continue
            rows = ftp.pick_chunk(ftp.load_words(cat), 0)
            self.assertEqual(ftp.build_post(cat, rows, "hook"), ftp.build_post(cat, rows))
            self.assertEqual(ftp.choose_variant({}, cat), "control")


if __name__ == "__main__":
    unittest.main()
