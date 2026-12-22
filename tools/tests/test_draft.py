"""The drafting routine, tested with a stand-in for the model."""
import json
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))

import draft  # noqa: E402


def signal(i, cls="trade_press", **kw):
    return {"id": i, "title": f"Story {i}", "url": f"https://example.org/{i}", "source": "Outlet",
            "source_class": cls, "summary": "Something happened.", "also_covered_by": [],
            "sweep_score": 7, **kw}


DATA = {"swept": "2026-12-21", "signals": [signal("S-1", "competitor"), signal("S-2"), signal("S-3")]}
CHOICE = json.dumps({"pick": "S-3", "why": "w", "angle": "a", "question": "q?"})


def scripted(*answers):
    """A model that gives these answers in order, and remembers what it was asked."""
    left = list(answers)

    def ask(system, user, schema=None):
        ask.calls.append((user, schema))
        return left.pop(0)
    ask.calls = []
    return ask


class TestDraft(unittest.TestCase):
    def test_a_clean_draft_needs_no_second_pass(self):
        ask = scripted(CHOICE, "The light came on. Who owns it?")
        r = draft.run(ask, DATA, "notes")
        self.assertEqual(r["story"]["id"], "S-3")
        self.assertEqual((r["stopped"], r["left"]), ([], []))
        self.assertEqual(len(ask.calls), 2)

    def test_the_gate_reads_the_draft_and_the_model_gets_one_fix(self):
        ask = scripted(CHOICE, "Most fleets save 40%.", "Fleets differ.")
        r = draft.run(ask, DATA, "notes")
        self.assertEqual([f["kind"] for f in r["stopped"]], ["vague-most", "percentage"])
        self.assertIn('"40%"', ask.calls[2][0])
        self.assertEqual(r["left"], [])
        self.assertIn("Fleets differ.", draft.render(r, "m"))

    def test_a_draft_that_is_still_wrong_says_it_is_blocked(self):
        r = draft.run(scripted(CHOICE, "Save 40%.", "Save 40%."), DATA, "notes")
        self.assertIn("**Still blocked.**", draft.render(r, "m"))

    def test_competitor_stories_are_never_offered(self):
        ask = scripted(CHOICE, "Fine.")
        draft.run(ask, DATA, "notes")
        self.assertEqual(ask.calls[0][1]["properties"]["pick"]["enum"], ["S-2", "S-3"])

    def test_a_trade_story_about_a_competitor_is_not_offered_either(self):
        """The first real draft picked a rival's product launch from the trade press."""
        launch = signal(1, title="Lytx launches AI suite for custom video detections")
        self.assertEqual([s["id"] for s in draft.shortlist([launch, signal(2)])], [signal(2)["id"]])

    def test_every_draft_says_nobody_approved_it(self):
        r = draft.run(scripted(CHOICE, "Fine."), DATA, "notes")
        self.assertIn("Not approved. Nobody has read this yet.", draft.render(r, "m"))

    def test_the_notes_come_from_the_memory_folder(self):
        notes = draft.memory_notes()
        self.assertIn("The three rules", notes)
        self.assertIn("The driver rule", notes)


if __name__ == "__main__":
    unittest.main(verbosity=2)
