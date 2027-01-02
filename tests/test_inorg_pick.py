"""Stage 1 of inorganic: Gemini picks reactions, traps and exceptions, code only keys them (core/pipeline/inorg_pick.py).
Offline. Run: python -m unittest tests.test_inorg_pick"""

import os
import random
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import models                                  # noqa: E402
from core.pipeline import inorg_linked as L             # noqa: E402
from core.pipeline import inorg_pick as P               # noqa: E402
from core.pipeline import inorg_qfirst as IQ            # noqa: E402
from subject_config import get_subject_config           # noqa: E402


def _adapter():
    return SimpleNamespace(config=dict(get_subject_config("inorganic"), display_name="Inorganic Chemistry"), subject="inorganic")


AD = _adapter()
R = {e["id"]: i for i, e in P._reactions(AD).items()}
S = {(x[0], *x[1]): i for i, x in P._sequences().items()}
XE = {"kind": "reaction", "sequences": [[R["jee_xef4_o2f2"]], [R["jee_p4_socl2"]]], "facts": ["E094"], "why_hard": "w"}
LONG = next(i for i, x in P._sequences().items() if x[0] == "K2MnO4")
LINKED = {"kind": "linked", "sequence": LONG, "facts": ["R21"], "why_hard": "w"}


def ask(*replies):
    replies, calls = list(replies), []

    def f(role, model, system, user, **k):
        calls.append((role, model, user))
        return {"questions": replies.pop(0)}
    return f, calls


class Picks(unittest.TestCase):
    def test_gemini_picks_and_code_only_turns_it_into_a_candidate(self):
        f, calls = ask([XE, LINKED])
        with mock.patch.object(models, "ask_json", f):
            (k1, a), (k2, b) = P.picks(_adapter())
        self.assertEqual((k1, k2), ("reaction", "linked"))
        self.assertEqual([R[i] for i in a["edges"]], [x for s in XE["sequences"] for x in s])
        self.assertEqual(a["_exceptions"], ["E094"])
        self.assertEqual((b["nodes"][0], b["_linked"]["exceptions"]), ("K2MnO4", []))        # no P, Q, R beside an amount
        self.assertGreaterEqual(len(b["nodes"]), 4)                                         # three steps or more
        role, model, prompt = calls[0]
        self.assertEqual((role, model), ("picker", models.DESIGNER))
        self.assertTrue(model.startswith("google/gemini"))
        for i in (*R.values(), *S.values(), *P.EX.POOL):                      # it sees everything we have stored
            self.assertIn(f"\n{i}: ", prompt)

    def test_what_cannot_be_keyed_is_refused_with_the_reason(self):
        two = {**XE, "sequences": [XE["sequences"][0]] * 2}
        for pick, word in (({**XE, "sequences": [["R9999"]]}, "not in the list"), (two, "gives it away"), ({**XE, "sequences": []}, "no sequences")):
            self.assertIn(word, P.reaction_cand(AD, pick)[1], pick)
        self.assertIn("asked before", P.reaction_cand(AD, XE, tried=[P.reaction_cand(AD, XE)[0]["edges"]])[1])
        self.assertIn("not an id", P.linked_cand({**LINKED, "sequence": "L9999"})[1])

    def test_good_picks_are_not_lost_over_their_form(self):
        """First real run, 2027-01-02: 7 of 10 picks refused, most for no good reason."""
        side = {**XE, "sequences": [[x for s in XE["sequences"] for x in s]]}                    # two separate reactions in one list
        self.assertEqual(P.reaction_cand(AD, side)[0]["edges"], P.reaction_cand(AD, XE)[0]["edges"])
        p4 = {**XE, "sequences": [[R["jee_p4_socl2"]], [R["jee_p4_so2cl2"]]]}                     # the same start twice
        cand, why = P.reaction_cand(AD, p4)
        self.assertIsNone(why)
        self.assertEqual({t["right"] for t in cand["_traps"]}, {"PCl3", "PCl5"})

    def test_a_real_jee_question_cannot_be_picked(self):
        self.assertFalse([x for x in P._sequences().values() if L.copies(x[0], x[1])])
        self.assertEqual(L.built_like("XeF4", ("O2F2", "water_HF"), ["HF"]), ["2022P2_Q4"])
        self.assertEqual(L.built_like("XeF4", ("O2F2", "water_HF"), ["XeF6"]), ["2026P2_Q6"])       # not stored here, but known
        self.assertEqual(L.built_like("XeF4", ("O2F2", "water_HF"), ["XeF4"]), [])
        self.assertFalse([p for p in P._sequences().values() if {"XeF6", "XeO3"} <= {s["to"] for s, _, _ in L.follow(p[0], p[1])}])

    def test_the_old_kind_cannot_rebuild_a_real_question_either(self):
        """Gemini picked Xe -> XeF4 -> XeF6 -> XeO3, the real 2026P2_Q6, and it was accepted (2027-01-02)."""
        xe = [R["jee_xe_f2_1to5"], R["jee_xef4_o2f2"], R["XeF6_to_XeO3_xef"]]
        self.assertIn("rebuilds the real question 2026P2_Q6", P.reaction_cand(AD, {"sequences": [xe]})[1])
        self.assertIn("rebuilds", P.reaction_cand(AD, {"sequences": [[xe[0]], [xe[2]]]})[1])

    def test_what_really_forms_is_no_wrong_answer(self):
        """Cu with dilute HNO3 gives NO and Cu(NO3)2 (2027-01-02)."""
        traps = {t["wrong"] for t in IQ._traps(AD)["jee_hno3_cu_dil"]}
        self.assertEqual(traps, {"NO2"})
        from core.pipeline import inorg_options as O
        for kind, value, rs in O.groups(AD).values():
            for i, (truth, _h, _t) in rs.items():
                if kind == "forms" and not truth:
                    self.assertNotIn(value, P.IP.made_too(O._reactions(AD)[i]))

    def test_the_reasons_go_back_to_gemini(self):
        f, calls = ask([{**XE, "sequences": [["R9999"]]}], [LINKED])
        with mock.patch.object(models, "ask_json", f):
            kind, _c = P.next_pick(_adapter())
        self.assertEqual((kind, len(calls)), ("linked", 2))
        self.assertIn("holds an id that is not in the list", calls[1][2])

    def test_one_call_serves_several_questions(self):
        f, calls = ask([XE, LINKED])
        ad = _adapter()
        with mock.patch.object(models, "ask_json", f):
            self.assertEqual([P.next_pick(ad)[0], P.next_pick(ad)[0], len(calls)], ["reaction", "linked", 1])


