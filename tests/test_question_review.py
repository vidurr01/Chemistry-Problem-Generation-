"""The question review (core/pipeline/question_review.py): a flawed question goes back to the writer with the exact fix."""
import json
import os
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import models                                          # noqa: E402
from core.pipeline import qf_checks, question_review as QR       # noqa: E402
from tests import test_inorg_qfirst, test_org_qfirst             # noqa: E402

STEM = "P₄ with NaOH gives the P-containing product X. The shape of X is"
TRACE = [{"src": "X", "dst": "shape", "formula": "shape of PH3", "inputs": {}, "outputs": {"computed value": "pyramidal"}}]


def reply(*faults):
    return lambda *a, **k: {"faults": list(faults)}


class Review(unittest.TestCase):
    def test_a_fault_is_worded_with_its_fix(self):
        fault = {"fault": "ambiguous", "quote": "the P-containing product", "why": "PH3 and NaH2PO2 both contain P."}
        with mock.patch.object(models, "ask_json", reply(fault)):
            probs = QR.problems(STEM, TRACE)
        self.assertEqual(len(probs), 1)                          # the same fault from every read is said once
        self.assertIn("PH3 and NaH2PO2 both contain P.", probs[0])
        self.assertIn("exactly one reading", probs[0])

    def test_a_sound_question_passes(self):
        with mock.patch.object(models, "ask_json", reply()):
            self.assertEqual(QR.problems(STEM, TRACE), [])

    def test_an_invented_quote_is_dropped(self):
        with mock.patch.object(models, "ask_json", reply({"fault": "false_fact", "quote": "XeF9 is linear", "why": "?"})):
            self.assertEqual(QR.problems(STEM, TRACE), [])

    def test_every_reviewer_reads_twice_and_one_finding_is_enough(self):
        calls = []

        def ask(role, model, *a, **k):
            calls.append(model)
            hit = len(calls) == 4
            return {"faults": [{"fault": "false_fact", "quote": "pyramidal", "why": "late find"}] if hit else []}
        with mock.patch.object(models, "ask_json", ask):
            self.assertIn("late find", QR.problems(STEM, TRACE)[0])
        self.assertEqual(sorted(calls), sorted(models.QUESTION_REVIEWERS * 2))

    def test_reviewers_have_no_output_cap(self):
        """12 Mistral reviews were cut off at the cap on 2027-01-01 (the author: no cap)."""
        sent = []

        def create(**kw):
            sent.append(kw)
            msg = SimpleNamespace(content='{"faults": []}', reasoning=None, model_extra=None)
            return SimpleNamespace(choices=[SimpleNamespace(message=msg, finish_reason="stop")], usage=None)
        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
        with mock.patch.object(models, "_client", lambda where=None: client):
            self.assertEqual(QR.problems(STEM, TRACE), [])
        self.assertEqual([("max_tokens" in kw, kw.get("timeout")) for kw in sent], [(False, models.UNCAPPED_TIMEOUT)] * 4)

    def test_a_cut_off_review_never_passes(self):
        cut = SimpleNamespace(content='{"facts": [], "needed": [], "faults": [', reasoning=None, model_extra=None)
        resp = SimpleNamespace(choices=[SimpleNamespace(message=cut, finish_reason="length")], usage=None, model="m")
        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=lambda **kw: resp)))
        with mock.patch.object(models, "_client", lambda where=None: client), \
                mock.patch("core.llm._log_unparseable"), mock.patch("builtins.print"):
            self.assertIn("not reviewed", QR.problems(STEM, TRACE)[0])

    def test_an_unread_question_never_passes(self):
        for bad in (mock.Mock(side_effect=RuntimeError("down")), lambda *a, **k: {"facts": []}):
            with mock.patch.object(models, "ask_json", bad):
                self.assertIn("not reviewed", QR.problems(STEM, TRACE)[0])

    def test_one_lesson_per_flaw_shown_only_with_its_species(self):
        p4 = ['ambiguous at "the P-containing product X": PH3 and NaH2PO2 both contain P. Fix: reword it',
              'ambiguous at "give X": Both PH3 and NaH2PO2 form, so X is not identified. Fix: reword it']
        with tempfile.TemporaryDirectory() as d, mock.patch.object(QR, "LESSONS_PATH", os.path.join(d, "l.json")):
            self.assertEqual(QR.lessons_block("inorganic", ["P4"]), "")
            QR.remember("inorganic", p4 + ["not reviewed by m: down"], ["P4", "PH3"])
            QR.remember("inorganic", p4[1:], ["P4", "PH3"])                      # the same flaw in another draft
            self.assertEqual([x["text"] for x in QR.lessons("inorganic")],
                             ["ambiguous: PH3 and NaH2PO2 both contain P."])
            self.assertIn("P4 -> PH3: ambiguous: PH3 and", QR.lessons_block("inorganic", ["PH3", "PH4I"]))
            self.assertEqual(QR.lessons_block("inorganic", ["CuO", "Cu"]), "")   # another chemistry
            self.assertEqual(QR.lessons_block("organic", ["P4"]), "")

    def test_approved_lessons_always_show_and_rejected_never_return(self):
        fault = ['false fact at "X is flat": X is not flat. Fix: do not use it']
        with tempfile.TemporaryDirectory() as d, mock.patch.object(QR, "LESSONS_PATH", os.path.join(d, "l.json")):
            with open(QR.LESSONS_PATH, "w", encoding="utf-8") as f:
                json.dump({"inorganic": [{"text": "general rule", "species": [], "status": "approved"},
                                         {"text": "false fact: wrong", "species": ["X"], "status": "rejected"}]}, f)
            QR.remember("inorganic", fault, ["X"])                               # rejected before: not saved again
            self.assertEqual(len(QR.lessons("inorganic")), 2)
            for i in range(QR.LESSONS_SHOWN + 5):                                # many newer lessons
                QR.remember("inorganic", fault, ["X", f"Y{i}"])
            block = QR.lessons_block("inorganic", ["X"])
            self.assertIn("general rule", block)
            self.assertNotIn("wrong", block)
            self.assertEqual(block.count("X is not flat"), QR.LESSONS_SHOWN)

    def test_the_starting_lessons_are_approved(self):
        self.assertEqual([x["status"] for x in QR.lessons("inorganic")][:8], ["approved"] * 8)

    def test_nearest_real_question(self):
        _id, text, _tokens = next(r for r in QR._load_real() if len(r[1]) > 200)
        self.assertEqual(QR.nearest_real(text)[0][1], text)
        self.assertEqual(QR.nearest_real("A short question about nothing in particular"), [])
        self.assertFalse([t for _i, t, _k in QR._load_real() if "[Reaction scheme]" in t])      # nothing to compare


