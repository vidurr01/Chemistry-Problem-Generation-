"""The exceptions and student mistakes of the concept book as one pool for every inorganic question type (core/pipeline/inorg_exceptions.py).
Offline. Run: python -m unittest tests.test_inorg_exceptions"""

import os
import random
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import models                                  # noqa: E402
from core.engine.inorganic import species as S          # noqa: E402
from core.pipeline import inorg_exceptions as EX        # noqa: E402
from core.pipeline import inorg_linked as L             # noqa: E402
from core.pipeline import inorg_list as IL              # noqa: E402
from core.pipeline import inorg_qfirst as IQ            # noqa: E402
from core.pipeline import inorg_statements as ST        # noqa: E402
from subject_config import get_subject_config           # noqa: E402


class Pool(unittest.TestCase):
    def test_all_are_offered_and_none_gives_a_species_away(self):
        self.assertEqual(len(EX.POOL), len(ST.RULES))                 # also every trap rule of real JEE papers (the author)
        seen, easy = set(), 0
        for seed in range(600):
            ids = EX.offer(random.Random(seed), ["AgCl", "Cl-"])
            self.assertEqual(len(ids), EX.OFFERED)
            names = [EX._names(EX.POOL[i]) for i in ids]
            self.assertFalse(any("AgCl" in n for n in names))
            self.assertFalse(any(a & b for k, a in enumerate(names) for b in names[:k]))
            seen |= set(ids)
            easy += sum(bool(EX.POOL[i].get("easy")) for i in ids)
        self.assertGreater(len(seen), 0.9 * sum("AgCl" not in EX._names(r) for r in EX.POOL.values()))
        share = sum(bool(r.get("easy")) for r in EX.POOL.values()) / len(EX.POOL)
        self.assertLess(easy / 6000, 0.8 * share)                    # easy ones are there, but less than their number

    def test_a_fact_on_the_same_ion_or_complex_gives_a_product_away(self):
        """Picked by Gemini, 2027-01-02: [Co(NH3)6]3+ beside a hidden [Co(NH3)6]Cl3, and IO3- beside a hidden KIO3."""
        for name, core in (("KIO3", "IO3"), ("IO₃⁻", "IO3"), ("HIO3", "IO3"), ("[Co(NH₃)₆]³⁺", "[Co(NH3)6]"), ("[Co(NH3)6]Cl3", "[Co(NH3)6]"),
                           ("CrO42-", "CrO4"), ("Na2CrO4", "CrO4"), ("CuCl", "CuCl")):
            self.assertEqual(EX._core(name), core, name)
        self.assertEqual(EX.naming(["C07", "E040"], ["[Co(NH3)6]Cl3"]), ["E040"])
        self.assertEqual(EX.naming(["R13", "E040"], ["KIO3"]), ["E040"])
        self.assertEqual(EX.naming(["Q09", "E040"], ["Na4[Fe(CN)5(NOS)]"]), ["E040"])

    def test_one_with_the_same_element_comes_more_often(self):
        def times(species):
            return sum("E041" in EX.offer(random.Random(n), species) for n in range(400))       # ZnO turns yellow
        self.assertGreater(times(["ZnS", "Zn"]), 1.5 * times(["NaNO3", "NaNO2"]))

    def test_a_used_one_comes_less(self):
        used = {i: 5 for i in list(EX.POOL)[:100]}
        got = [i for n in range(100) for i in EX.offer(random.Random(n), used=used)]
        self.assertLess(sum(i in used for i in got), len(got) / 5)