class Respectively(unittest.TestCase):
    """"X and Y are, respectively": 19 of 167 real inorganic questions (2012-25)."""

    def setUp(self):
        self.c = P.reaction_cand(AD, {"sequences": [[R["jee_p4_socl2"]], [R["jee_p4_so2cl2"]]]})[0]

    def check(self, *options, labels=None):
        q = {"stem": "s", "format": "respectively", "labels": labels or {"X": "PCl3", "Y": "PCl5"},
             "options": [{"species": {"X": x, "Y": y}} for x, y in options]}
        return IQ.evaluate(self.c, q)

    def test_the_right_pair_is_the_key_and_code_prints_it(self):
        res, probs = self.check(("PCl5", "PCl5"), ("PCl3", "PCl5"), ("PCl3", "PCl3"), ("PCl5", "PCl3"))
        self.assertEqual((probs, res.answer, res.options[1]), ([], "B", "PCl₃, PCl₅"))

    def test_what_is_sent_back(self):
        good = [("PCl3", "PCl5"), ("PCl5", "PCl5"), ("PCl3", "PCl3")]
        self.assertTrue(any("the same" in p for p in self.check(*good, good[1])[1]))
        self.assertTrue(any("must give PCl5 for X" in p for p in self.check(good[0], good[2], ("PCl3", "POCl3"), ("P4O10", "PCl5"))[1]))
        self.assertTrue(any("needs one species" in p for p in self.check(*good, ("PCl5", "PCl3"), labels={"X": "PCl3"})[1]))

    def test_the_options_decide_how_hard_it_is(self):
        """The author, 2027-01-02: "options will play a big role in making question tough"."""
        glance = self.check(("PCl3", "PCl5"), ("PCl5", "PCl5"), ("PCl3", "PCl3"), ("NaCl", "PCl5"))[1]
        self.assertTrue(any("NaCl is neither" in p for p in glance))
        alone = self.check(("PCl3", "PCl5"), ("PCl5", "PCl5"), ("PCl5", "PCl3"), ("POCl3", "PCl3"))[1]
        self.assertTrue(any("finds X alone" in p for p in alone))

    def test_two_products_with_few_facts_are_asked_so(self):
        few = {**self.c, "_props": {}}
        with mock.patch.object(models, "ask_json", lambda *a, **k: {"system": "s", "hidden": {}, "format": "msq"}):
            self.assertEqual(IQ.design_question("x", few)["format"], "respectively")


