"""Two routes from one sample, a hard trap in each (core/pipeline/inorg_two.py). Offline. Run: python -m unittest tests.test_inorg_two"""

import os
import random
import re
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import models                                  # noqa: E402
from core.pipeline import inorg_linked as L             # noqa: E402
from core.pipeline import inorg_pick as P               # noqa: E402
from core.pipeline import inorg_two as T                # noqa: E402
from subject_config import get_subject_config           # noqa: E402

AD = SimpleNamespace(config=get_subject_config("inorganic"), subject="inorganic")
MASS = {"H": 1, "B": 11, "C": 12, "N": 14, "O": 16, "F": 19, "Na": 23, "Al": 27, "Si": 28, "P": 31, "S": 32, "Cl": 35.5, "K": 39, "Mn": 55, "Fe": 56,
        "Cu": 63.5, "Zn": 65, "Br": 80, "Ag": 108, "Sn": 119, "I": 127, "Xe": 131, "Pb": 207}


def grams(formula) -> float:
    """A molar mass worked out here, not by the engine."""
    stack = [0.0]
    for el, n, open_, close, m in re.findall(r"([A-Z][a-z]?)(\d*)|([(\[])|([)\]])(\d*)", formula):
        if el:
            stack[-1] += MASS[el] * int(n or 1)
        elif open_:
            stack.append(0.0)
        else:
            inner = stack.pop()
            stack[-1] += inner * int(m or 1)
    return stack[0]


def moles(equations, start, ref) -> float:
    """Moles of a substance for one mole of the start, from the printed equations alone."""
    have, at = 1.0, start
    for n, (eq, product) in enumerate(equations, 1):
        left, right = ({re.sub(r"^[\d.]+(?=[A-Z\[(])", "", x): float(re.match(r"[\d.]*", x)[0] or 1) for x in side.split(" + ")} for side in eq.split(" → "))
        here = {**right, **left}
        if ref == f"product_{n}":
            return have * right[product] / left[at]
        if ref.endswith(f"@{n}"):
            return have * here[ref.rsplit("@", 1)[0]] / left[at]
        have, at = have * right[product] / left[at], product
    raise KeyError(ref)


class Pairs(unittest.TestCase):
    def test_each_half_has_its_own_hard_trap(self):
        self.assertGreater(len(T.pairs()), 40)
        for start, one, two in T.pairs().values():
            a, b = ({(t["right"], t["wrong"]) for t in traps if T._hard(t)} for _, traps in (one, two))
            self.assertTrue(a and b and not a & b)
            self.assertFalse(T._ids(start, one[0]) & T._ids(start, two[0]))          # no real question rebuilt from both halves
            self.assertFalse(L.copies(start, one[0]) | L.copies(start, two[0]))

    def test_either_trap_alone_changes_every_answer_offered(self):
        rng = random.Random(1)
        for w in rng.sample(list(T.pairs()), 12):
            cand = T.candidate({"pair": w})[0]
            ways = [(k, x) for k, found in T.workable(cand).items() for x in found]
            for kind, about in rng.sample(ways, min(4, len(ways))):
                ask, problem = T.build(cand, {"kind": kind, "about": list(about)}, rng)
                self.assertIsNone(problem)
                right = T.value(cand, ask)
                for half in (0, 1):
                    self.assertTrue(any(L._differs(right, T.value(cand, ask, s)) for h, _t, s in T._slips(cand) if h == half), (w, kind, about, half))

    def test_the_key_agrees_with_a_second_way_of_working_it_out(self):
        """From the printed equations and a table of atomic masses of its own."""
        rng, seen = random.Random(2), set()
        for w in T.pairs():
            cand = T.candidate({"pair": w})[0]
            start = cand["_two"]["start"]
            eqs = [[(r["equation"], r["product"]) for _, r, _ in road] for road in T._roads(cand)]
            for kind, found in T.workable(cand).items():
                about = list(rng.choice(found))
                ask = T.build(cand, {"kind": kind, "about": about}, rng)[0]
                (i, a), (j, b) = ((int(x[0]) - 1, x[2:]) for x in about)
                here = T.table(cand)
                x, y = moles(eqs[i], start, a), moles(eqs[j], start, b)
                mx, my = x * grams(here[about[0]][0]), y * grams(here[about[1]][0])
                mine = {"mass": lambda: ask["amount"] / mx * my, "mass_sum": lambda: ask["amount"] / 2 / grams(start) * (mx + my),
                        "mass_ratio": lambda: mx / my, "mole_ratio": lambda: x / y}[kind]()
                self.assertAlmostEqual(T.key(cand, ask).answer, mine, delta=0.011, msg=(w, kind, about))
                seen.add(kind)
        self.assertEqual(seen, set(T.KINDS))