class Reactions(unittest.TestCase):
    """One option of a reaction question is an exception: the model picks it, code prints and judges it."""

    def setUp(self):
        adapter = SimpleNamespace(config=get_subject_config("inorganic"), subject="inorganic")
        rng = random.Random(3)
        while True:
            self.cand = IQ.draw(adapter, rng)
            self.sid = self.cand["nodes"][-1]
            ends = {t["right"] for t in self.cand["_traps"]}
            if ends == {self.sid} and len(S.askable(self.sid)) >= 3 and set(list(S.askable(self.sid))[:3]) & {
                    k for t in self.cand["_traps"] for k in t["changes"]}:
                break
        self.cand["_exceptions"] = ["E040", "E041"]

    def q(self, last):
        props = list(S.askable(self.sid).items())[:3]
        rows = [{"text": f"t{k}", "species": "X", "property": k, "value": v if n else "none of these"} for n, (k, v) in enumerate(props)]
        return {"stem": "Which are correct?", "format": "msq", "labels": {"X": self.sid}, "options": rows + [last]}

    def test_the_key_comes_from_the_approved_version_and_the_words_from_the_file(self):
        for version, truth in (("true", True), ("false", False)):
            q = self.q({"text": "AgO is whatever the writer says", "exception": "E040", "version": version})
            with mock.patch.object(S, "compare", lambda k, v, said: said != "none of these"):
                res, problems = IQ.evaluate(self.cand, q)
            self.assertEqual(problems, [])
            self.assertEqual("D" in res.answer, truth)
            self.assertEqual(res.options[3], EX.POOL["E040"][version])
            self.assertIn("NIST", res.trace[3]["formula"])                            # the source is on record

    def test_it_must_be_one_of_the_offered(self):
        for last in ({"text": "a", "exception": "E045", "version": "true"}, {"text": "a", "exception": "E040", "version": "maybe"}):
            self.assertTrue(any("approved fact" in p for p in IQ.evaluate(self.cand, self.q(last))[1]), last)
        none = IQ.evaluate(self.cand, self.q(self.q({})["options"][0]))[1]                # a loose one is not forced in (the author, 2027-01-02)
        self.assertFalse(any("approved fact" in p for p in none))

    def test_only_what_belongs(self):
        """The author, 2027-01-02, of a question on chromium: "some are like unrelated to question"."""
        made, all_ = ["Cr3+", "CrO42-", "CrO5"], ["Cr3+", "H2O2", "NaOH", "CrO42-", "CrO5"]
        self.assertEqual(EX.belonging(["E018", "F021", "M16"], made, all_), ["M16"])      # Mn2O7 and the iron ion are out
        self.assertEqual(EX.naming(["R03"], ["I2"]), [])

    def test_designer_and_writer_are_told(self):
        prompts = []
        with mock.patch.object(models, "ask_json", lambda r, m, s, user, **k: prompts.append(user) or {"system": "s", "hidden": {}, "format": "msq", "stem": "x"}):
            design = IQ.design_question("Inorganic Chemistry", self.cand)
            IQ.write_question("Inorganic Chemistry", self.cand, {**design, "format": "msq"})
            self.cand["_exceptions"] = []
            IQ.write_question("Inorganic Chemistry", self.cand, {**design, "format": "msq"})
        self.assertTrue(all("AgO is diamagnetic" in p and "AgO is paramagnetic" in p for p in prompts[:2]))
        self.assertNotIn("approved fact", prompts[2])


PICKED = [{"id": "E040", "version": "false"}, {"id": "E041", "version": "true"}, {"id": "E045", "version": "true"}]


class Numbers(unittest.TestCase):
    def test_a_linked_question_asks_for_m_plus_n(self):
        cand = L.draw(random.Random(1))
        cand["_linked"]["exceptions"] = ["E040", "E041", "E045"]
        given = {"id": "start", "form": "moles"}
        choice, ask = next((c, a) for ref in L._table(cand) for c in [{"kind": "molecules", "about": [ref], "given": given}]
                           if (a := L.build(cand, c, random.Random(0))[0]))
        plain = L.key(cand, ask)
        design = {**choice, "hidden": {}, "story": "s", "statements": PICKED}
        prompts = []

        def reply(role, model, system, user, **k):
            prompts.append(user)
            return dict(design) if role == "designer" else {"stem": "text with (P), (Q) and (R). The value of m + n is ____."}
        with mock.patch.object(models, "ask_json", reply), mock.patch("core.pipeline.question_review.problems", lambda *a: []), \
                mock.patch("core.pipeline.question_review.remember", lambda *a: None), \
                mock.patch("core.pipeline.question_review.nearest_real", lambda s: []), mock.patch.object(L, "build", lambda *a: (ask, None)), mock.patch.object(L, "_AMOUNT", __import__("re").compile("(no amount)")):
            stem, res = L.make("Inorganic Chemistry", cand, SimpleNamespace(note=lambda *a, **k: None))
        self.assertAlmostEqual(res.answer, plain.answer + 2, places=2)
        self.assertEqual({round(t["wrong_answer"] - 2, 2) for t in res.traps[:len(plain.traps)]}, {t["wrong_answer"] for t in plain.traps})
        self.assertIn("(P) AgO is paramagnetic.", stem)
        self.assertEqual([t["src"] for t in res.trace[-3:]], ["E040", "E041", "E045"])
        self.assertIn("AgO is diamagnetic", prompts[0])
        for bad in (PICKED[:2], [{**p, "version": "true"} for p in PICKED], [{"id": "E092", "version": "true"}, *PICKED[1:]], None):
            self.assertTrue(L.check_design(cand, {**design, "hidden": {}, "statements": bad}), bad)

    def test_a_list_question_gets_the_same_second_part(self):
        cand = IL.draw(random.Random(2))
        _stem, res = IL.question(cand)
        before, traps = res.answer, [t["wrong_answer"] for t in res.traps]
        picked = EX.choose(random.Random(1), cand["_list"]["species"])
        n = sum(p["version"] == "true" for p in picked)
        EX.add_count(res, picked)
        self.assertIn(n, (1, 2))
        self.assertEqual(res.answer, before + n)
        self.assertEqual([t["wrong_answer"] for t in res.traps[:len(traps)]], [v + n for v in traps])

    def test_uses_are_counted(self):
        self.assertEqual(EX.used_in([{"trace": [{"src": "E040"}, {"src": "Cu"}]}, {"trace": [{"src": "E040"}]}]), {"E040": 2})


if __name__ == "__main__":
    unittest.main()
