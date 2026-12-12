"""Offline regression coverage for the general-English training experiment."""
import copy
import random
import sys
import unittest
from collections import Counter
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit, urlunsplit

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import auto_post as ap
import format_training_post as ftp
from format_referral import build_referral
import format_referral as referral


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
            parts = urlsplit(next(line for line in referral.splitlines() if line.startswith("http")))
            self.assertEqual(parts.path, "/training/idioms/")
            self.assertEqual(parts.fragment, f"w{cur['meta']['first_id']}")
            self.assertEqual(parse_qs(parts.query)["utm_content"], [f"{expected}-w{cur['meta']['first_id']}"])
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
        parts = urlsplit(next(line for line in result.splitlines() if line.startswith("http")))
        self.assertEqual(parts.path, "/training/idioms/")
        self.assertEqual(parts.fragment, "w1")
        self.assertEqual(parse_qs(parts.query)["utm_content"], ["legacy-w1"])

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


class ReferralAttributionTests(unittest.TestCase):
    def cases(self):
        common = {"first_id": 7, "total": 100, "words": ["a", "b"]}
        return [
            ("training", dict(common, slug="idioms", format_variant="quiz",
                 quiz_answer={"word": "a", "meaning": "意味"}), "training_idioms", "quiz-w7", "w7"),
            ("training", dict(common, slug="idioms", format_variant="hook"), "training_idioms", "hook-w7", "w7"),
            ("training", dict(common, slug="idioms", format_variant="control"), "training_idioms", "control-w7", "w7"),
            ("vocab", dict(common, set="uscpa"), "vocab_uscpa", "legacy-w7", "w7"),
            ("reading", {"id": 17, "total": 100}, "reading_reading", "legacy-17", ""),
        ]

    def test_cohorts_and_original_text(self):
        for kind, meta, campaign, content, fragment in self.cases():
            with self.subTest(kind=kind, content=content):
                random.seed(47)
                original = referral._build_referral(kind, meta)
                random.seed(47)
                result = referral.build_referral(kind, meta)
                url = next(line for line in result.splitlines() if line.startswith(referral.PAGES_BASE))
                parts = urlsplit(url)
                self.assertEqual(parts.fragment, fragment)
                self.assertEqual(parse_qs(parts.query), {
                    "utm_source": ["threads"], "utm_medium": ["social"],
                    "utm_campaign": ["kokeniwa_en_" + campaign],
                    "utm_content": [content],
                })
                self.assertEqual(result.replace(url, urlunsplit(
                    (parts.scheme, parts.netloc, parts.path, "", parts.fragment)), 1), original)
                self.assertLessEqual(len(result), 500)

    def test_length_fallback_preserves_answer_and_destination(self):
        kind, meta, *_ = self.cases()[0]
        short = referral._build_referral(kind, meta)
        original = short + "x" * (500 - len(short))
        with patch.object(referral, "_build_referral", return_value=original):
            self.assertEqual(referral.build_referral(kind, meta), original)



class ReferralDeliveryReceiptTest(unittest.TestCase):
    def test_receipt_tracks_actual_sent_url_and_survives_next_post(self):
        import auto_post as ap
        from format_referral import build_referral, referral_receipt, append_referral_receipt
        from unittest.mock import patch
        meta = {"slug":"idioms","first_id":7,"total":100,"words":["test"],"format_variant":"hook"}
        last = {"kind":"training","meta":meta,"root_id":"root","replied":False}
        account = {"last_post":last,"token":"not-in-receipt","user_id":"test"}
        with patch.object(ap, "DRY_RUN", False), patch.object(ap.tc, "post_text", return_value="reply") as post:
            self.assertTrue(ap.do_referral("test", account))
            actual = post.call_args.args[2]
        receipt = account["referral_receipts"][0]
        self.assertEqual(receipt["status"], "published")
        self.assertEqual(receipt["campaign"], "kokeniwa_en_training_idioms")
        self.assertEqual(receipt["content"], "hook-w7")
        self.assertEqual(receipt["root_id"], "root")
        self.assertEqual(receipt["reply_id"], "reply")
        self.assertNotIn("not-in-receipt", str(receipt))
        self.assertEqual(receipt, referral_receipt(actual,last,"published",receipt["observed_at"],"reply"))
        account["last_post"] = {"root_id":"next"}
        self.assertEqual(account["referral_receipts"][0],receipt)
        failed = referral_receipt(actual,last,"failed","date")
        self.assertFalse(failed["attributed"])
        self.assertIsNone(failed["campaign"])
        self.assertIsNone(referral_receipt("https://example.com/",last,"published","date","other")["content"])
        for i in range(130):
            append_referral_receipt(account, dict(receipt,root_id=str(i)))
        self.assertEqual(len(account["referral_receipts"]),120)
        append_referral_receipt(account,dict(receipt,root_id="129"))
        self.assertEqual(len(account["referral_receipts"]),120)

    def test_dry_run_does_not_add_receipt(self):
        import auto_post as ap
        from unittest.mock import patch
        account = {"last_post":{"kind":"training","meta":{"slug":"idioms","first_id":7,"total":100,"words":["test"],"format_variant":"hook"},"root_id":"root","replied":False}}
        with patch.object(ap,"DRY_RUN",True), patch.object(ap.tc,"post_text") as post:
            self.assertFalse(ap.do_referral("test",account))
            post.assert_not_called()
        self.assertNotIn("referral_receipts",account)


