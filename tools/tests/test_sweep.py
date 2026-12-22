"""Offline tests. No network: feeds are fixtures injected through the fetcher.

What these cover: parsing both feed formats, the window filter, near-duplicate
collapse across sources, the mechanical score, and that the renderer refuses to
invent council scores. What they cannot cover: whether the live feed URLs in
feeds.json are correct — that is proven or disproven by the first scheduled run,
which is visible in the Actions tab.
"""
import datetime as dt
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import signal_sweep as ss  # noqa: E402

NOW = dt.datetime(2026, 12, 3, 12, 0, tzinfo=dt.timezone.utc)


def fx(name):
    with open(os.path.join(HERE, "fixtures", name), "rb") as fh:
        return fh.read()


CFG = {
    "window_days": 10,
    "surface_threshold": 5,
    "feeds": [
        {"name": "Fixture regulator", "url": "regulator", "source_class": "regulator"},
        {"name": "Fixture competitor", "url": "competitor", "source_class": "competitor"},
    ],
    "pain_lexicon": {
        "alert_fatigue": ["alert", "notification", "ignored", "adoption", "dashboard"],
        "driver_conversation": ["camera", "privacy", "consent", "driver"],
        "downtime": ["out-of-service", "inspection", "brake"],
    },
    "topic_lexicon": {
        "regulatory_dated": ["blitz", "enforcement", "rule", "comment period"],
    },
}


def fake_fetch(url):
    body = {"regulator": fx("sample_feed.xml"), "competitor": fx("sample_atom.xml")}.get(url)
    return ss.Fetched(body) if body else ss.Fetched(None, "HTTP 404")


def dead(reason="HTTP 403"):
    return lambda url: ss.Fetched(None, reason)


def serves(blob):
    return lambda url: ss.Fetched(blob)


class TestParsing(unittest.TestCase):
    def test_rss(self):
        items = ss.parse_feed(fx("sample_feed.xml"))
        self.assertEqual(len(items), 3)
        self.assertEqual(items[0]["title"], "CVSA announces 2027 International Roadcheck dates")
        self.assertEqual(items[0]["url"], "https://example.org/roadcheck-2027")
        self.assertNotIn("<p>", items[0]["summary"])
        self.assertIn("inspection blitz", items[0]["summary"])

    def test_atom(self):
        items = ss.parse_feed(fx("sample_atom.xml"))
        self.assertEqual(len(items), 2)
        self.assertEqual(items[0]["url"], "https://competitor.example/roadcheck")

    def test_a_body_that_is_not_xml_is_not_an_empty_feed(self):
        # It used to return [], which the digest then counted as a live tap
        # that simply had nothing to say. An HTML error page is a dead tap.
        self.assertIsNone(ss.parse_feed(b"<not xml"))
        self.assertIsNone(ss.parse_feed(b"<!DOCTYPE html><html><body>403</body></html>"))

    def test_dates(self):
        self.assertEqual(ss.parse_date("Mon, 01 Dec 2026 09:00:00 +0000").year, 2026)
        self.assertEqual(ss.parse_date("2026-12-02T08:00:00Z").month, 12)
        self.assertIsNone(ss.parse_date("not a date"))
        self.assertIsNone(ss.parse_date(""))


