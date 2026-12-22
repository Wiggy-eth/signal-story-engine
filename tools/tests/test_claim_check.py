"""Tests for the claim gate. The important ones are the FAILING cases: a gate
that cannot be made to fail is not a gate."""
import json
import os
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import claim_check as cc  # noqa: E402


def write(body: str) -> str:
    fh = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8")
    fh.write(body)
    fh.close()
    return fh.name


def kinds(path):
    return sorted(f["kind"] for f in cc.check_file(path))


class TestFailsWhenItShould(unittest.TestCase):
    def test_unsourced_percentage_fails(self):
        p = write("---\nstatus: clear-to-publish\nclaims: none\n---\n\nCameras cut collisions 40%.\n")
        self.assertIn("percentage", kinds(p))

    def test_unsourced_currency_fails(self):
        p = write("---\nclaims: none\n---\n\nA tow runs $1,840 before anyone picks up a wrench.\n")
        self.assertIn("currency", kinds(p))

    def test_unsourced_large_count_fails(self):
        p = write("---\nclaims: none\n---\n\nWe looked at 1,207 events.\n")
        self.assertIn("count", kinds(p))

    def test_multiplier_fails(self):
        p = write("---\nclaims: none\n---\n\nThe spread was 11x.\n")
        self.assertIn("multiple", kinds(p))

    def test_missing_front_matter_fails(self):
        p = write("Just a body with 40% in it.\n")
        self.assertIn("no-front-matter", kinds(p))

    def test_silence_about_claims_fails_even_with_no_numbers(self):
        """An asset that simply omits the question must not pass."""
        p = write("---\nstatus: clear-to-publish\n---\n\nNo numbers here at all.\n")
        self.assertEqual(kinds(p), ["no-claim-declaration"])

    def test_claim_inside_a_blockquote_still_counts(self):
        p = write("---\nclaims: none\n---\n\n> They told us it cut costs 30%.\n")
        self.assertIn("percentage", kinds(p))


    def test_a_claim_without_a_number_still_needs_a_source(self):
        """The line that got through for three weeks, because it has no digits."""
        p = write("---\nclaims: none\n---\n\nMost of the footage turns out to show your driver was in the right.\n")
        self.assertEqual(kinds(p), ["vague-most"])

    def test_an_excuse_is_not_a_source(self):
        p = write("---\nclaims:\n  - text: \"most of the footage clears the driver\"\n    class: S\n"
                  "    handling: Stated as a pattern, not a figure.\n---\n\nMost of the footage clears the driver.\n")
        self.assertEqual(kinds(p), ["claim-without-source", "vague-most"])

    def test_source_none_is_not_a_source(self):
        p = write("---\nclaims:\n  - text: \"61% of codes\"\n    class: A\n    source: NONE — needs D-01\n---\n\n61% of codes.\n")
        self.assertEqual(kinds(p), ["claim-without-source", "percentage"])

    def test_a_word_count_cannot_vouch_for_a_claim(self):
        p = write("---\nword_count: 171\nclaims: none\n---\n\nWe asked 171 fleets.\n")
        self.assertEqual(kinds(p), ["count"])

    def test_up_to_fails_even_with_a_source(self):
        p = write("---\nclaims:\n  - text: \"up to $6,000 per new vehicle\"\n    class: C\n    source: EPA\n---\n\n"
                  "Save up to $6,000 a truck.\n")
        self.assertEqual(kinds(p), ["up-to"])