class OwnCall(unittest.TestCase):
    def test_the_options_of_x_and_y_come_from_a_call_of_their_own(self):
        """The author, 2027-01-02: "option generation can be a completely new gemini call"."""
        c, roles, prompts = P.reaction_cand(AD, {"sequences": [[R["jee_p4_socl2"]], [R["jee_p4_so2cl2"]]]})[0], [], []

        def f(role, model, system, user, **k):
            roles.append(role)
            prompts.append(user)
            return {"options": [{"species": {"X": "PCl3", "Y": "PCl5"}}]} if role == "options" else {
                "stem": "X and Y are, respectively,", "labels": {"X": "PCl3", "Y": "PCl5"}}
        with mock.patch.object(models, "ask_json", f):
            q = IQ.write("x", c, {"format": "respectively"})
            self.assertEqual((roles, len(q["options"])), (["generator", "options"], 1))
            self.assertIn("X: right is PCl3; tempting wrong: PCl5", prompts[1])
            IQ.write("x", c, {"format": "respectively"}, previous=q, found=["respectively: two options are the same"])
            self.assertEqual(roles[2:], ["options"])                       # a good stem is not written again
            self.assertIn("two options are the same", prompts[2])
            IQ.write("x", c, {"format": "msq"})
            self.assertEqual(roles[3:], ["generator"])


class Joined(unittest.TestCase):
    """Statements that compare two products are allowed, not required."""

    def setUp(self):
        self.c = {**P.reaction_cand(AD, {"sequences": [[R["jee_xef4_o2f2"]], [R["jee_p4_socl2"]]]})[0], "_total": 3, "_exceptions": []}
        self.c["_traps"] = [{**t, "hard": True} for t in self.c["_traps"]]
        self.labels = {"X": "XeF6", "Y": "PCl3"}
        self.ox = lambda x, el, v: {"species": x, "property": f"oxidation_state:{el}", "value": v}

    def run_q(self, *rows):
        return IQ.evaluate(self.c, {"stem": "s", "format": "msq", "labels": self.labels, "options": [{"text": f"t{n}", **r} for n, r in enumerate(rows)]})

    def test_join_relation_and_sum_are_keyed_by_code(self):
        both = lambda a, b: {"join": [self.ox("X", "Xe", a), self.ox("Y", "P", b)]}
        rows = [both(6, 3), both(4, 3), {"relation": {"left": ["X", "lone_pairs"], "right": ["Y", "lone_pairs"], "is": "equal"}},
                {"sum": {"of": [["X", "oxidation_state:Xe"], ["Y", "oxidation_state:P"]], "value": 11}}]
        truth = [IQ._holds(r, lambda s, p: IQ._values(self.c, self.labels[s])[p]) for r in rows]
        self.assertEqual(truth, [True, False, True, False])
        res, probs = self.run_q(*rows)
        self.assertEqual([p for p in probs if "worth" not in p], [])

    def test_a_trap_must_change_a_statement_for_the_student_who_falls(self):
        t = next(t for t in self.c["_traps"] if t["right"] == "PCl3")
        fell = {"sum": {"of": [["X", "oxidation_state:Xe"], ["Y", "oxidation_state:P"]], "value": 11}}       # 6 + 5
        self.assertEqual(IQ._falls(self.c, self.labels, fell, t), (False, True))
        self.assertIsNone(IQ._falls(self.c, self.labels, {**fell, "sum": {**fell["sum"], "value": 20}}, t))

    def test_every_statement_depends_on_a_trap(self):
        """As in the real question on galena (4 % full marks): single facts, and nearly all turn when the gas is taken for another."""
        probs = self.run_q(self.ox("Y", "P", 3), self.ox("Y", "P", 5), {"species": "Y", "property": "identity", "value": "PCl5"}, self.ox("X", "Xe", 9))[1]
        self.assertTrue(any("statement(s) 4 stay the same" in p for p in probs), probs)
        self.assertFalse(any("remembered fact" in p for p in probs))        # one plain property is fine

    def test_designs_think_at_the_cheap_level(self):
        seen = []
        with mock.patch.object(models, "ask_json", lambda *a, **k: seen.append(k) or {"system": "s", "hidden": {}, "format": "msq"}):
            IQ.design_question("x", self.c)
        self.assertEqual((seen[0]["reasoning_effort"], models.GEMINI3_DESIGN_LEVEL), ("low", "low"))