class ThreadsGa4ReportTest(unittest.TestCase):
    def test_exact_filters_and_format_aggregation(self):
        import fetch_seo as seo
        from unittest.mock import patch
        prefix = seo.THREADS_CAMPAIGN_PREFIX
        def row(content, count):
            return {"dimensionValues": [{"value": prefix + "category"}, {"value": content}],
                    "metricValues": [{"value": str(count)}]}
        with patch.object(seo, "post", return_value={"rowCount": 3, "rows": [
                row("hook-w7", 3), row("hook-w8", 2), row("legacy-w1", 4)]}) as post:
            result = seo.ga4_threads_report("token", "123", "2026-12-01", "2026-12-20")
        self.assertEqual(result["status"], "observed")
        self.assertEqual(result["start"], "2026-12-12")
        self.assertEqual({r["format"]: r["sessions"] for r in result["by_format"]},
                         {"hook": 5, "legacy": 4})
        payload = post.call_args.args[2]
        self.assertEqual(payload["dateRanges"][0]["startDate"], "2026-12-12")
        self.assertEqual([d["name"] for d in payload["dimensions"]],
                         ["sessionManualCampaignName", "sessionManualAdContent"])
        filters = {x["filter"]["fieldName"]: x["filter"]["stringFilter"]
                   for x in payload["dimensionFilter"]["andGroup"]["expressions"]}
        self.assertEqual(filters["sessionManualSource"]["value"], "threads")
        self.assertEqual(filters["sessionManualMedium"]["value"], "social")
        self.assertEqual(filters["sessionManualCampaignName"]["value"], prefix)
        self.assertEqual(filters["sessionManualCampaignName"]["matchType"], "BEGINS_WITH")

    def test_missing_and_partial_are_not_observed_zero(self):
        import fetch_seo as seo
        from unittest.mock import patch
        with patch.object(seo, "post") as post:
            result = seo.ga4_threads_report("t", "123", "2026-12-01", "2026-12-11")
            self.assertEqual(result["status"], "before_rollout")
            post.assert_not_called()
        with patch.object(seo, "post", return_value={"rowCount": 0}):
            result = seo.ga4_threads_report("t", "123", "2026-12-12", "2026-12-20")
            self.assertEqual(result["status"], "no_rows")
            self.assertEqual(result["by_format"], [])
        with patch.object(seo, "post", return_value={
                "rowCount": 2, "metadata": {"subjectToThresholding": True},
                "rows": [{"dimensionValues": [{"value": seo.THREADS_CAMPAIGN_PREFIX + "category"},
                                              {"value": "(other)"}],
                          "metricValues": [{"value": "3"}]}]}):
            result = seo.ga4_threads_report("t", "123", "2026-12-12", "2026-12-20")
            self.assertEqual(result["status"], "partial")
            self.assertEqual(set(result["limitations"]),
                             {"thresholding", "truncated", "unclassified_row"})
            self.assertEqual(result["by_format"], [])
        with patch.object(seo, "post", side_effect=SystemExit("API rejected")):
            self.assertEqual(seo.ga4_threads_report("t", "123", "2026-12-12",
                                                   "2026-12-20")["status"], "api_error")



