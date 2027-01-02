"""Linked questions (core/pipeline/inorg_linked.py): the steps, the key and the checks are code; the models are scripted.
Offline. Run: python -m unittest tests.test_inorg_linked"""

import os
import random
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import models                                 # noqa: E402
from core.engine import chem                            # noqa: E402
from core.pipeline import inorg_asks as A               # noqa: E402
from core.pipeline import inorg_linked as L             # noqa: E402


def cand(start, ops, moles=0.12):
    """A path with its traps, also one that draw() would never give."""
    road = L.follow(start, ops)
    traps = [{"step": i, "right": s["to"], "wrong": s["wrong"]["to"], "why": s["wrong"]["why"], "source": s["source"]}
             for i, (s, _, _) in enumerate(road) if "wrong" in s]
    return {"nodes": [start] + [r["product"] for _, r, _ in road], "edges": [start, *ops],
            "_linked": {"start": start, "ops": list(ops), "traps": traps, "moles": moles}}


TITRATION = ("Cu(NO3)2", ["KI_iodine", "thiosulphate"])
START = {"ref": "start", "form": "mass", "amount": 22.5}
ASK = {"kind": "mass", "refs": ["Na2S2O3@2"], "p": None, "given": START}
VOLUME = {"kind": "solution_volume", "refs": ["Na2S2O3@2"], "p": 0.2, "given": START}
DESIGN = {"kind": "mass", "about": ["Na2S2O3@2"], "given": {"id": "start", "form": "mass"}, "hidden": {"X": "I2", "Y": "Na2S4O6"}, "story": "s"}
STEM = ("22.5 g of Cu(NO₃)₂ is dissolved in water and excess KI is added. The substance X that colours the liquid brown reacts "
        "completely with aqueous Na₂S₂O₃. The mass (in g) of Na₂S₂O₃ that reacts is ____.")


def titration(ask=ASK):
    c = cand(*TITRATION)
    c["_linked"]["ask"] = ask
    return c


def choices(c, kinds=None):
    """Every choice a designer could make on a path that code can key, with its ask."""
    table, rng = L._table(c), random.Random(0)
    for kind in kinds or A.ASKS:
        want = A.ASKS[kind][1]
        pairs = [[x] for x in table] if len(want) == 1 else [[x, y] for x in table for y in table if x != y]
        for about in pairs:
            for given in [None] if kind in A.NO_AMOUNT else [{"id": x, "form": "moles"} for x in table]:
                ask, _why = L.build(c, {"kind": kind, "about": about, "given": given}, rng)
                if ask:
                    yield ask


def equation(text):
    left, right = chem.check_balanced(text)
    n = left[0][0]
    return {"in": {f: k / n for k, f in left}, "out": {f: k / n for k, f in right}}


class Steps(unittest.TestCase):
    def test_every_equation_balances_and_has_a_source(self):
        for s in L.STEPS.values():
            for wrong in (False, True) if "wrong" in s else (False,):
                r = L.reaction(s, wrong)
                self.assertIn((s["wrong"] if wrong else s)["to"], r["out"])
                if r.get("partial"):
                    continue
                net = {}
                for sign, side in ((-1, r["in"]), (1, r["out"])):
                    for sid, n in side.items():
                        for el, k in chem.parse_formula(L.S.to_formula_charge(sid)[0])[0].items():
                            net[el] = net.get(el, 0) + sign * n * k
                self.assertTrue(all(abs(v) < 1e-9 for v in net.values()), r["equation"])
            self.assertTrue(s["source"] and s["chapter"])

    def test_the_concept_book_is_connected(self):
        """The author, 2027-01-02: the stored reactions, not a short list of our own."""
        self.assertGreater(len(L.STEPS), 250)
        self.assertGreater(len(L.PATHS), 150)
        self.assertTrue(any(s["source"].startswith("concept book") for s in L.STEPS.values()))

    def test_an_equation_is_only_read_when_it_balances_and_has_both_species(self):
        self.assertEqual(L.read_equation("CuO + H₂SO₄ → CuSO₄ + H₂O.", "CuO", "CuSO4")[1], {"CuSO4": 1, "H2O": 1})
        self.assertIsNone(L.read_equation("CuO + H₂SO₄ → CuSO₄ + 2H₂O.", "CuO", "CuSO4"))
        self.assertIsNone(L.read_equation("CuO + H₂SO₄ → CuSO₄ + H₂O.", "CuO", "Cu"))