class Rounding(unittest.TestCase):
    def test_a_small_difference_of_large_numbers_is_caught(self):
        self.assertEqual(qf_checks.rounding_problems("def solve():\n    return a * b", {"a": 2.0, "b": 3.0}, 6.0), [])
        probs = qf_checks.rounding_problems("def solve():\n    return a - b", {"a": 1.35, "b": 1.34}, 0.01)
        self.assertIn("rounded normally", probs[0])


class FixLoop(unittest.TestCase):
    """Flawed -> the writer is told what is wrong -> the new draft is reviewed again -> accepted."""

    def _run(self, case, subject, found):
        """The writer's prompts of a run whose reviews find these problems, one list per draft."""
        seen, reviews = [], iter(found)
        case.setUp()
        self.addCleanup(case.tearDown)

        def ask(role, model, system, user, **kw):
            if role == "generator" and "Write ONE JEE Advanced" in user:
                seen.append(user)
            return case.fake(role, model, system, user, **kw)
        with tempfile.TemporaryDirectory() as d, mock.patch.object(QR, "LESSONS_PATH", os.path.join(d, "l.json")), \
                mock.patch.object(models, "ask_json", ask), \
                mock.patch("core.pipeline.question_review.problems", lambda *a: next(reviews, [])), \
                mock.patch.object(sys, "argv", ["run_groundup_final.py", "--subject", subject, "--seed", "1"]):
            self.assertEqual(case.entry.main(), 0)
            return seen, QR.lessons(subject)

    def test_inorganic_remembers_every_fault(self):
        first, second = ('ambiguous at "opt0": first fault Fix: reword it', 'missing data at "opt0": second fault Fix: state it')
        seen, lessons = self._run(test_inorg_qfirst.EndToEnd("test_run_accepts_and_saves"), "inorganic",
                                  [[first], [second]])
        self.assertEqual(len(seen), 3)
        self.assertNotIn("first fault", seen[0])
        self.assertIn("YOUR PREVIOUS DRAFT", seen[1])
        self.assertIn("opt0", seen[1])                            # the rejected draft itself is shown
        for fault in (first, second):                             # the third draft still knows the first fault
            self.assertIn(f"- {fault}", seen[2].split("YOUR PREVIOUS DRAFT")[1])
        self.assertEqual([x["text"] for x in lessons], ["ambiguous: first fault", "missing data: second fault"])

    def test_inorganic_asks_silent_reviewers_again_once(self):
        """One outage: the same draft is reviewed again, not rewritten."""
        seen, lessons = self._run(test_inorg_qfirst.EndToEnd("test_run_accepts_and_saves"), "inorganic",
                                  [["not reviewed by m: down"]])
        self.assertEqual((len(seen), lessons), (1, []))

    def test_inorganic_drops_a_question_nobody_could_review(self):
        """Two outages: the question is dropped and the next draw starts afresh; the writer is never told to fix it."""
        seen, lessons = self._run(test_inorg_qfirst.EndToEnd("test_run_accepts_and_saves"), "inorganic",
                                  [["not reviewed by m: down"]] * 2)
        self.assertEqual((len(seen), lessons), (2, []))
        self.assertNotIn("YOUR PREVIOUS DRAFT", seen[1])
        self.assertNotIn("not reviewed", seen[1])

    def test_inorganic_fixes_a_fault_found_on_the_second_ask(self):
        seen, lessons = self._run(test_inorg_qfirst.EndToEnd("test_run_accepts_and_saves"), "inorganic",
                                  [["not reviewed by m: down"], ['ambiguous at "opt0": real fault Fix: reword it']])
        self.assertEqual(len(seen), 2)
        self.assertIn("real fault", seen[1])
        self.assertEqual([x["text"] for x in lessons], ["ambiguous: real fault"])

    def test_organic(self):
        name = next(n for n in dir(test_org_qfirst.EndToEnd) if n.startswith("test_"))
        seen, _lessons = self._run(test_org_qfirst.EndToEnd(name), "organic", [["a fault"]])
        self.assertEqual(len(seen), 2)
        self.assertIn("a fault", seen[1])


if __name__ == "__main__":
    unittest.main()