class ThreadsBookClicksTest(unittest.TestCase):
    def test_book_clicks_only_and_aggregate_without_url_query(self):
        import fetch_seo as seo
        from unittest.mock import patch
        prefix = seo.THREADS_CAMPAIGN_PREFIX
        def row(url, content, count):
            return {"dimensionValues": [{"value": prefix+"reading"},
                                        {"value": content}, {"value": url}],
                    "metricValues": [{"value": str(count)}]}
        with patch.object(seo, "post", return_value={"rowCount": 4, "rows": [
                row("https://www.amazon.co.jp/dp/B012345678?tag=one", "hook-w1", 2),
                row("https://www.amazon.co.jp/dp/B012345678?tag=two", "hook-w2", 3),
                row("https://www.amazon.com/dp/B012345678", "quiz-w3", 1),
                row("https://www.amazon.com.evil.test/dp/B012345678", "hook-w1", 99)]}) as post:
            result = seo.ga4_threads_book_clicks("t", "123", "2026-12-12", "2026-12-20")
        self.assertEqual(result["status"], "partial")
        self.assertEqual([r["outbound_click_events"] for r in result["rows"]], [5, 1])
        self.assertNotIn("tag=", str(result))
        payload = post.call_args.args[2]
        self.assertEqual(payload["metrics"], [{"name": "eventCount"}])
        filters = {x["filter"]["fieldName"]: x["filter"]["stringFilter"]
                   for x in payload["dimensionFilter"]["andGroup"]["expressions"]}
        self.assertEqual(filters["eventName"]["value"], "click")
        self.assertEqual(filters["outbound"]["value"], "true")
        self.assertEqual(filters["sessionManualCampaignName"]["value"], prefix)
        self.assertEqual(filters["linkUrl"]["matchType"], "FULL_REGEXP")

    def test_manual_report_no_gsc_lag_or_zero_inference(self):
        import datetime as dt
        import fetch_seo as seo
        from unittest.mock import patch
        with patch.object(seo, "post", return_value={"rowCount": 0}) as post:
            result = seo.threads_only_report("t", "123", 7, dt.date(2026, 12, 13))
        self.assertEqual(result["period"]["end"], "2026-12-12")
        self.assertTrue(result["recent_data_provisional"])
        self.assertEqual(post.call_count, 2)
        self.assertEqual(result["threads_referral"]["status"], "no_rows")
        self.assertEqual(result["book_outbound_clicks"]["status"], "no_rows")
        with patch.object(seo, "post", side_effect=SystemExit("denied")):
            result = seo.ga4_threads_book_clicks("t", "123", "2026-12-12", "2026-12-20")
        self.assertEqual(result["status"], "api_error")


class AllContentCursorCommitTest(unittest.TestCase):
    def test_failed_nontraining_post_preserves_cursor_and_referral_receipt(self):
        for kind in ("uscpa", "legal", "reading"):
            with self.subTest(kind=kind):
                acc = {"content": kind, "cursor": 0, "user_id": "test-user",
                       "token": "fixture", "last_post": {"root_id": "previous", "replied": True},
                       "referral_receipts": [{"root_id": "previous", "status": "published"}]}
                before = copy.deepcopy(acc)
                expected = copy.deepcopy(acc)
                picked = ap.build_current(expected)
                with patch.object(ap, "DRY_RUN", False), patch.object(
                    ap.tc, "post_thread", side_effect=RuntimeError("offline failure")
                ):
                    with self.assertRaises(RuntimeError):
                        ap.post_account(kind, acc)
                self.assertEqual(acc, before)
                with patch.object(ap, "DRY_RUN", True), patch.object(ap.tc, "post_thread") as post:
                    ap.post_account(kind, acc)
                    post.assert_not_called()
                self.assertEqual(acc, before)
                ids = [f"posted-{i}" for i in range(len(picked["posts"]))]
                with patch.object(ap, "DRY_RUN", False), patch.object(
                    ap.tc, "post_thread", return_value=ids
                ) as post:
                    ap.post_account(kind, acc)
                    self.assertEqual(post.call_args.args[2], picked["posts"])
                self.assertEqual(acc["cursor"], expected["cursor"])
                self.assertEqual(acc["last_post"]["root_id"], ids[0])
                self.assertEqual(acc["last_post"]["tail_id"], ids[-1])
                self.assertFalse(acc["last_post"]["replied"])
                self.assertEqual(acc["referral_receipts"], before["referral_receipts"])