class TestSweep(unittest.TestCase):
    def setUp(self):
        self.md, self.signals, self.broken = ss.run(CFG, NOW, fetcher=fake_fetch)
        self.by_id = {s["title"]: s for s in self.signals}

    def test_window_filters_old_items(self):
        self.assertNotIn("Old item well outside the window", self.by_id)

    def test_near_duplicate_collapses_across_sources(self):
        roadcheck = [s for s in self.signals if "Roadcheck" in s["title"]]
        self.assertEqual(len(roadcheck), 1, "same story from two feeds should be one signal")
        self.assertEqual(roadcheck[0]["dupe_count"], 2)
        self.assertIn("Fixture competitor", roadcheck[0]["also_in"])

    def test_dedupe_keeps_the_primary_source_as_canonical(self):
        roadcheck = [s for s in self.signals if "Roadcheck" in s["title"]][0]
        self.assertEqual(roadcheck["source_class"], "regulator")
        self.assertEqual(roadcheck["url"], "https://example.org/roadcheck-2027")

    def test_score_components_are_bounded_and_sum(self):
        for s in self.signals:
            self.assertLessEqual(s["s_recency"], 3)
            self.assertLessEqual(s["s_pain"], 3)
            self.assertLessEqual(s["s_repetition"], 3)
            self.assertLessEqual(s["s_source"], 3)
            self.assertEqual(s["sweep_score"],
                             s["s_recency"] + s["s_source"] + s["s_pain"] + s["s_repetition"])
            self.assertLessEqual(s["sweep_score"], 12)

    def test_regulator_outscores_competitor_on_source(self):
        reg = [s for s in self.signals if s["source_class"] == "regulator"]
        comp = [s for s in self.signals if s["source_class"] == "competitor"]
        self.assertTrue(reg and comp)
        self.assertGreater(reg[0]["s_source"], comp[0]["s_source"])

    def test_pain_lexicon_matches(self):
        privacy = self.by_id["Agency opens comment period on in-cab camera privacy rule"]
        self.assertIn("driver_conversation", privacy["pains"])

    def test_competitor_signal_is_labelled_in_output(self):
        self.assertIn("never a source for our own claims", self.md)

    def test_renderer_leaves_council_scores_blank(self):
        self.assertIn("proof __", self.md)
        self.assertNotIn("/35", self.md.split("Council score")[0][-200:])

    def test_dead_feed_is_reported_not_substituted(self):
        md, signals, broken = ss.run(CFG, NOW, fetcher=dead())
        self.assertEqual(len(signals), 0)
        self.assertEqual(sorted(broken),
                         ["Fixture competitor (HTTP 403)", "Fixture regulator (HTTP 403)"])
        self.assertIn("did not answer with a feed", md)
        self.assertIn("Logged, not", md)

    def test_a_dead_tap_is_named_with_its_reason(self):
        # The first live run printed nine failures and zero feed names.
        _, _, broken = ss.run(CFG, NOW, fetcher=dead("HTTP 404"))
        for entry in broken:
            self.assertIn("HTTP 404", entry)
            self.assertTrue(entry.split(" (")[0] in ("Fixture regulator", "Fixture competitor"),
                            f"every dead tap must name itself, got {entry!r}")

    def test_a_feed_that_answers_with_html_counts_as_dead(self):
        md, signals, broken = ss.run(CFG, NOW, fetcher=serves(b"<!DOCTYPE html><h1>Forbidden</h1>"))
        self.assertEqual(len(signals), 0)
        self.assertEqual(len(broken), 2)
        for entry in broken:
            self.assertIn("not a feed", entry)
        self.assertIn("did not answer with a feed", md)

    def test_the_source_table_marks_the_dead_ones(self):
        md, _, _ = ss.run(CFG, NOW, fetcher=dead("HTTP 500"))
        self.assertIn("(HTTP 500)", md)

    def test_empty_run_says_so_rather_than_looking_successful(self):
        md, _, _ = ss.run(CFG, NOW, fetcher=dead())
        self.assertIn("legitimate outcome", md)


class TestWholeWords(unittest.TestCase):
    """Two real misses from the 2026-12-21 digest."""

    def hits(self, text, words):
        return bool(ss.lexicon_hits(text, {"x": words}))

    def test_a_word_inside_another_word_does_not_count(self):
        self.assertFalse(self.hits("moving toward autonomy in Detroit", ["tow", "roi"]))
        self.assertFalse(self.hits("The default setting", ["def"]))

    def test_whole_words_and_plurals_count(self):
        self.assertTrue(self.hits("Two tows and a repair", ["tow"]))
        self.assertTrue(self.hits("Camera inspections are up", ["inspection"]))

    def test_a_star_matches_the_start_of_a_word(self):
        self.assertTrue(self.hits("EPA ends DEF derates", ["derate*"]))
        self.assertTrue(self.hits("the driver was exonerated", ["exonerat*"]))

    def test_the_rail_merger_is_not_a_driver_story(self):
        with open(os.path.join(HERE, "..", "feeds.json")) as fh:
            lex = json.load(fh)["pain_lexicon"]
        self.assertEqual(ss.lexicon_hits(
            "Support statements withdrawn in Union Pacific-Norfolk Southern merger", lex), [])