class RealQuestions(unittest.TestCase):
    """The code must reach the official answers of real questions. They are never made again: see Draw."""

    def grams(self, start, ops, ref, grams):
        return A.value(L.follow(start, ops), {"kind": "mass", "refs": [ref], "given": {"ref": "start", "form": "mass", "amount": grams}})

    def test_official_amounts(self):
        self.assertAlmostEqual(self.grams("P4", ["NaOH_boil", "CuSO4"], "CuSO4@2", 1.24), 2.39, delta=0.03)          # 2022P1_Q5
        self.assertAlmostEqual(self.grams("Cu(NO3)2", ["KI_iodine", "H2S"], "product_2", 3.74), 0.32, delta=0.01)    # 2022P1_Q4
        self.assertAlmostEqual(self.grams("MnCl2", ["K2S2O8", "oxalic"], "H2C2O4@2", 126), 225, delta=1)             # 2018P2_Q7

    def test_official_electrons(self):
        r = equation("5H2S + 2KMnO4 + 3H2SO4 -> 5S + 2MnSO4 + K2SO4 + 8H2O")                                        # 2023P2_Q8: 18
        self.assertAlmostEqual(5 * r["out"]["H2O"] + 5 * A.electrons(r), 18)

    def test_electron_counts(self):
        for text, e in (("Cl2 + 2NaOH -> NaClO + NaCl + H2O", 1), ("3Cl2 + 6NaOH -> NaClO3 + 5NaCl + 3H2O", 5 / 3),
                        ("2CuSO4 + 4KI -> 2CuI + I2 + 2K2SO4", 1), ("2Pb(NO3)2 -> 2PbO + 4NO2 + O2", 2),
                        ("2KMnO4 + 5H2C2O4 + 3H2SO4 -> 10CO2 + 2MnSO4 + K2SO4 + 8H2O", 5), ("CaCO3 -> CaO + CO2", 0)):
            self.assertAlmostEqual(A.electrons(equation(text)), e, msg=text)
        # a peroxide the rules do not settle gives no number, never a wrong one
        self.assertIsNone(A.electrons(equation("K2Cr2O7 + 4H2O2 + H2SO4 -> 2CrO5 + K2SO4 + 5H2O")))


class Asks(unittest.TestCase):
    def test_the_list_is_long_and_all_of_it_is_used(self):
        self.assertGreaterEqual(len(A.ASKS), 30)
        rng = random.Random(2)
        cands = [cand(s, o) for s, o, _ in L.PATHS]
        never = [k for k in A.ASKS if not any(next(choices(c, [k]), None) for c in rng.sample(cands, len(cands)))]
        self.assertEqual(never, [])


class Choice(unittest.TestCase):
    """Gemini chooses what to ask, about what, and what is given; code only keys it or says why not (the author, 2027-01-02)."""

    def build(self, **change):
        return L.build(titration(), {**DESIGN, **change}, random.Random(1))

    def test_what_the_designer_chose_is_what_is_asked(self):
        ask, why = self.build()
        self.assertEqual((ask["kind"], ask["refs"], ask["given"]["ref"], ask["given"]["form"], why), ("mass", ["Na2S2O3@2"], "start", "mass", None))
        self.assertEqual(ask["given"]["amount"], 22.5)

    def test_a_choice_that_cannot_be_keyed_comes_back_with_the_reason(self):
        for change, word in (({"kind": "colour"}, "not in the list"), ({"about": ["AgCl@1"]}, "different substance"),
                             ({"kind": "mass_sum", "about": ["start", "start"]}, "different substance"),
                             ({"kind": "gas_volume", "about": ["product_2"]}, "a gas"), ({"given": None}, "given"),
                             ({"given": {"id": "start", "form": "gas"}}, "cannot be given as"),
                             ({"given": {"id": "Na2S2O3@2", "form": "moles"}}, "is what is asked"),
                             ({"given": {"id": "product_1", "form": "moles"}}, "same step")):
            ask, why = self.build(**change)
            self.assertIsNone(ask, change)
            self.assertIn(word, why)

    def test_a_trap_always_changes_the_answer(self):
        rng = random.Random(4)
        for _ in range(8):
            c = L.draw(rng)
            for ask in choices(c, rng.sample(list(A.ASKS), 8)):
                self.assertTrue(L.key(c, ask).traps, ask)

    def test_the_designer_sees_all_kinds_and_substances(self):
        c = titration()
        text = L.choices_text(c)
        self.assertEqual({k for k in A.ASKS if f"- {k}:" in text}, set(L.workable(c)))           # only what the trap changes
        self.assertGreater(len(L.workable(c)), 10)
        self.assertIn("- Na2S2O3@2: Na2S2O3 (reagent, solution); can be given as mass, moles, solution", text)


