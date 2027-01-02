"""Option questions whose options are separate reactions (core/pipeline/inorg_options.py). Offline.
Run: python -m unittest tests.test_inorg_options"""

import itertools
import os
import random
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import models                                  # noqa: E402
from core.pipeline import inorg_options as O            # noqa: E402
from core.pipeline import inorg_pick as P               # noqa: E402
from core.pipeline import inorg_products as IP          # noqa: E402
from core.pipeline import inorg_qfirst as IQ            # noqa: E402
from subject_config import get_subject_config           # noqa: E402

AD = SimpleNamespace(config=get_subject_config("inorganic"), subject="inorganic")
G = O.groups(AD)
CU = next(q for q, g in G.items() if g[:2] == ("magnetism", "paramagnetic"))


def four(q):
    """The first four reactions of a group that make a question."""
    rs = G[q][2]
    for c in itertools.combinations(sorted(rs, key=lambda i: -rs[i][1]), 4):
        cand, _why = O.candidate(AD, {"group": q, "reactions": list(c)})
        if cand:
            return list(c), cand
    return None, None


def draft(cand, **change):
    rows = [{"n": n, "text": f"{IP._reaction(e)}"} for n, e in enumerate(cand["_path"], 1)]
    return {"stem": "In which of these reactions is the metal in the product paramagnetic?", "format": "msq", "options": rows, **change}