class TestCoverage(unittest.TestCase):
    def rows(self, *pairs):
        rows = [{"title": t, "source": s, "also_in": [], "_tokens": ss.tokens(t)} for t, s in pairs]
        ss.mark_coverage(rows)
        return [r["also_covered_by"] for r in rows]

    def test_one_event_under_different_headlines_is_noticed(self):
        got = self.rows(
            ("EPA finalizes truck emissions rules for 2027, ends DEF derates", "CCJ Digital"),
            ("Final EPA 2027 Diesel Emissions Rule Sticks Closely to July Proposal", "Heavy Duty Trucking"),
            ("Emerging Leader Addie Stout: Putting the Dispatch Puzzle Together", "Heavy Duty Trucking"))
        self.assertEqual(got, [["Heavy Duty Trucking"], ["CCJ Digital"], []])

    def test_one_outlet_repeating_itself_is_not_evidence(self):
        got = self.rows(("UniUni suspends parcel deliveries", "FreightWaves"),
                        ("UniUni parcel shutdown strands Christmas", "FreightWaves"))
        self.assertEqual(got, [[], []])


class TestJaccard(unittest.TestCase):
    def test_identical(self):
        self.assertEqual(ss.jaccard({"a", "b"}, {"a", "b"}), 1.0)

    def test_disjoint(self):
        self.assertEqual(ss.jaccard({"a"}, {"b"}), 0.0)

    def test_empty_is_zero_not_an_error(self):
        self.assertEqual(ss.jaccard(set(), {"a"}), 0.0)

    def test_stopwords_dropped(self):
        self.assertNotIn("the", ss.tokens("The brake inspection"))
        self.assertIn("brake", ss.tokens("The brake inspection"))


class TestRealConfigIsWellFormed(unittest.TestCase):
    """Does not fetch. Checks the shipped config can't silently be nonsense."""

    def setUp(self):
        with open(os.path.join(os.path.dirname(HERE), "feeds.json")) as fh:
            self.cfg = json.load(fh)

    def test_every_feed_has_a_known_source_class(self):
        for f in self.cfg["feeds"]:
            self.assertIn(f["source_class"], ss.SOURCE_WEIGHT,
                          f"{f['name']} has an unweighted source_class")

    def test_every_feed_url_is_https(self):
        for f in self.cfg["feeds"]:
            self.assertTrue(f["url"].startswith("https://"), f["name"])

    def test_no_duplicate_feeds(self):
        urls = [f["url"] for f in self.cfg["feeds"]]
        self.assertEqual(len(urls), len(set(urls)))

    def test_blocked_taps_say_why_and_when(self):
        for b in self.cfg.get("blocked", []):
            self.assertTrue(b.get("reason"), f"{b['name']} is shut but does not say why")
            self.assertRegex(b.get("last_probed", ""), r"^\d{4}-\d{2}-\d{2}$",
                             f"{b['name']} must record when it was last probed")

    def test_a_blocked_tap_is_not_also_live(self):
        live = {f["name"] for f in self.cfg["feeds"]}
        for b in self.cfg.get("blocked", []):
            self.assertNotIn(b["name"], live)

    def test_still_enough_live_taps_to_be_worth_running(self):
        classes = {f["source_class"] for f in self.cfg["feeds"]}
        self.assertGreaterEqual(len(self.cfg["feeds"]), 8)
        self.assertIn("regulator", classes, "losing every regulator makes this a press reader")

    def test_lexicons_are_lowercase(self):
        for lex in (self.cfg["pain_lexicon"], self.cfg["topic_lexicon"]):
            for words in lex.values():
                for w in words:
                    self.assertEqual(w, w.lower(), f"{w!r} must be lowercase to match")


if __name__ == "__main__":
    unittest.main(verbosity=2)