class Sound(unittest.TestCase):
    """Found by reading a stage 1 run (2027-01-02): Luna agrees with the product, but no amount follows from it."""

    def test_steps_without_an_amount_are_never_drawn(self):
        for start, ops, _t in L.PATHS:
            for s, _r, _m in L.follow(start, ops):
                self.assertNotIn((s["from"], s["to"]), L.LEFT_OUT)
        self.assertIn(("N2", "NH3"), L.LEFT_OUT)                       # an equilibrium

    def test_no_ask_names_one_substance_twice_or_leaves_open_which(self):
        rng = random.Random(6)
        for _ in range(60):
            c = L.draw(rng)
            road = L.follow(c["_linked"]["start"], c["_linked"]["ops"])
            table = A.refs(A.Road(road))
            sids = [x[0] for x in table.values()]
            self.assertFalse([r for r, x in table.items() if "@" in r and sids.count(x[0]) > 1])

    def test_a_loss_in_mass_needs_a_common_element(self):
        self.assertFalse(A._same_element(A.Road(L.follow("Zn", ["H2SO4_hot", "H2O2"]))))
        self.assertTrue(A._same_element(A.Road(L.follow("Bi2O3", ["HCl_oxide", "water_dilute"]))))

    def test_hcl_in_water_is_no_gas_and_h2so3_is_not_weighed(self):
        self.assertFalse({"HCl", "HBr", "HI"} & A.GASES)
        roles = A.refs(A.Road(L.follow("PCl3", ["water", "NaOH_neutral"])))
        self.assertNotIn("gas", roles["HCl@1"][1])
        for start, ops, _t in L.PATHS:
            for sid, r, *_ in A.refs(A.Road(L.follow(start, ops))).values():
                self.assertFalse(sid in ("H2SO3", "HNO2") and "neutral" in r)


class Draw(unittest.TestCase):
    def test_paths_with_more_traps_are_preferred(self):
        rng = random.Random(1)
        sizes = [len(L.draw(rng)["_linked"]["traps"]) for _ in range(400)]
        several = sum(len(p[2]) > 1 for p in L.PATHS) / len(L.PATHS)
        self.assertGreater(sum(n > 1 for n in sizes) / 400, 5 * several)
        self.assertIn(1, sizes)

    def test_no_real_question_is_made_again(self):
        """The author, 2027-01-02: never a real JEE Advanced question, nor the same one with other numbers."""
        real = [("P4", ("NaOH_boil", "CuSO4")), ("Cu(NO3)2", ("KI_iodine", "H2S")), ("MnCl2", ("K2S2O8", "oxalic")),
                ("(NH4)2SO4", ("CaOH2", "NiCl2")), ("KClO3", ("heat_MnO2", "burn_P4", "HNO3_pure")), ("P4", ("SO2Cl2", "water"))]
        rows = [[start] + [s["to"] for s, _, _ in L.follow(start, ops)] for start, ops in real]
        for start, ops in real:
            self.assertTrue(L.copies(start, ops), start)
        for start, ops, _t in L.PATHS:
            self.assertFalse(L.copies(start, ops), (start, ops))
            nodes = [start] + [s["to"] for s, _, _ in L.follow(start, ops)]
            self.assertNotIn(["NH3", "[Ni(NH3)6]Cl2"], [nodes[i:i + 2] for i in range(len(nodes))])     # 2018P1_Q6 from NH4Cl
            for row in rows:                       # whatever the steps are called
                self.assertFalse(any(nodes[i:i + len(row)] == row for i in range(len(nodes))), nodes)

    def test_a_trap_is_worth_half_unless_jee_advanced_used_it(self):
        self.assertEqual(L.trap_weight([{"source": "JEE Advanced 2022P1_Q4"}]), 1)
        self.assertEqual(L.trap_weight([{"source": "NCERT Class 10 Science"}] * 2), 1)
        self.assertEqual(L.draw(random.Random(1))["_linked"]["weight"] % 0.5, 0)

    def test_a_path_comes_once(self):
        rng, used = random.Random(3), []
        while (c := L.draw(rng, tried=used)) is not None:
            used.append(tuple(c["edges"]))
        self.assertEqual(len(set(used)), len(L.PATHS))


class ProductCheck(unittest.TestCase):
    def test_book_steps_are_named_blind_and_a_refused_one_is_not_drawn(self):
        start, ops, _ = next(p for p in L.PATHS if "edge" in L.STEPS[p[0], p[1][0]])
        with mock.patch.object(models, "ask_json", lambda *a, **k: {"products": [{"n": 1, "formula": "XeF2", "charge": 0}]}):
            self.assertTrue(L.check(cand(start, ops)))
        refused = {L.STEPS[start, ops[0]]["edge"]["id"]}
        rng = random.Random(1)
        for _ in range(200):
            c = L.draw(rng, bad=refused)["_linked"]
            self.assertFalse({s.get("edge", {}).get("id") for s, _, _ in L.follow(c["start"], c["ops"])} & refused)