class Levels(unittest.TestCase):
    def test_hard_is_measured_by_students(self):
        """A trap was called hard because JEE Advanced used it; 13 of 19 with results were not (2027-01-02)."""
        self.assertEqual([P.IP.level(x) for x in ("JEE Advanced 2022P1_Q4", "JEE Advanced 2024P2_Q16", "JEE Advanced 2013P2_Q30", "NCERT Class 10")],
                         ["proven", "easy", "unmeasured", "easy"])
        self.assertIn("[trap HARD, PROVEN: CuI2]", P.menu(AD))


class FirstFour(unittest.TestCase):
    """The five fixes after the first four real questions (2027-01-02)."""

    def test_no_statement_prints_the_trap(self):
        """"X is AgOH" told the student what to check (fourth run, 2027-01-02)."""
        c = {**P.reaction_cand(AD, {"sequences": [[R["jee_p4_socl2"]], [R["jee_i2_hno3"]]]})[0], "_total": 3, "_exceptions": ["E040"]}
        t = next(t for t in c["_traps"] if t["right"] == "PCl3")
        k, (right, _w) = next((k, v) for k, v in t["changes"].items() if k != "identity")
        rows = [{"text": "t", "species": "X", "property": "identity", "value": "PCl5"}, {"text": "t", "species": "X", "property": k, "value": right}]
        probs = IQ.evaluate(c, {"stem": "s", "format": "msq", "labels": {"X": "PCl3"}, "options": rows * 2})[1]
        said = [p for p in probs if "prints the formula" in p]
        self.assertEqual([p[:12] for p in said], ["statement 1 ", "statement 3 "])

    def test_the_designer_sees_only_questions_that_work(self):
        from core.pipeline import inorg_linked as L
        import random as rnd
        paths = [p for p in L.PATHS if p[0] in ("CuSO4", "Pb3O4")][:3]
        for path in paths:
            c = L.candidate(*path)
            ways = [(k, a, g) for k, w in L.workable(c).items() for a, told in w.items() for g in told]
            self.assertGreater(len(ways), 5)
            for k, about, g in rnd.Random(1).sample(ways, 5):
                form = {"id": g, "form": "mass"} if g else None
                self.assertIsNone(L.build(c, {"kind": k, "about": list(about), "given": form}, rnd.Random(2))[1], (k, about, g))

    def test_facts_must_be_about_the_chemistry(self):
        self.assertEqual(P.EX.fitting(["E040", "E041"], ["ZnS", "ZnO"]), ["E041"])                  # AgO out, ZnO in

    def test_shuffling_keeps_the_key(self):
        m = Matching()
        m.setUp()
        c, places = {**m.c, "_traps": [t for t in m.c["_traps"] if t["right"] != "XeF6"]}, set()
        for seed in range(12):
            m.setUp()
            res, probs = IQ.evaluate(c, IQ.shuffle(m.q, random.Random(seed)))
            self.assertEqual(probs, [])
            places.add(res.answer)
        self.assertGreater(len(places), 2)                         # one right option, in any place

    def test_what_else_is_in_the_vessel_is_told(self):
        cand = L.candidate("Cu(NO3)2", ("KI_iodine", "chlorine_water"), [])
        self.assertIn("also in the vessel: CuI", L.steps_text(cand))

    def test_the_cap_counts_calls_that_still_run(self):
        s = models.Spend()
        s.cap = 0.10
        s.add("designer", {"cost": 0.04})
        one = s.reserve("designer")                                # 0.04 spent, 0.04 running: no room for a third
        with self.assertRaises(models.CapReached):
            s.reserve("designer")
        s.release(one)
        s.reserve("designer")