class ConfirmedPublicationCheckpointTests(unittest.TestCase):
    def run_case(self, failure=None, dry=False):
        import os
        from contextlib import ExitStack
        state = {"accounts": {"a": {"cursor": 0}, "b": {"cursor": 0}}}
        events = []

        def referral(name, acc):
            if not dry:
                acc["referral_receipts"] = [{"root_id": name, "status": "published"}]

        def post(name, acc):
            events.append(("post", name))
            if failure == "post" and name == "a":
                raise RuntimeError("root failed")
            if not dry:
                acc["cursor"] += 1
                acc["last_post"] = {"root_id": name}
            return {}

        def ig(name, acc, cur):
            events.append(("ig", name))
            if not dry:
                acc["instagram"] = {"last_error": "fixture"} if failure == "ig" and name == "a" else {"last_id": name}
            if failure == "ig" and name == "a":
                raise RuntimeError("ig failed")

        def save(s):
            events.append(("save", copy.deepcopy(s)))
            if failure == "save":
                raise RuntimeError("storage failed")

        with ExitStack() as stack:
            stack.enter_context(patch.dict(os.environ, {"ACCOUNTS": ""}))
            stack.enter_context(patch.object(ap, "DRY_RUN", dry))
            stack.enter_context(patch.object(ap.gist_state, "load_state", return_value=state))
            stack.enter_context(patch.object(ap.gist_state, "save_state", side_effect=save))
            stack.enter_context(patch.object(ap, "do_referral", side_effect=referral))
            stack.enter_context(patch.object(ap, "maybe_refresh", return_value=False))
            stack.enter_context(patch.object(ap, "post_account", side_effect=post))
            stack.enter_context(patch.object(ap, "post_instagram", side_effect=ig))
            if failure == "save":
                with self.assertRaisesRegex(RuntimeError, "storage failed"):
                    ap.main()
            elif failure:
                with self.assertRaises(SystemExit) as error:
                    ap.main()
                self.assertEqual(error.exception.code, 1)
            else:
                ap.main()
        return events

    def test_confirmed_threads_checkpoint_before_ig_and_next_account(self):
        events = self.run_case()
        self.assertEqual([e[0] for e in events], ["post", "save", "ig", "save"] * 2)
        self.assertEqual(events[1][1]["accounts"]["a"]["last_post"]["root_id"], "a")
        self.assertEqual(events[1][1]["accounts"]["b"]["cursor"], 0)
        self.assertEqual(events[3][1]["accounts"]["a"]["instagram"]["last_id"], "a")

    def test_save_failure_prevents_further_publication(self):
        events = self.run_case("save")
        self.assertEqual([e[0] for e in events], ["post", "save"])

    def test_referral_survives_root_failure_and_other_account_continues(self):
        events = self.run_case("post")
        self.assertEqual([e[0] for e in events], ["post", "save", "post", "save", "ig", "save"])
        self.assertEqual(events[1][1]["accounts"]["a"]["cursor"], 0)
        self.assertEqual(events[1][1]["accounts"]["a"]["referral_receipts"][0]["status"], "published")

    def test_ig_failure_preserves_threads_receipt(self):
        events = self.run_case("ig")
        self.assertEqual(events[1][1]["accounts"]["a"]["last_post"]["root_id"], "a")
        self.assertEqual(events[3][1]["accounts"]["a"]["instagram"]["last_error"], "fixture")
        self.assertEqual(events[4], ("post", "b"))

    def test_dry_run_never_writes(self):
        events = self.run_case(dry=True)
        self.assertNotIn("save", [e[0] for e in events])


class NextStudyLinkTests(unittest.TestCase):
    def test_specialty_cards_link_to_the_matching_existing_book(self):
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "site"))
        from lib import config
        from templates import vocab
        cfg = config.load_config()
        cfg["build_version"] = "offline-test"
        for key in ("uscpa", "legal"):
            with self.subTest(key=key):
                html = vocab.render_trainer(cfg, key, {})
                next_step = html.split('aria-label="次の学習"', 1)[1].split("</section>", 1)[0]
                self.assertIn(f'href="/books/#book-{key}"', next_step)
                self.assertIn("例文と和訳", next_step)
                self.assertGreater(html.index('aria-label="次の学習"'), html.index('id="vocab-app"'))
                self.assertNotIn("/kindle/", next_step)


if __name__ == "__main__":
    unittest.main()