class Words(unittest.TestCase):
    def setUp(self):
        self.w = next(w for w, (s, o, t) in T.pairs().items() if s == "P4" and len(o[0]) + len(t[0]) >= 4)
        self.cand = T.candidate({"pair": self.w})[0]
        self.kind = "mass"
        self.about = list(T.workable(self.cand)["mass"][0])
        self.design = {"kind": "mass", "about": self.about, "hidden": {}, "story": "s", "why_hard": "w"}
        self.assertIsNone(T.check_design(self.cand, self.design))
        self.ask = T.build(self.cand, self.design, random.Random(3))[0]
        self.good = (f"White phosphorus is divided into two equal halves. {T.given_text(self.cand, self.ask, {v: k for k, v in self.design['hidden'].items()})} is obtained. "
                     "The mass asked for (in g) is ____.")

    def probs(self, stem):
        return T.evaluate(self.cand, self.design, self.ask, {"stem": stem})

    def test_a_forgotten_trapped_product_gets_a_letter(self):
        trapped = {t["right"] for _, traps in self.cand["_two"]["routes"] for t in traps}
        self.assertLessEqual(trapped, set(self.design["hidden"].values()))

    def test_what_is_sent_back(self):
        self.assertEqual([p for p in self.probs(self.good) if "real question" not in p], [])
        x = next(iter(self.design["hidden"]))
        for stem, word in ((self.good.replace("two equal halves", "two flasks"), "two equal halves"), (self.good.replace("____", "what"), "blank"),
                           (self.good + " 5 g of water is added.", "not in the design"), (f"The purple salt {x}. " + self.good, "leave the colour out"),
                           (self.good + f" It is {next(iter(self.design['hidden'].values()))}.", "the question names"), (self.good + " A → B", "equation")):
            self.assertTrue(any(word in p for p in self.probs(stem)), (word, self.probs(stem)))

    def test_from_the_pick_to_the_question(self):
        """Through the same door as a linked question: inorg_linked.make."""
        roles = []

        def f(role, model, system, user, **k):
            roles.append(role)
            if role == "picker":
                self.assertIn(f"\n{self.w}: P4: half 1 -> ", user)
                return {"questions": [{"kind": "two_routes", "pair": self.w, "why_hard": "w"}]}
        from core.pipeline import question_review
        notes = []
        bb = SimpleNamespace(note=lambda *a, **k: notes.append(k))
        with mock.patch.object(models, "ask_json", f):
            (kind, cand), = P.picks(AD)
        self.assertEqual((kind, cand["_linked"]["exceptions"]), ("linked", []))
        self.assertIn("other half", cand["edges"])

        def g(role, *a, **k):
            user = a[2]
            if role == "designer":
                return dict(self.design, hidden=dict(self.design["hidden"]))
            given = re.search(r"GIVEN: (.+)", user)[1]
            return {"stem": f"White phosphorus is divided into two equal halves. {given} is obtained. The mass asked for (in g) is ____."}
        with mock.patch.object(models, "ask_json", g), mock.patch.object(question_review, "problems", lambda *a: []), \
                mock.patch.object(question_review, "remember", lambda *a: None), mock.patch.object(question_review, "nearest_real", lambda *a: []):
            stem, result = L.make("x", cand, bb)
        self.assertIn("rounded to two decimal places", stem)
        self.assertGreaterEqual(len(result.traps), 2)
        self.assertEqual({t["step"] for t in result.traps}, {1, 2})                 # a wrong answer stored for each half


if __name__ == "__main__":
    unittest.main()