class Matching(unittest.TestCase):
    """Matching lists: 9 of 167 real inorganic questions. The author, 2027-01-02: keep all four formats."""

    def setUp(self):
        self.c = P.reaction_cand(AD, {"sequences": [[R["jee_p4_socl2"]], [R["jee_p4_so2cl2"]], [R["jee_xef4_o2f2"]], [R["jee_i2_hno3"]]]})[0]
        name = lambda f: {"text": f, "property": "identity", "value": f}
        self.q = {"stem": "Match List-I with List-II.", "format": "matching", "labels": {},
                  "list1": [{"text": t, "species": s} for t, s in (("white phosphorus with SOCl₂", "PCl3"), ("white phosphorus with SO₂Cl₂", "PCl5"),
                                                                   ("XeF₄ with O₂F₂", "XeF6"), ("iodine with hot HNO₃", "HIO3"))],
                  "list2": [name("PCl5"), name("PCl3"), name("XeF6"), {"text": "iodine is +5", "property": "oxidation_state:I", "value": 5},
                            {"text": "iodine is +7", "property": "oxidation_state:I", "value": 7}],
                  "options": [{"pairs": dict(zip("PQRS", x))} for x in ((1, 2, 3, 4), (2, 1, 3, 5), (2, 1, 3, 4), (2, 2, 3, 4))]}       # every right pair twice or more

    def problems(self, **change):
        return IQ.evaluate({**self.c, "_traps": [t for t in self.c["_traps"] if t["right"] != "XeF6"]}, {**self.q, **change})

    def test_code_keys_and_prints_it(self):
        res, probs = self.problems()
        self.assertEqual((probs, res.answer, res.options[2]), ([], "C", "P → 2; Q → 1; R → 3; S → 4"))
        text = IQ.full_stem(self.q, res)
        self.assertIn("List-I\n(P) white phosphorus with SOCl₂", text)
        self.assertIn("(5) iodine is +7", text)

    def test_what_is_sent_back(self):
        two = [{"text": "x", "property": "identity", "value": "PCl3"}] + self.q["list2"][1:]
        for change, word in (({"list2": self.q["list2"][:4]}, "needs 4 entries"), ({"list2": two}, "must fit exactly one"),
                             ({"list1": [{"text": "PCl₃ itself", "species": "PCl3"}, *self.q["list1"][1:]]}, "say how it is made"),
                             ({"options": [self.q["options"][0]] * 4}, "the same"),
                             ({"options": [{"pairs": dict(zip("PQRS", x))} for x in ((2, 1, 3, 4), (1, 2, 3, 4), (1, 1, 3, 5), (1, 2, 3, 5))]},
                              "finds P alone"),
                             ({"options": [{"pairs": dict(zip("PQRS", x))} for x in ((2, 1, 3, 4), (1, 2, 3, 4), (2, 2, 3, 4), (1, 1, 3, 4))]},
                              "pair S with its tempting wrong entry 5")):
            self.assertTrue(any(word in p for p in self.problems(**change)[1]), word)

    def test_ag_is_not_named_by_agno3(self):
        """First real matching draft, 2027-01-02: refused since "AgNO₃" was read as naming the hidden Ag."""
        c = {"nodes": ["AgNO3", "Ag"], "_path": [{"to": "Ag"}], "_props": {}, "_traps": []}
        q = {"list1": [{"text": "warmed with AgNO₃", "species": "Ag"}] * 4, "list2": [{"text": "Ag", "property": "identity", "value": "Ag"}] * 5}
        self.assertFalse(any("say how it is made" in p for p in IQ._match(c, q, {}, [], [], [])))

    def test_these_formats_need_no_exception_but_strong_traps(self):
        f, _ = ask([{"kind": "reaction", "sequences": [[R["jee_p4_socl2"]], [R["jee_p4_so2cl2"]], [R["jee_i2_hno3"]], [R["jee_xef4_o2f2"]]], "facts": []}])
        with mock.patch.object(models, "ask_json", f):
            (_k, c), = P.picks(_adapter())
        say = lambda fmt: lambda *a, **k: {"system": "s", "hidden": {}, "format": fmt}
        for fmt in ("matching", "respectively"):
            with mock.patch.object(models, "ask_json", say(fmt)):
                self.assertEqual(IQ.design_question("x", c)["format"], fmt)
                self.assertEqual(IQ.design_question("x", {**c, "_weight": 1, "_exceptions": ["E040"]})["format"], "msq")