class TestPassesWhenItShould(unittest.TestCase):
    def test_number_backed_by_claim_table_passes(self):
        p = write(
            "---\nstatus: clear-to-publish\nclaims:\n"
            "  - text: \"61% of codes were cleared without repair\"\n"
            "    class: A\n    source: q_clear_noop_1026\n---\n\n"
            "61% of the fault codes had been cleared.\n")
        self.assertEqual(kinds(p), [])

    def test_comma_and_currency_forms_normalise_to_the_same_number(self):
        p = write("---\nclaims:\n  - text: \"median 1840 dollars\"\n    class: C\n    source: ATRI 2024, Table 7\n---\n\nA tow runs $1,840.\n")
        self.assertEqual(kinds(p), [])

    def test_en_dash_range_in_table_covers_a_single_figure_in_body(self):
        p = write("---\nclaims:\n  - text: \"20–40% fewer collisions, a vendor figure\"\n    class: S\n    source: vendor page, opened 2026-12-22\n---\n\n"
                  "Somebody quoted 40% at me.\n")
        self.assertEqual(kinds(p), [])

    def test_years_are_not_claims(self):
        p = write("---\nclaims: none\n---\n\nThe 2024 edition and the 2026 update.\n")
        self.assertEqual(kinds(p), [])

    def test_numbers_in_code_fences_are_skipped(self):
        p = write("---\nclaims: none\n---\n\n```\nquery returned 4,912 rows\n```\n")
        self.assertEqual(kinds(p), [])

    def test_explicit_ignore_marker_with_reason(self):
        p = write("---\nclaims: none\n---\n\n"
                  "Trimmed from 104 words. <!-- claim-check: ignore word count, not a world claim -->\n")
        self.assertEqual(kinds(p), [])

    def test_blocked_asset_is_exempt_but_still_reported(self):
        p = write("---\nstatus: BLOCKED AT GATE\n---\n\nNEEDS D-01: share of alerts actioned, 90%.\n")
        found = cc.check_file(p)
        self.assertTrue(found, "a blocked asset's numbers are still listed")
        self.assertTrue(all(f["blocked_asset"] for f in found), "and all marked as held")

    def test_template_is_exempt(self):
        p = write("---\nstatus: template — no customer attached\n---\n\nBaseline 19 tows, 7 after.\n")
        found = cc.check_file(p)
        self.assertTrue(all(f["blocked_asset"] for f in found))


class TestSharedRules(unittest.TestCase):
    def test_same_answers_as_the_browser_version(self):
        """gate/gate.test.js runs these same examples through the page's copy."""
        with open(os.path.join(HERE, "..", "..", "gate", "cases.json"), encoding="utf-8") as fh:
            for case in json.load(fh):
                with self.subTest(case["text"]):
                    self.assertEqual([f["kind"] for f in cc.scan(case["text"])], case["expect"])

    def test_folded_and_quoted_claim_entries_are_read(self):
        front = 'claims:\n  - text: "a, b"\n    class: S\n    source: >\n      ATRI,\n      2023\n  - text: c\nstatus: x\n'
        self.assertEqual(cc.claim_entries(front),
                         [{"text": "a, b", "class": "S", "source": "ATRI, 2023"}, {"text": "c"}])


class TestHelpers(unittest.TestCase):
    def test_normalise(self):
        self.assertEqual(cc.normalise("$1,840"), "1840")
        self.assertEqual(cc.normalise("61%"), "61")
        self.assertEqual(cc.normalise("11x"), "11")

    def test_numbers_extracts_from_front_matter(self):
        self.assertEqual(cc.numbers("n=1,207 over 90 days"), {"1207", "90"})

    def test_front_matter_split_reports_line_offset(self):
        front, body, off = cc.split_front_matter("---\na: 1\nb: 2\n---\nbody\n")
        self.assertEqual(front.strip().splitlines(), ["a: 1", "b: 2"])
        self.assertEqual(body.strip(), "body")
        self.assertEqual(off, 4)


class TestTheRealAssets(unittest.TestCase):
    """The repository's own outputs/ must stay green, which is what CI enforces."""

    def test_shipped_assets_pass(self):
        outputs = os.path.join(os.path.dirname(HERE), "..", "outputs")
        bad = []
        for dirpath, _, names in os.walk(outputs):
            for n in sorted(names):
                if not n.endswith(".md"):
                    continue
                for f in cc.check_file(os.path.join(dirpath, n)):
                    if not f.get("blocked_asset"):
                        bad.append(f"{f['file']}:{f['line']} {f['kind']} {f.get('token','')}")
        self.assertEqual(bad, [], "unaccounted numbers in shipped assets:\n" + "\n".join(bad))


if __name__ == "__main__":
    unittest.main(verbosity=2)