class Options(unittest.TestCase):
    def test_every_option_turns_for_the_student_who_falls(self):
        """The truth is that of the right product; the tempting wrong one says the opposite."""
        for kind, value, rs in G.values():
            self.assertEqual({t for t, _, _ in rs.values()}, {True, False})
            for truth, _hard, t in rs.values():
                if kind == "forms":
                    self.assertEqual(value, t["right"] if truth else t["wrong"])
                else:
                    pairs = [(str(a), str(b)) for k, (a, b) in t["changes"].items() if O._asked(k) == kind]
                    self.assertTrue(any((a if truth else b) == value and a != b for a, b in pairs), (kind, value, pairs))

    def test_what_gemini_may_take(self):
        ids, cand = four(CU)
        self.assertGreaterEqual(cand["_total"], IQ.MIN_TOTAL)
        self.assertEqual(cand["_exceptions"], [])                         # no loose facts
        rs = G[CU][2]
        easy = [i for i in rs if not rs[i][1]]
        light = next(list(c) for c in itertools.combinations(easy, 4) if len({rs[i][0] for i in c}) == 2)
        for reactions, word in ((ids[:3], "needs 4"), (ids[:3] + ["R9999"], "needs 4"), (light, "are HARD")):
            self.assertIn(word, O.candidate(AD, {"group": CU, "reactions": reactions})[1])
        self.assertIn("not an id", O.candidate(AD, {"group": "Q999", "reactions": ids})[1])
        self.assertIn("earlier question", O.candidate(AD, {"group": CU, "reactions": ids}, tried=[cand["edges"]])[1])

    def test_groups_short_of_hard_traps_wait_and_are_not_removed(self):
        ready = O.ready(AD)
        self.assertLess(len(ready), len(G))
        self.assertIn(("forms", "Al(OH)3"), [g[:2] for g in G.values()])                    # one hard trap: kept, not offered
        self.assertNotIn(("forms", "Al(OH)3"), [g[:2] for g in ready.values()])
        self.assertTrue(all(sum(h for _, h, _ in g[2].values()) >= 2 for g in ready.values()))

    def test_labels_and_wording_found_by_the_check_of_2027_01_02(self):
        traps = IQ._traps(AD)
        for i in ("MnO2_to_K2MnO4_mno", "Sn_to_SnCl2_sn"):                                  # 7 % and under 1 % in the real questions
            self.assertTrue(all(t["hard"] for t in traps[i]), i)
        self.assertEqual(IP.level("concept book P_066; JEE Advanced 2021 P2 Q9 (2021P2_Chem_Q9)"), "proven")
        self.assertIsNone(IP.student_result("2025P2_Q14"))                                  # a copy of paper 1 with the results of another question
        said = {e["id"]: IP._reaction(e) for e in P._reactions(AD).values()}
        self.assertNotIn("NaBO₃", said["Cr3+_to_CrO42-_hoalkaline"])                        # alternatives are not a mixture
        self.assertNotIn("PbO₂", said["Mn2+_to_MnO4-_nabio"])

    def test_questions_do_not_repeat_themselves(self):
        """Three trial runs gave nearly the same question on Cr, Cu, Co and Mn (2027-01-02)."""
        ids, cand = four(CU)
        edges = cand["edges"]
        self.assertIsNotNone(O.candidate(AD, {"group": CU, "reactions": ids}, tried=[(edges[0], "a", "b", "c")])[0])       # one may come again
        self.assertIn("earlier question", O.candidate(AD, {"group": CU, "reactions": ids}, tried=[(edges[0], edges[1], "b", "c")])[1])
        pick = {"kind": "options", "group": CU, "reactions": ids, "why_hard": "w"}
        prompts = []
        with mock.patch.object(models, "ask_json", lambda r, m, s, user, **k: prompts.append(user) or {"questions": [pick, pick]}):
            self.assertEqual(len(P.picks(AD)), 1)                                        # nor twice in one reply
            self.assertEqual(len(P.picks(AD, tried=[tuple(edges)])), 0)
        self.assertNotIn("Reactions of earlier questions", prompts[0])
        self.assertIn(f"set by set: {', '.join(ids)}.", prompts[1])

    def test_every_set_on_the_list_can_be_used(self):
        """Gemini broke a rule in 9 of its 15 sets; now it chooses among all that keep them (2027-01-02)."""
        _ids, cand = four(CU)
        for tried in ((), [tuple(cand["edges"])]):
            listed = O.sets(AD, tried)
            self.assertGreater(len(listed), 100)
            for o in random.Random(3).sample(list(listed), 60):
                q, ids = listed[o]
                self.assertIsNone(O.candidate(AD, {"group": q, "reactions": list(ids)}, tried=tried)[1], (o, q, ids))
        self.assertFalse([1 for _q, ids in listed.values() if len({O._reactions(AD)[i]["id"] for i in ids} & set(cand["edges"])) > O.SHARED])

    def test_none_that_keeps_the_rules_is_left_out(self):
        rs, listed = G[CU][2], {frozenset(ids) for q, ids in O.sets(AD).values() if q == CU}
        for ids in random.Random(4).sample(list(itertools.combinations(rs, 4)), 250):
            self.assertEqual(O.candidate(AD, {"group": CU, "reactions": list(ids)})[0] is not None, frozenset(ids) in listed, ids)

    def test_every_group_on_the_list_can_make_a_question(self):
        """"Sn is +4" stood on the list and could not: Gemini lost a pick on it (2027-01-02)."""
        for q in O.ready(AD):
            self.assertIsNotNone(four(q)[1], G[q][:2])
        tin = ("oxidation_state:Sn", "4")
        self.assertIn(tin, [g[:2] for g in G.values()])                                     # kept, waiting
        self.assertNotIn(tin, [g[:2] for g in O.ready(AD).values()])

    def test_xef6_says_how_far_it_is_hydrolysed(self):
        said = {e["to"]: IP._reaction(e) for e in O._reactions(AD).values() if e["from"] == "XeF6"}
        self.assertIn("complete hydrolysis", said["XeO3"])
        self.assertIn("limited water", said["XeOF4"])

    def test_the_product_must_be_clear(self):
        """Cu with dilute HNO3 gives NO and Cu(NO3)2: "which give NO" is clear, "N in the product" is not (Luna's check, 2027-01-02)."""
        by = {e["id"]: (i, e) for i, e in O._reactions(AD).items()}
        for edge in ("jee_hno3_cu_dil", "jee_hno3_pbs", "jee_h3po3_heat", "jee_clo_heat"):
            i, e = by[edge]
            self.assertTrue(IP.unclear(e), edge)
            self.assertEqual({g[0] for g in G.values() if i in g[2]} - {"forms"}, set(), edge)
            self.assertIn("two products", P.reaction_cand(AD, {"sequences": [[i]]})[1])
        self.assertIn(by["jee_hno3_cu_dil"][0], next(g for g in G.values() if g[:2] == ("forms", "NO"))[2])
        self.assertFalse(IP.unclear(by["jee_sncl2_cucl2"][1]))                                # CuCl holds no tin
        said = {"products": [{"n": 1, "formula": "NO", "charge": 0, "others": ["Cu(NO3)2"]}]}
        ion = {"products": [{"n": 1, "formula": "[PtF6]", "charge": -1, "others": []}]}
        with mock.patch.object(models, "ask_json", lambda *a, **k: said):
            self.assertTrue(IQ.check_products({"_path": [by["jee_hno3_cu_dil"][1]]}))
            self.assertFalse(IQ.check_products({"_path": [by["jee_hno3_cu_dil"][1]], "_known": True}))
        with mock.patch.object(models, "ask_json", lambda *a, **k: ion):
            self.assertFalse(IQ.check_products({"_path": [by["jee_ptf6_o2"][1]]}))
            self.assertTrue(IQ.check_products({"_path": [by["jee_cl2_f2_excess"][1]]}))           # and nothing else passes for it

    def test_the_key_is_codes_and_follows_the_options(self):
        _ids, cand = four(CU)
        q = draft(cand)
        res, probs = IQ.evaluate(cand, q)
        self.assertEqual(probs, [])
        self.assertEqual(res.answer, "".join("ABCD"[k] for k, x in enumerate(cand["_truth"]) if x))
        q["options"] = q["options"][::-1]
        self.assertEqual(IQ.evaluate(cand, q)[0].answer, "".join("ABCD"[k] for k, x in enumerate(cand["_truth"][::-1]) if x))
        self.assertIn("Choose all the correct options.", IQ.full_stem(q, res))

    def test_no_product_is_printed_and_nothing_left_out(self):
        _ids, cand = four(CU)
        e = cand["_path"][0]
        q = draft(cand)
        q["options"][0] = {"n": 1, "text": f"{IP._reaction(e)} to give {e['to']}"}
        self.assertTrue(any("has to work it out" in p for p in IQ.evaluate(cand, q)[1]))
        self.assertTrue(O._named("CrO₄²⁻ forms", "CrO4"))                  # an ion is seen through its charge
        self.assertEqual(O._formulas("Cr³⁺, H₂O₂ (alkaline), S₂O₃²⁻, K₄[Fe(CN)₆]"), {"H2O2", "S2O3", "K4[Fe(CN)6]"})
        q["options"][0] = {"n": 1, "text": "it is treated with a reagent"}
        self.assertTrue(any("leaves out" in p for p in IQ.evaluate(cand, q)[1]))
        q["options"][0] = {"n": 2, "text": "twice the same"}
        self.assertTrue(any("exactly one option" in p for p in IQ.evaluate(cand, q)[1]))

    def test_from_gemini_s_pick_to_the_question(self):
        ids, cand = four(CU)
        roles = []

        def f(role, model, system, user, **k):
            roles.append((role, model))
            if role == "picker":
                self.assertIn(f"\n{CU}: the metal in the product is paramagnetic\n  right:", user)
                o = next(o for o, x in O.sets(AD).items() if x[0] == CU and set(x[1]) == set(ids))
                self.assertIn(f"{o} {' '.join(O.sets(AD)[o][1])}", user)
                return {"questions": [{"kind": "options", "set": o, "why_hard": "w"}]}
            return draft(cand)
        with mock.patch.object(models, "ask_json", f):
            (kind, c), = P.picks(AD)
            d = IQ.design_question("x", c)
            q = IQ.write("x", c, d)
        res, probs = IQ.evaluate(c, q)
        self.assertEqual((kind, d["format"], probs), ("options", "msq", []))
        self.assertEqual(roles, [("picker", models.DESIGNER), ("options", models.DESIGNER)])
        from core.pipeline.qf_design import design_problems
        self.assertFalse(design_problems(d, "inorganic"))
        self.assertEqual({r["n"]: "ABCD"[k] in res.answer for k, r in enumerate(q["options"])}, dict(enumerate(c["_truth"], 1)))

    def test_every_group_can_be_worded_from_its_own_lines(self):
        """The check must not refuse the plain wording of the stored reaction."""
        for q, (kind, value, _rs) in G.items():
            _ids, cand = four(q)
            if cand is None:
                continue
            probs = IQ.evaluate(cand, draft(cand, stem=f"For which is this so: {O.means(kind, value)}?"))[1]
            self.assertEqual([p for p in probs if "real question" not in p], [], (q, kind, value))


if __name__ == "__main__":
    unittest.main()