class Key(unittest.TestCase):
    def test_the_key_and_the_traps_follow_the_stored_equations(self):
        res = L.key(titration(), ASK)
        self.assertEqual((res.given, res.answer), ("22.5 g of Cu(NO3)2", 18.96))
        self.assertEqual({t["wrong_answer"] for t in res.traps}, {37.92, 9.48})
        self.assertEqual(L.key(titration(), VOLUME).answer, 600.0)

    def test_every_step_is_on_record_with_its_equation_and_source(self):
        """A question must be backed: which reactions, where they come from, how they lead to the answer (the author)."""
        res = L.key(titration(), ASK)
        self.assertEqual(len(res.trace), 2)
        for t in res.trace:
            self.assertRegex(t["formula"], r"→.*\(source: .+\)")
            self.assertTrue(t["inputs"] and t["outputs"])

    def test_it_also_runs_backwards(self):
        g = {"ref": "Na2S2O3@2", "form": "solution", "amount": 0.6, "mL": 200}
        self.assertAlmostEqual(L.key(titration(), {"kind": "mass", "refs": ["start"], "p": None, "given": g}).answer, 22.5, delta=0.1)

    def test_an_impossible_percentage_is_no_trap(self):
        ask = {"kind": "purity", "refs": ["start"], "p": 24.0, "given": {"ref": "Na2S2O3@2", "form": "moles", "amount": 0.12}}
        res = L.key(titration(), ask)
        self.assertTrue(all(t["wrong_answer"] < 100 for t in res.traps))

    def test_hidden_products_are_products_of_the_steps(self):
        c, design = titration(), {**DESIGN, "hidden": {"X": "I2"}}
        self.assertIsNone(L.check_design(c, design))
        self.assertEqual(set(design["hidden"].values()), {"I2", "Na2S4O6"})    # a trapped product the designer left open is hidden too
        self.assertIsNone(L.check_design(c, {**DESIGN, "hidden": {"X": "CuI", "Y": "I2"}}))     # the by-product may be hidden too
        for bad in ({"X": "AgCl"}, None, {"xy": "I2"}):
            self.assertTrue(L.check_design(c, {**DESIGN, "hidden": bad}), bad)


class Writing(unittest.TestCase):
    def check(self, stem, ask=ASK):
        return L.evaluate(titration(ask), DESIGN, {"stem": stem})

    def test_what_the_writer_must_not_do(self):
        self.assertEqual(self.check(STEM), [])
        for change, word in ((("22.5 g", "25 g"), "must state 22.5"), (("substance X", "I₂ X"), "names I2"), (("____", "what?"), "blank"),
                             (("is dissolved", "→ is dissolved"), "equation"), (("excess KI", "10 g of KI"), "not in the design")):
            self.assertTrue(any(word in p for p in self.check(STEM.replace(*change))), change)

    def test_the_numbers_of_what_is_asked_must_be_there(self):
        self.assertTrue(any("0.2" in p for p in self.check(STEM, VOLUME)))

    def test_a_real_question_is_sent_back(self):
        with mock.patch("core.pipeline.question_review.nearest_real", lambda s: [("2022P1_Chem_Q4", "t")]):
            self.assertTrue(any("too close to the real question" in p for p in self.check(STEM)))

    def make(self, designs, stems):
        stems, designs, roles, prompts = list(stems), list(designs), [], []

        def ask(role, model, system, user, **k):
            roles.append(role)
            prompts.append(user)
            return dict(designs.pop(0)) if role == "designer" else {"stem": stems.pop(0)}
        with mock.patch.object(models, "ask_json", ask), mock.patch("core.pipeline.question_review.problems", lambda *a: []), \
                mock.patch("core.pipeline.question_review.remember", lambda *a: None):
            return L.make("Inorganic Chemistry", cand(*TITRATION), SimpleNamespace(note=lambda *a, **k: None)), roles, prompts

    def test_models_choose_and_word_it_and_code_keys_it(self):
        (stem, res), roles, prompts = self.make([DESIGN], [STEM.replace("22.5", "99"), STEM])
        self.assertEqual(roles, ["designer", "generator", "generator"])         # the wrong number went back to the writer
        self.assertEqual(res.answer, 18.96)
        self.assertIn("atomic masses", stem)
        self.assertIn("two decimal places", stem)
        self.assertNotIn("18.96", "".join(prompts))                             # no model is shown the key

    def test_a_bad_choice_goes_back_to_the_designer_with_the_reason(self):
        bad = {**DESIGN, "kind": "gas_volume", "about": ["product_2"]}
        (_stem, res), roles, prompts = self.make([bad, DESIGN], [STEM])
        self.assertEqual((res.answer, roles), (18.96, ["designer", "designer", "generator"]))
        self.assertIn("cannot be used: gas_volume needs a gas", prompts[1])
        made, roles, _ = self.make([bad] * 3, [])
        self.assertEqual((made, roles), (None, ["designer"] * 3))


if __name__ == "__main__":
    unittest.main()