class Weight(unittest.TestCase):
    def test_an_exception_counts_as_a_trap(self):
        easy = next(i for i, r in P.EX.POOL.items() if r.get("easy"))
        hard = next(i for i, r in P.EX.POOL.items() if not r.get("easy"))
        self.assertEqual(P.EX.worth([easy, hard]), 1.5)
        f, _ = ask([XE])
        with mock.patch.object(models, "ask_json", f):
            c = P.picks(_adapter())[0][1]
        self.assertEqual(c["_total"], c["_weight"] + P.EX.worth(["E094"]))


class Two(unittest.TestCase):
    """The author, 2027-01-02: with exceptions counted, the traps of a question add up to at least 2.5, one hard trap of a reaction and one exception among them."""

    def test_a_light_pick_is_refused_with_its_total(self):
        light = {"kind": "reaction", "sequences": [[R["S_to_SO2_s"]]], "facts": []}
        f, _ = ask([light])
        with mock.patch.object(models, "ask_json", f):
            self.assertEqual(P.picks(_adapter()), [])
        self.assertTrue(all("worth" in w for w in P.picks.refused), P.picks.refused)

    def test_a_long_question_needs_only_its_hard_trap(self):
        """The author, 2027-01-02: no 2.5 for long questions, since their statements P, Q, R were loose."""
        f, _ = ask([{**LINKED, "facts": []}])
        with mock.patch.object(models, "ask_json", f):
            (kind, c), = P.picks(_adapter())
        self.assertEqual((kind, c["_linked"]["exceptions"]), ("linked", []))
        self.assertTrue(all(len(x[1]) >= 3 for x in P._sequences().values()))

    def test_a_colour_must_not_tell_the_product(self):
        from core.pipeline import inorg_linked as L
        c = P.linked_cand(LINKED)[0]
        ask_ = L.build(c, {"kind": "mass", "about": ["product_3"], "given": {"id": "start", "form": "mass"}}, random.Random(1))[0]
        c["_linked"]["ask"] = ask_
        said = lambda stem: any("leave the colour out" in p for p in L.evaluate(c, {"hidden": {"X": "KMnO4"}}, {"stem": stem}))
        self.assertTrue(said("It is filtered, and a purple salt X is isolated. The mass is ____."))
        named_a = {"hidden": {"A": "KMnO4"}}                                     # the seventh run called it A
        probs = lambda stem: [p for p in L.evaluate(c, named_a, {"stem": stem}) if "leave the colour out" in p]
        self.assertTrue(probs("the filtrate containing a purple salt A is used. The mass is ____."))
        self.assertFalse(probs("A green gas is led in. The mass is ____."))
        self.assertFalse(said("A brown solution containing X and a white solid Y form. The mass is ____."))

    def test_easy_traps_alone_are_refused_whatever_their_number(self):
        traps = IQ._traps(AD)
        easy, seen = [], set()
        for i, e in P._reactions(AD).items():                 # four easy traps: worth 2, still basic
            if e["id"] in traps and not any(t["hard"] for t in traps[e["id"]]) and not {e["from"], e["to"]} & seen and len(easy) < 4:
                easy.append([i])
                seen |= {e["from"], e["to"]}
        f, _ = ask([{"kind": "reaction", "sequences": easy, "facts": []}])
        with mock.patch.object(models, "ask_json", f):
            self.assertEqual(P.picks(_adapter()), [])
        self.assertIn("worth 2, at least 2.5" , P.picks.refused[0])

    def test_a_hard_reaction_trap_and_an_exception_are_both_needed(self):
        hard = [i for i, r in P.EX.POOL.items() if not r.get("easy")]
        traps = IQ._traps(AD)
        soft = next(i for i, e in P._reactions(AD).items() if e["id"] in traps and not any(t["hard"] for t in traps[e["id"]]))
        light = {"kind": "reaction", "sequences": [[R["jee_p4_socl2"]], [R["jee_p4_so2cl2"]]], "facts": []}
        f, _ = ask([{"kind": "reaction", "sequences": [[soft]], "facts": hard}, light])
        with mock.patch.object(models, "ask_json", f):
            self.assertEqual(P.picks(_adapter()), [])
        self.assertIn("a HARD trap in its reactions", P.picks.refused[0])
        self.assertIn("worth 1.5, at least 2.5", P.picks.refused[1])

    def test_what_the_written_question_uses_is_counted(self):
        c = {**P.reaction_cand(AD, XE)[0], "_total": 3, "_exceptions": ["E040"]}
        t = c["_traps"][0]
        k, (v, _w) = next(iter(t["changes"].items()))
        rows = [{"text": "t", "species": t["right"], "property": k, "value": v}] * 3 + [{"exception": "E040", "version": "false"}]
        probs = IQ.evaluate(c, {"stem": "s", "format": "msq", "labels": {}, "options": rows})[1]
        self.assertTrue(any("no statement turns on" in p for p in probs))
        one = {**c, "_traps": [x for x in c["_traps"] if x["right"] == t["right"]], "_total": 3}
        easy = next(i for i, r in P.EX.POOL.items() if r.get("easy"))
        one["_exceptions"], rows[3] = [easy], {"exception": easy, "version": "false"}
        self.assertTrue(any("2.5 are needed" in p for p in IQ.evaluate(one, {"stem": "s", "format": "msq", "labels": {}, "options": rows})[1]))


class Run(unittest.TestCase):
    """The author, 2027-01-02: "let gemini choose". A normal run must never fall back to picking in code."""

    def run_with(self, replies):
        f, calls = ask(*replies)
        ad = _adapter()
        ad.config["output_file"] = "no such file"
        seen = []
        bb = SimpleNamespace(tried_edges=lambda: [], start_chain=lambda c: seen.append(c), note=lambda *a, **k: None, current={"rounds": 0})
        never = mock.Mock(side_effect=AssertionError("code picked"))
        with mock.patch.object(models, "ask_json", f), mock.patch.object(IQ, "draw", never), mock.patch.object(L, "draw", never), \
                mock.patch("core.pipeline.inorg_exceptions.offer", never), mock.patch.object(IQ, "MAX_DRAWS", 2), \
                mock.patch.object(IQ, "check_products", lambda c: [{"edge": "x", "graph": "a", "checker": "error: stop here"}]), \
                mock.patch.object(L, "check", lambda c: [{"edge": "x", "graph": "a", "checker": "error: stop here"}]):
            out = IQ.run(ad, None, bb, lambda *a: None, rng=random.Random(1))
        never.assert_not_called()
        return out, seen, calls

    def test_gemini_picks_by_default_and_code_never_does(self):
        self.assertTrue(IQ.GEMINI_PICKS)
        _out, seen, calls = self.run_with([[XE, LINKED]])
        self.assertEqual(len(seen), 2)
        self.assertEqual([c[0] for c in calls], ["picker"])

    def test_when_gemini_gives_nothing_the_run_stops_instead(self):
        out, seen, calls = self.run_with([[], []])
        self.assertEqual((out["status"], seen, len(calls)), ("none", [], 2))


class Identity(unittest.TestCase):
    def test_a_statement_may_say_what_x_is(self):
        """Where no fact tells right from wrong: "X is CuCl" (the molar mass was dull)."""
        ad = _adapter()
        t = next(t for ts in IQ._traps(ad).values() for t in ts if "identity" in t["changes"])
        self.assertEqual(t["changes"]["identity"], (t["right"], t["wrong"]))
        c = {"nodes": ["A", t["right"]], "_props": {t["right"]: {"identity": t["right"]}}, "_traps": [t]}
        rows = [{"text": "t", "species": "X", "property": "identity", "value": v} for v in (t["right"], t["wrong"], t["wrong"], t["wrong"])]
        res, probs = IQ.evaluate(c, {"stem": "s", "format": "msq", "labels": {"X": t["right"]}, "options": rows})
        self.assertEqual((probs, res.answer), ([], "A"))


if __name__ == "__main__":
    unittest.main()
