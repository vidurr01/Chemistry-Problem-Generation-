"""Inorganic question-first flow (core/pipeline/inorg_qfirst.py): the graph-walk draw, claims decided by code,
and one run end to end with scripted models. Offline. Run: python -m unittest tests.test_inorg_qfirst"""

import json
import os
import random
import sys
import tempfile
import unittest
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core import dedup, models                                  # noqa: E402
from core.engine.inorganic import species as S                  # noqa: E402
from core.pipeline import inorg_qfirst as IQ, queues            # noqa: E402
from subject_config import get_subject_config                   # noqa: E402

CFG = get_subject_config("inorganic")


def _adapter():
    return SimpleNamespace(config=dict(CFG, display_name="Inorganic Chemistry"), subject="inorganic")


def _cand_with(sid_pred):
    """A real drawn chain whose products include a species matching sid_pred."""
    ad, rng = _adapter(), random.Random(0)
    for _ in range(3000):
        c = IQ.draw(ad, rng)
        hits = [s for s in c["_props"] if sid_pred(s, c["_props"][s])]
        ends = {t["right"] for t in c["_traps"]}                # one trapped product, which the tests' claims are about
        if len(ends) == 1 and ends <= set(hits) and sum(IQ.n_facts(p) for p in c["_props"].values()) >= 4 and any(
                k.startswith("oxidation_state:") for t in c["_traps"] for k in t["changes"]):
            return c, next(iter(ends))
    raise AssertionError("no such chain")


class Draw(unittest.TestCase):
    def test_an_official_jee_key_outranks_a_checker_that_falls_into_the_trap(self):
        G = IQ._graph(_adapter())["edges"]
        say = lambda f, q: lambda *a, **k: {"products": [{"n": 1, "formula": f, "charge": q}]}
        jee, other = G["[HXeO4]-_to_[XeO6]4-_hxeo"], G["S_to_SO2_s"]
        for edge, formula, charge, refused in ((jee, "XeO4", -2, False), (jee, "XeO3", 0, True), (other, "SO3", 0, True)):
            with mock.patch.object(models, "ask_json", say(formula, charge)):
                self.assertEqual(bool(IQ.check_products({"_path": [edge]})), refused, formula)

    def test_two_easy_traps_are_worth_one_hard_one(self):
        """The author, 2027-01-02. An easy trap never stands alone: a second reaction, or an exception, comes with it."""
        adapter = SimpleNamespace(config=dict(CFG), subject="inorganic")
        pairs = alone = 0
        for seed in range(120):
            c = IQ.draw(adapter, random.Random(seed))
            ends = {}
            for t in c["_traps"]:
                ends[t["right"]] = ends.get(t["right"], False) or t["hard"]
            self.assertEqual(c["_weight"], sum(1 if hard else 0.5 for hard in ends.values()))
            if c["_weight"] < IQ.MIN_WEIGHT:                  # no related second reaction: it has room for an exception
                alone += 1
                self.assertGreaterEqual(sum(IQ.n_facts(p) for p in c["_props"].values()), IQ.STATEMENT_FACTS)
            pairs += not any(ends.values()) and len(ends) == 2
        self.assertTrue(pairs)
        self.assertLess(alone, 30)
        with mock.patch.object(models, "ask_json", lambda *a, **k: {"system": "s", "hidden": {}, "format": "identify"}):
            easy = {**c, "_weight": 0.5, "_exceptions": ["E040"], "_props": {"X": {f"oxidation_state:{x}": 1 for x in ("Cu", "N", "S", "P")}}}
            self.assertEqual(IQ.design_question("x", easy)["format"], "msq")

    def test_a_used_trap_comes_back_less(self):
        """Problem 12: a trap came back with another chain around it."""
        from core.pipeline import inorg_linked as L
        adapter = SimpleNamespace(config=dict(CFG), subject="inorganic")
        rng, tried, seen = random.Random(1), [], []
        for _ in range(25):
            c = IQ.draw(adapter, rng, tried=tried)
            tried.append(tuple(c["edges"]))
            seen += {t["right"] for t in c["_traps"]}
        self.assertLessEqual(max(seen.count(x) for x in seen), 3)
        key = next(iter(L.TRAPS_OF))
        self.assertEqual(set(IQ.trap_uses(adapter, [key])), {t["right"] for t in L.TRAPS_OF[key]})      # linked ones count too

    def test_blocked_edges_never_drawn(self):
        """Wrong and condition-dependent edges (graph audit of 2026-11-24) are gone for both paths."""
        blocked = IQ.blocked_edges()
        self.assertIn("Na_to_Na2O_na", blocked)
        self.assertEqual(len(blocked), 29)          # + SOCl2_to_H2SO3_socl (graph audit 2026-11-26)
        g = IQ._graph(_adapter())
        self.assertFalse(blocked & set(g["edges"]))
        self.assertFalse(blocked & {e["id"] for es in g["out"].values() for e in es})

    def test_chains_are_connected_and_askable(self):
        ad, rng = _adapter(), random.Random(1)
        for _ in range(30):
            c = IQ.draw(ad, rng)
            sequences = c["description"].split(" | ")
            for s in sequences:
                self.assertTrue(IQ.CHAIN_MIN <= s.count(" → ") <= IQ.CHAIN_MAX)
            self.assertEqual(sum(a["to"] != b["from"] for a, b in zip(c["_path"], c["_path"][1:])), len(sequences) - 1)
            self.assertEqual(len(c["nodes"]), len(set(c["nodes"])))    # a species of one sequence would give another away
            self.assertTrue(c["_props"])                           # something code can compute
            self.assertTrue(all(p for p in c["_props"].values()))

    def test_two_product_reactions_are_never_drawn(self):
        """XeF4 + H2O gives Xe and XeO3, so "the product containing Xe" has two answers (the stage-by-stage check of 2027-01-01)."""
        ad, rng = _adapter(), random.Random(2)
        for _ in range(400):
            c = IQ.draw(ad, rng)
            self.assertFalse([e["id"] for e in c["_path"] if e["others"]], c["description"])

    def test_single_reactions_count_and_the_trap_is_in_the_last_step(self):
        """Of 75 real inorganic questions 12 use a chain of two or more reactions; and a trap in the middle of a chain is given
        away by the next step ("X over Pt with O2")."""
        ad, rng, sizes = _adapter(), random.Random(8), set()
        for _ in range(300):
            c = IQ.draw(ad, rng)
            sizes |= {s.count(" → ") for s in c["description"].split(" | ")}
            self.assertEqual({t["right"] for t in c["_traps"]}, {s.split(" → ")[-1] for s in c["description"].split(" | ")})
        self.assertIn(1, sizes)
        self.assertTrue(sizes & {2, 3, 4})

    def test_the_approved_traps_are_used(self):
        """docs/inorg_traps_to_review.md: confirmed by a trusted source (JEE and NCERT first), which is saved with each."""
        from core.pipeline import inorg_products as IP
        found = {(t["right"], t["wrong"]) for _p, _n, ts in IQ._chains(_adapter()) for t in ts}
        for pair in (("H2SO4", "SO2"), ("H3PO3", "H3PO4"), ("NaNO2", "NO2"), ("SnCl2", "SnCl4"), ("FeCl2", "FeCl3"),
                     ("CO", "CO2"), ("Fe2O3", "FeO"), ("H2SO4", "H2SO3"), ("K2MnO4", "MnO2")):
            self.assertIn(pair, found)
        new = [v for v in IP._load_variants()["naive_for_graph_edges"].values() if "source" in v]
        self.assertEqual(len(new), 13)                                                # PCl3 is in the graph twice
        # kept out by the reviewer, 2026-11-26, for its open conditions; back with exact ones (fix_cu2s_roast)
        self.assertNotIn("Cu2S_to_Cu2O_cus", IQ._traps(ad) if "ad" in locals() else IQ._traps(_adapter()))

    def test_jee_advanced_traps_are_connected(self):
        """Problem 8 (2027-01-02): 32 rules from real papers were used by lists and statements only, not by reactions."""
        from core.pipeline import inorg_products as IP
        ad = _adapter()
        ends = {p[-1]["id"]: ts for p, _n, ts in IQ._chains(ad)}
        from core.pipeline import inorg_linked as L
        steps = {(s["from"], s["to"]) for s in L.STEPS.values() if "wrong" in s}
        linked = {i for i, e in IQ._graph(ad)["edges"].items() if (e["from"], e["to"]) in steps}      # where no fact tells the two products apart
        self.assertEqual(IP.hard_traps() - set(ends) - linked, set())
        self.assertTrue(all(t["hard"] for i in IP.hard_traps() & set(ends) for t in ends[i]))
        found = {(t["right"], t["wrong"]): t["hard"] for ts in ends.values() for t in ts}
        for pair in (("CuI", "CuI2"), ("N2O5", "NO2"), ("XeF6", "XeOF2")):
            self.assertTrue(found[pair], pair)
        for pair in (("HBrO3", "HBrO4"), ("KIO3", "I2"), ("PCl3", "PCl5")):
            self.assertFalse(found[pair], pair)                         # 31 to 36 % of students got their questions right: not hard
        self.assertFalse(found[("Fe2O3", "FeO")])                       # kept, as an easy one
        self.assertTrue(all(r["source"].startswith(("JEE Advanced 20", "JEE Main 20", "concept book")) for r in IP.trap_reactions()))

    def test_hard_traps_come_more_often_and_easy_ones_stay(self):
        """The author, 2027-01-02: keep every easy trap, with less weight."""
        import collections
        ad, rng, got, sizes = _adapter(), random.Random(9), collections.Counter(), set()
        every = {(t["right"], t["wrong"], t["hard"]) for _p, _n, ts in IQ._chains(ad) for t in ts}
        for n in range(3000):                       # 45 hard traps since 2027-01-02, one of them in 1 of 600 draws: until each has come
            if n >= 900 and not {t for t in every if t[2]} - set(got):
                break
            c = IQ.draw(ad, rng)
            sizes.add(c["description"].count(" | ") + 1)
            got.update({(t["right"], t["wrong"], t["hard"]) for t in c["_traps"]})
        self.assertEqual(sizes, {1, 2, 3})
        self.assertGreater(len(got), 0.65 * len(every))                  # those that only the formula shows are rare (PLAIN_CHANCE)
        self.assertEqual({t for t in every if t[2]} - set(got), set())
        mean = lambda hard: sum(n for (*_, h), n in got.items() if h == hard) / sum(h == hard for *_, h in every)
        self.assertGreater(mean(True), 1.2 * mean(False))

    def test_more_traps_are_preferred_and_their_reactions_belong_together(self):
        """The author, 2027-01-02: the traps add up to at least one hard one, and more are preferred."""
        import collections
        ad, rng, sizes = _adapter(), random.Random(12), collections.Counter()
        for _ in range(300):
            c = IQ.draw(ad, rng)
            last = [e for e, nxt in zip(c["_path"], [*c["_path"][1:], None]) if nxt is None or nxt["from"] != e["to"]]
            sizes[len(last)] += 1
            for e in last if len(last) > 1 else ():
                self.assertTrue(any(IQ._theme(e) & IQ._theme(o) or e["chapter"] == o["chapter"] for o in last if o is not e), c["description"])
        self.assertGreater(sizes[3], sizes[1])
        self.assertGreater(sizes[2] + sizes[3], 200)

    def test_every_trap_decides_a_statement(self):
        ad = _adapter()
        c = next(c for c in (IQ.draw(ad, random.Random(n)) for n in range(50)) if len({t["right"] for t in c["_traps"]}) == 2)
        one, two = list(dict.fromkeys(t["right"] for t in c["_traps"]))
        k = next(iter(c["_traps"][0]["changes"]))
        rows = [{"text": "t", "species": one, "property": k, "value": "x"}] * 4
        probs = IQ.evaluate(c, {"stem": "s", "format": "msq", "labels": {}, "options": rows})[1]
        self.assertTrue(any(f"no statement turns on the trapped product {two}" in p for p in probs))
        self.assertFalse(any(f"no statement turns on the trapped product {one}" in p for p in probs))

    def test_two_traps_meet_only_once(self):
        ad, rng = _adapter(), random.Random(3)
        first = next(c for c in (IQ.draw(ad, rng) for _ in range(50)) if " | " in c["description"])
        ends = {t["right"] for t in first["_traps"]}
        for _ in range(200):
            again = IQ.draw(ad, rng, tried=[first["edges"]])
            self.assertLessEqual(len({e["id"] for e in again["_path"] if e["to"] in ends and e["id"] in first["edges"]}), 1)

    def test_few_facts_means_asking_for_the_product(self):
        """NaNO3 -> NaNO2 has one fact: four statements about it would be one fact four times."""
        ad, rng, seen = _adapter(), random.Random(5), []
        path, nodes, traps = next(c for c in IQ._chains(ad) if c[1] == ["NaNO3", "NaNO2"])
        few = {"_path": path, "nodes": nodes, "_traps": traps, "_props": {"NaNO2": S.askable("NaNO2")}}
        many = IQ.draw(ad, rng)

        def ask(role, model, system, user, **k):
            seen.append(user)
            return {"system": "s", "hidden": {"X": few["nodes"][-1]}, "format": "msq"}
        with mock.patch.object(models, "ask_json", ask):
            self.assertEqual(IQ.design_question("Inorganic Chemistry", few)["format"], "identify")
            self.assertEqual(IQ.design_question("Inorganic Chemistry", many)["format"], "msq")
        self.assertIn('The format must be "identify"', seen[0])
        self.assertNotIn('The format must be "identify"', seen[1])

        def q(*species):
            return {"stem": "NaNO₃ is heated to 500 °C to give a solid X. X is", "format": "identify", "labels": {"X": "NaNO2"}, "asked_label": "X",
                    "options": [{"text": s, "species": s} for s in species]}
        res, probs = IQ.evaluate(few, q("NO2", "NaNO2", "Na2O", "NaN3"))
        self.assertEqual((probs, res.answer), ([], "B"))
        _, probs = IQ.evaluate(few, q("Na3N", "NaNO2", "Na2O", "NaN3"))               # the trap is not offered
        self.assertTrue(any("NO2" in p and "option" in p for p in probs))

    def test_facts_that_follow_from_one_number_count_once(self):
        metal = {"metal_ion_d_electrons": 5, "metal_ion_unpaired": 5, "metal_ion_magnetism": "paramagnetic",
                 "metal_ion_spin_only_moment": 5.92}
        self.assertEqual(IQ.n_facts(metal), 1)
        self.assertEqual(IQ.n_facts({**metal, "oxidation_state:Mn": 2}), 2)
        self.assertEqual(IQ.n_facts({"bond_order": 2.5, "mo_unpaired": 1, "mo_magnetism": "paramagnetic"}), 2)
        self.assertEqual(IQ.n_facts({"shape": "bent", "polarity": "polar"}), 2)

    def test_every_chain_has_a_trap_that_changes_an_answer(self):
        """S -> SO2 -> H2SO4 had seven facts and nothing to fall for (the author, 2027-01-01)."""
        ad, rng, seen = _adapter(), random.Random(4), set()
        for _ in range(400):
            c = IQ.draw(ad, rng)
            self.assertTrue(c["_traps"], c["description"])
            for t in c["_traps"]:
                seen.add((t["right"], t["wrong"]))
                self.assertIn(t["right"], c["nodes"][1:])
                for k, (right, wrong) in t["changes"].items():
                    self.assertNotEqual(right, wrong)
                    self.assertEqual(right, c["_props"][t["right"]][k])          # what is asked: approved facts only
                    self.assertEqual(wrong, {**IQ._element_zero(t["wrong"]), **S.known(t["wrong"]), "identity": t["wrong"]}[k])
        self.assertIn(("NO", "N2"), {(t["right"], t["wrong"]) for _p, _n, ts in IQ._chains(ad) for t in ts})

    def test_no_trap_crowds_out_the_others(self):
        """NO, not N2, fits into more chains than any other trap; it was the only trap in 27 % of picks (2027-01-01)."""
        ad, rng, n = _adapter(), random.Random(6), 600
        got = [{(t["right"], t["wrong"]) for t in IQ.draw(ad, rng)["_traps"]} for _ in range(n)]
        kinds = set().union(*got)
        self.assertGreaterEqual(len(kinds), 45)
        self.assertLess(sum(("NO", "N2") in g for g in got) / n, 0.15)
        self.assertLess(max(sum(k in g for g in got) for k in kinds) / n, 0.15)
        used = []
        for _ in range(60):
            c = IQ.draw(ad, rng, tried=used)
            self.assertNotIn(tuple(c["edges"]), used)
            used.append(tuple(c["edges"]))
        self.assertIsNone(IQ.draw(ad, rng, bad=set(IQ._graph(ad)["edges"])))

    def test_the_designer_is_told_the_trap(self):
        ad, rng, seen = _adapter(), random.Random(4), []
        c = next(c for c in (IQ.draw(ad, rng) for _ in range(900)) if any((t["right"], t["wrong"]) == ("NO", "N2") for t in c["_traps"]))
        with mock.patch.object(models, "ask_json", lambda role, model, system, user, **k: seen.append(user) or {"impossible": "x"}):
            IQ.design_question("Inorganic Chemistry", c)
        self.assertIn("N2 instead of NO", seen[0])
        self.assertIn("paramagnetic, not diamagnetic", seen[0])

    def test_designer_and_writer_get_the_same_rules(self):
        """The writer copied "excess oxygen" from the design and wrote "bond order 2.5" next to "diamagnetic" (2027-01-01)."""
        c, seen = IQ.draw(_adapter(), random.Random(4)), []

        def ask(role, model, system, user, **k):
            seen.append(user)
            return {"impossible": "x"} if role == "designer" else {"stem": "s", "format": "msq", "options": []}
        with mock.patch.object(models, "ask_json", ask):
            IQ.design_question("Inorganic Chemistry", c)
            IQ.write_question("Inorganic Chemistry", c, {"format": "msq"})
        for prompt in seen:
            self.assertIn("must fit the tempting wrong product too", prompt)      # no "gaseous X", no "Y + NO2 gives a blue liquid"
            self.assertIn("Add no condition", prompt)
            self.assertIn("may contradict or follow from each other", prompt)
            self.assertNotIn("blue liquid", prompt)                               # an example from a chain we draw hands over the answer

    def test_other_products_are_read_from_the_source(self):
        """The graph kept one product of each reaction; the concept book has them all. Code finds every reaction on the
        hand-made list by itself, and others the list missed."""
        from core.pipeline import inorg_products as IP
        edges = IQ._graph(_adapter())["edges"]
        for i in IP._load_variants()["two_products_contain_the_element"]:
            if i != "_about":
                self.assertTrue(edges[i]["others"], i)
        self.assertEqual(edges["XeF4_to_Xe_xef"]["others"], ["XeO3"])
        self.assertEqual(edges["KClO3_to_KClO4_kclo"]["others"], ["KCl"])
        self.assertEqual(edges["CH4_to_CO_ch"]["others"], ["CO2"])                      # "(or CO2 + 4H2)"
        for i in ("CaSO4·½H2O_to_CaSO4·2H2O_casoho", "ZnSO4_to_ZnCO3·3Zn(OH)2_znso",   # the same compound
                  "Cr3+_to_CrO42-_hoalkaline",                                         # "(confirmatory for Cr3+)"
                  "Br2_to_Br-_br"):                                                    # BrO3- belongs to Br2 + OH-, not + I-
            self.assertEqual(edges[i]["others"], [], i)

    def test_luna_names_the_products_the_source_leaves_out(self):
        """"2Ag + gluconic acid" and the like: there the checker's own list of products decides."""
        edges = IQ._graph(_adapter())["edges"]
        ag2s, pcl = edges["Ag2S_to_[Ag(CN)2]-_ags"], edges["Ca3P2_to_PH3_cap"]
        self.assertEqual((ag2s["source_complete"], pcl["source_complete"]), (False, True))

        def check(e, formula, charge, others):
            reply = {"products": [{"n": 1, "formula": formula, "charge": charge, "others": others}]}
            with mock.patch.object(models, "ask_json", lambda *a, **k: reply):
                return IQ.check_products({"_path": [e]})
        self.assertEqual(check(ag2s, "[Ag(CN)2]", -1, ["Na2S", "[Ag(CN)2]-"]), [])
        self.assertIn("AgCN", check(ag2s, "[Ag(CN)2]", -1, ["AgCN"])[0]["checker"])
        self.assertEqual(check(pcl, "PH3", 0, ["Ca3(PO4)2"]), [])                       # the source is complete: it decides

    def test_graph_charges(self):
        self.assertEqual(S.to_formula_charge("C2O42-"), ("C2O4", -2))
        self.assertEqual(S.to_formula_charge("NO2-"), ("NO2", -1))
        self.assertEqual(S.to_formula_charge("Al3+"), ("Al", 3))
        self.assertEqual(S.to_formula_charge("[BeCl4]2-"), ("[BeCl4]", -2))
        self.assertEqual(S.askable("K4[Fe(CN)6]")["complex_unpaired"], 0)


class Evaluate(unittest.TestCase):
    def setUp(self):
        self.c, self.sid = _cand_with(lambda s, p: any(k.startswith("oxidation_state:") for k in p))
        self.prop = next(k for k in self.c["_props"][self.sid] if k.startswith("oxidation_state:"))
        self.val = self.c["_props"][self.sid][self.prop]

    def _q(self, fmt, rows, labels=None, stem="Compound X is formed. Which statements are correct?"):
        return {"stem": stem, "format": fmt, "labels": labels or {"X": self.sid}, "options": rows, "items": rows}

    def test_true_and_false_claims_by_code(self):
        rows = [{"text": "t", "species": "X", "property": self.prop, "value": self.val},
                {"text": "f1", "species": "X", "property": self.prop, "value": self.val + 1},
                {"text": "f2", "species": "X", "property": self.prop, "value": self.val + 2},
                {"text": "f3", "species": "X", "property": self.prop, "value": self.val - 1}]
        res, probs = IQ.evaluate(self.c, self._q("msq", rows))
        self.assertEqual(probs, [])
        self.assertEqual(res.answer, "A")
        self.assertEqual(res.kind, "letters")
        res, _ = IQ.evaluate(self.c, self._q("mcq_incorrect", [rows[0], rows[0], rows[0], rows[1]]))
        self.assertEqual(res.answer, "D")

    def test_count_and_rules(self):
        t = {"text": "t", "species": "X", "property": self.prop, "value": self.val}
        f = {"text": "f", "species": "X", "property": self.prop, "value": self.val + 3}
        res, probs = IQ.evaluate(self.c, self._q("count", [t, f, t, f, f, f]))
        self.assertEqual((probs, res.answer, res.kind), ([], 2, "count"))
        self.assertTrue(IQ.evaluate(self.c, self._q("count", [t, f, t, f, f]))[1])          # six to eight items (2027-01-02)
        _, probs = IQ.evaluate(self.c, self._q("msq", [t, t, t, t]))                      # all true: rejected
        self.assertTrue(any("1 to 3 true" in p for p in probs))
        bad = dict(t, property="shape_of_the_moon")
        _, probs = IQ.evaluate(self.c, self._q("msq", [bad, t, f, f]))
        self.assertTrue(any("cannot be computed" in p for p in probs))
        _, probs = IQ.evaluate(self.c, self._q("msq", [t, f, f, f], stem=f"{self.sid} is formed. Which are correct?"))
        if len(self.sid) > 2:
            self.assertTrue(any("names the hidden species" in p for p in probs))


class EndToEnd(unittest.TestCase):
    """A whole inorganic run: draw -> designer -> writer -> code key -> ladder -> saved."""

    def setUp(self):
        import run_groundup_final as entry
        self.entry = entry
        self.tmp = tempfile.mkdtemp()
        self.cfg = dict(CFG, display_name="Inorganic Chemistry", output_file=os.path.join(self.tmp, "out.json"),
                        pending_file=os.path.join(self.tmp, "pending.json"),
                        coverage_state_file=os.path.join(self.tmp, "cov.json"))
        self.cand, self.sid = _cand_with(lambda s, p: any(k.startswith("oxidation_state:") for k in p))
        self.prop = next(k for k in self.cand["_props"][self.sid] if k.startswith("oxidation_state:"))
        self.val = self.cand["_props"][self.sid][self.prop]
        self.shares = {k: getattr(IQ, k) for k in ("SYSTEM_SHARE", "PRODUCTS_SHARE", "LIST_SHARE", "LINKED_SHARE")}
        self.p = [mock.patch.object(entry, "get_subject_config", lambda s: self.cfg),
                  mock.patch.object(models, "key_is_set", lambda *a: True),
                  mock.patch.object(dedup, "STORE", __import__("pathlib").Path(self.tmp, "seen.json")),
                  mock.patch.object(queues, "_OUT", self.tmp),
                  mock.patch("core.pipeline.inorg_system.MEMORY_PATH", os.path.join(self.tmp, "sysmem.json")),
                  mock.patch("tools.results.promote", lambda *a, **k: 0),
                  mock.patch.object(entry, "compute_meta_tags_for_subject", lambda *a, **k: {"stub": True}),
                  mock.patch("core.pipeline.qf_design.design_problems", lambda d, *a, **k: None),
                  mock.patch("core.pipeline.qf_checks._level_floor", lambda *a, **k: None),
                  mock.patch.object(IQ, "draw", lambda *a, **k: dict(self.cand)),
                  mock.patch("core.pipeline.question_review.problems", lambda *a, **k: []),   # no paid reviewer
                  mock.patch.object(IQ, "LIST_SHARE", 0),                  # the reaction-chain path
                  mock.patch.object(IQ, "PRODUCTS_SHARE", 0),
                  mock.patch.object(IQ, "LINKED_SHARE", 0),
                  mock.patch.object(IQ, "shuffle", lambda q: q),           # the scripted ladder answers by letter
                  mock.patch.object(IQ, "GEMINI_PICKS", False),            # tests/test_inorg_pick.py
                  mock.patch("core.pipeline.inorg_exceptions.SHARE", 0),           # they have their own tests
                  mock.patch("core.pipeline.inorg_exceptions.COUNT_SHARE", 0),
                  mock.patch.object(IQ, "SYSTEM_SHARE", 0)]
        for x in self.p:
            x.start()
        # the store's path was bound as a default argument at import: point it at the temporary store only
        # AFTER dedup.STORE is patched (built earlier, it kept the real outputs/ file and wrote a test entry there)
        store = dedup.STORE
        self.assertIn(self.tmp, str(store))
        self.p += [mock.patch.object(dedup.duplicate_of, "__defaults__", (store,)),
                   mock.patch.object(dedup.record, "__defaults__", (store,))]
        for x in self.p[-2:]:
            x.start()

    def tearDown(self):
        for x in reversed(self.p):
            x.stop()

    def fake(self, role, model, system, user, **kw):
        if role == "designer":
            return {"system": "a sequence", "hidden": {"X": self.sid}, "hidden_link": "X from the reagents",
                    "route": "identify X, judge", "student_must_notice": "the oxidation state",
                    "trap": "a wrong state", "given": "reagents", "asked": "statements about X", "format": "msq"}
        if role == "generator" and "Write ONE JEE Advanced" in user:
            rows = [{"text": f"opt{i}", "species": "X", "property": self.prop, "value": self.val + d}
                    for i, d in enumerate((0, 1, 2, -1))]
            return {"stem": "A sequence gives X. Which statements about X are correct?", "format": "msq",
                    "labels": {"X": self.sid}, "options": rows}
        if role == "step_checker":
            self.checked = getattr(self, "checked", 0) + 1
            to = [S.to_formula_charge(e["to"]) for e in self.cand["_path"]]
            return {"products": [{"n": i, "formula": f, "charge": c} for i, (f, c) in enumerate(to, 1)]}
        if role == "council":
            slug = model
            bottom = models.LADDER[0][1]
            return {"working": "w", "answer": "B" if slug == bottom else "A",
                    "final_answer": "B" if slug == bottom else "A"}
        if role == "solution_writer" or role == "generator":
            return {"solution": "Step 1 ...", "hint": "h"}
        if role == "solution_checker":
            return {"ok": True, "problems": []}
        return {}

    def test_run_accepts_and_saves(self):
        with mock.patch.object(models, "ask_json", self.fake), \
                mock.patch.object(sys, "argv", ["run_groundup_final.py", "--subject", "inorganic", "--seed", "1"]):
            code = self.entry.main()
        self.assertEqual(code, 0)
        with open(self.cfg["output_file"], encoding="utf-8") as f:
            recs = json.load(f)
        self.assertEqual(len(recs), 1)
        r = recs[0]
        self.assertEqual(r["answer"], "A")                          # computed by code
        self.assertEqual(r["subject"], "inorganic")
        self.assertEqual(len(r["options"]), 4)
        self.assertIn("(A) opt0", r["question"])

    def _run(self, fake):
        with mock.patch.object(models, "ask_json", fake), \
                mock.patch.object(sys, "argv", ["run_groundup_final.py", "--subject", "inorganic", "--seed", "1"]):
            return self.entry.main()

    def _park(self):
        """A run whose ladder calls fail; the parked question."""
        def down(role, *a, **kw):
            if role == "council":
                raise RuntimeError("the network is down")
            return self.fake(role, *a, **kw)
        self.assertEqual(self._run(down), self.entry.EXIT_COUNCIL_FAILED)
        with open(self.cfg["pending_file"], encoding="utf-8") as f:
            return json.load(f)[0]

    def _judge_again(self, item, granite_right):
        """The next run, with the ladder working: (exit code, roles called)."""
        roles = []

        def up(role, model, *a, **kw):
            roles.append(role)
            if role != "council":
                return self.fake(role, model, *a, **kw)
            bottom = model == models.LADDER[0][1]
            key = str(item["result"]["answer"])
            wrong = "99" if key.replace(".", "").isdigit() else "D" if key != "D" else "C"
            ans = key if granite_right or not bottom else wrong
            return {"working": "w", "answer": ans, "final_answer": ans}
        with mock.patch.object(IQ, "MAX_DRAWS", 0):            # only the parked question
            return self._run(up), roles

    def test_a_question_parked_by_a_failed_ladder_call_is_judged_on_the_next_run(self):
        for only in ("", "list", "statements"):
            with self.subTest(only or "reactions"), mock.patch.dict(os.environ, {"INORG_ONLY": only}):
                for f in (self.cfg["output_file"], self.cfg["pending_file"], str(dedup.STORE)):
                    if os.path.exists(f):
                        os.remove(f)
                item = self._park()
                code, roles = self._judge_again(item, granite_right=False)
                self.assertEqual(code, 0)
                self.assertFalse({"designer", "step_checker"} & set(roles))     # nothing is made again
                with open(self.cfg["output_file"], encoding="utf-8") as f:
                    (rec,) = json.load(f)
                self.assertEqual((rec["question"], rec["answer"]), (item["stem"], item["result"]["answer"]))
                self.assertEqual(len(rec["options"]), len(item["values"]["options"]))
                self.assertIn('"bottom_tries": "0/4"', json.dumps(rec["blackboard"]))   # the inorganic ladder rules
                self.assertTrue(dedup.duplicate_of(item["sig"]))                 # not accepted a second time
                with open(self.cfg["pending_file"], encoding="utf-8") as f:
                    self.assertEqual(json.load(f), [])

    def test_a_code_made_question_close_to_a_real_one_is_thrown_away(self):
        """No JEE question again, nor one with other numbers (the author, 2027-01-02): these kinds have no writer or reviewer."""
        for only in ("list", "statements"):
            with mock.patch.dict(os.environ, {"INORG_ONLY": only}), mock.patch.object(models, "ask_json") as ask, \
                    mock.patch("core.pipeline.question_review.nearest_real", lambda stem: [("2022P1_Chem_Q5", "text")]):
                self._run(ask)
            ask.assert_not_called()                                               # before anything is paid for
            self.assertFalse(os.path.exists(self.cfg["output_file"]))

    def test_a_question_no_model_solves_is_held_not_accepted(self):
        """A wrong key looks exactly like a very hard question (organic has held these since 2026-11-24)."""
        def nobody(role, *a, **kw):
            if role == "council":
                return {"working": "w", "answer": "B", "final_answer": "B"}        # the key is A
            return self.fake(role, *a, **kw)
        with mock.patch.object(IQ, "MAX_DRAWS", 1), mock.patch("core.pipeline.stages.solve_with_hint") as hint:
            self._run(nobody)
        self.assertFalse(os.path.exists(self.cfg["output_file"]))
        (held,) = queues.load("unconfirmed_key", "inorganic")
        self.assertEqual((held["engine_answer"], {m["answer"] for m in held["members"]}), ("A", {"B"}))
        hint.assert_not_called()                                                  # no paid hints for it

    def test_a_parked_question_that_granite_solves_is_still_too_easy(self):
        self._judge_again(self._park(), granite_right=True)
        self.assertFalse(os.path.exists(self.cfg["output_file"]))
        self.assertFalse(os.path.exists(self.entry.on_hold_file(self.cfg)))

    def test_by_default_every_question_is_written_by_the_models(self):
        self.assertEqual((self.shares["SYSTEM_SHARE"], self.shares["PRODUCTS_SHARE"], self.shares["LIST_SHARE"]),
                         (0, 0, 0))
        self.assertTrue(0 < self.shares["LINKED_SHARE"] < 1)           # also designed and written by the models, and on

    def test_an_unconfirmed_product_stops_before_the_design(self):
        roles = []

        def fake(role, model, system, user, **kw):
            roles.append(role)
            return {"products": []} if role == "step_checker" else self.fake(role, model, system, user, **kw)
        with mock.patch.object(models, "ask_json", fake), \
                mock.patch.object(sys, "argv", ["run_groundup_final.py", "--subject", "inorganic", "--seed", "1"]):
            self.entry.main()
        self.assertEqual(set(roles), {"step_checker"})
        from core.pipeline import inorg_system as SY
        self.assertEqual(set(SY.load_memory()["unconfirmed_edges"]), set(self.cand["edges"]))

    def test_writer_sees_real_questions_and_a_copy_is_sent_back(self):
        seen = {}

        def fake(role, model, system, user, **kw):
            seen["prompt"] = user
            return self.fake(role, model, system, user, **kw)
        with mock.patch.object(models, "ask_json", fake):
            q = IQ.write_question("Inorganic Chemistry", self.cand, {"format": "msq"})
        self.assertIn("belongs among the hardest questions", seen["prompt"])
        self.assertIn("WORDING AND STYLE ONLY", seen["prompt"])
        self.assertEqual(IQ.evaluate(self.cand, q)[1], [])
        _, probs = IQ.evaluate(self.cand, dict(q, stem=q["_style_examples"][0]))
        self.assertTrue(any("copies the wording" in p for p in probs))

    def test_species_list_question_end_to_end(self):
        """A "how many species" draw: built and keyed by code, judged by the ladder, saved."""
        from core.pipeline import inorg_list as IL
        cand = IL.draw(random.Random(2))
        want = sum(cand["_list"]["truth"])
        bottom = models.LADDER[0][1]

        def fake(role, model, system, user, **kw):
            if role in ("designer", "generator") and "Write ONE" in user:
                raise AssertionError("a list question needs no designer or writer")
            if role == "council":
                a = str(want + 1) if model in (bottom, models.LADDER[1][1]) else str(want)   # medium-hard
                return {"working": "w", "answer": a, "final_answer": a}
            return self.fake(role, model, system, user, **kw)
        with mock.patch.object(IQ, "LIST_SHARE", 1), mock.patch.object(IL, "draw", lambda *a, **k: dict(cand)),                 mock.patch.object(models, "ask_json", fake),                 mock.patch.object(sys, "argv", ["run_groundup_final.py", "--subject", "inorganic", "--seed", "1"]):
            self.assertEqual(self.entry.main(), 0)
        with open(self.cfg["output_file"], encoding="utf-8") as f:
            r = json.load(f)[0]
        self.assertEqual(int(r["answer"]), want)
        self.assertIn("the total number of", r["question"])

    def test_statement_question_end_to_end(self):
        """INORG_ONLY=statements: four statements from the trap rules, keyed by code, judged by the ladder, saved."""
        from core.pipeline import inorg_statements as ST
        cand = ST.draw(random.Random(2))
        want = ST.question(cand)[1].answer

        def fake(role, model, system, user, **kw):
            if role in ("designer", "generator") and "Write ONE" in user:
                raise AssertionError("a statement question needs no designer or writer")
            if role == "council":
                a = ("A" if want != "A" else "B") if model in (models.LADDER[0][1], models.LADDER[1][1]) else want
                return {"working": "w", "answer": a, "final_answer": a}
            return self.fake(role, model, system, user, **kw)
        with mock.patch.dict(os.environ, {"INORG_ONLY": "statements"}), \
                mock.patch.object(ST, "draw", lambda *a, **k: dict(cand)), mock.patch.object(models, "ask_json", fake), \
                mock.patch.object(sys, "argv", ["run_groundup_final.py", "--subject", "inorganic", "--seed", "1"]):
            self.assertEqual(self.entry.main(), 0)
        with open(self.cfg["output_file"], encoding="utf-8") as f:
            r = json.load(f)[0]
        self.assertEqual(r["answer"], want)
        self.assertIn("(D) " + cand["_statements"][3]["text"], r["question"])
        self.assertEqual(IQ.used_statements(mock.Mock(config=self.cfg)), {s["id"]: 1 for s in cand["_statements"]})

    def _system_run(self, glm_solves, bottom_solves=False):
        from core.pipeline import inorg_system as SY
        rng = random.Random(4)
        while True:
            cand = SY.draw(IQ._graph(_adapter()), rng)
            if SY.build(cand, random.Random(1)) is not None:
                break
        want = SY.build(cand, random.Random(1))[1].answer
        bottom, glm = models.LADDER[0][1], models.LADDER[1][1]

        def fake(role, model, system, user, **kw):
            if role == "generator" and "Rewrite these inorganic reactions" in user:
                return {"stem": "no letters here"}                      # refused: the scheme is used
            if role == "step_checker":
                self.checker_prompts.append(user)
                return {"species": [{"letter": L, "formula": s, "charge": 0}
                                    for s, L in cand["_system"]["labels"].items()]}
            if role == "council":
                # a readable wrong answer (an unreadable one is asked again, never a failure)
                wrong = ("A" if want != "A" else "B") if isinstance(want, str) else str(int(want) + 3)
                a = wrong if (model == bottom and not bottom_solves) or (model == glm and not glm_solves) \
                    else str(want)
                return {"working": "w", "answer": a, "final_answer": a}
            return self.fake(role, model, system, user, **kw)
        draws = iter([dict(cand)] + [None] * 20)
        self.system_cand, self.checker_prompts = cand, []
        # systems only: an empty system draw falls back to hidden products since 2026-11-26 (I1); not tested here
        with mock.patch.object(IQ, "SYSTEM_SHARE", 1), mock.patch.object(SY, "draw", lambda *a, **k: next(draws)), \
                mock.patch.object(IQ, "_list_question", lambda *a, **k: None), \
                mock.patch.object(IQ, "draw", lambda *a, **k: None), \
                mock.patch.object(SY, "build", lambda c, r, form=None, _b=SY.build: _b(c, random.Random(1), form)), \
                mock.patch.object(models, "ask_json", fake), \
                mock.patch.object(sys, "argv", ["run_groundup_final.py", "--subject", "inorganic", "--seed", "1"]):
            self.entry.main()
        return want

    def test_reaction_system_question_end_to_end(self):
        """Letters confirmed blind, key by code, GLM fails, the top step solves: saved, worded like the paper."""
        want = self._system_run(glm_solves=False)
        with open(self.cfg["output_file"], encoding="utf-8") as f:
            r = json.load(f)[0]
        self.assertEqual(str(r["answer"]), str(want))
        self.assertIn("Consider the following reactions (unbalanced):", r["question"])
        self.assertNotIn("product containing", r["question"])

    def test_glm_solving_a_system_question_is_accepted(self):
        """Since the real-question measurement (2026-11-25) GLM only labels: Granite failing is the bar."""
        self._system_run(glm_solves=True)
        with open(self.cfg["output_file"], encoding="utf-8") as f:
            self.assertEqual(len(json.load(f)), 1)
        from core.pipeline import inorg_system as SY        # Granite did not solve it: not remembered as easy
        self.assertEqual(SY.load_memory()["bottom_solved"], {})

    def test_an_unreadable_answer_is_held_not_failed(self):
        """Granite answering garbage every time: the question is held for the next run, never 'Granite failed'."""
        from core.pipeline import inorg_system as SY
        rng = random.Random(4)
        cand = SY.draw(IQ._graph(_adapter()), rng)
        bottom = models.LADDER[0][1]
        calls = []

        def fake(role, model, system, user, **kw):
            if role == "generator" and "Rewrite these inorganic reactions" in user:
                return {"stem": "no letters here"}
            if role == "step_checker":
                return {"species": [{"letter": L, "formula": s, "charge": 0}
                                    for s, L in cand["_system"]["labels"].items()]}
            if role == "council":
                calls.append(model)
                if model == bottom:
                    return {"working": "w", "answer": "[TYPE: chemistry] [CALC_VALUE:]",
                            "final_answer": "[TYPE: chemistry] [CALC_VALUE:]"}
                return {"working": "w", "answer": "A", "final_answer": "A"}
            return self.fake(role, model, system, user, **kw)
        draws = iter([dict(cand)] + [None] * 20)
        # systems only: an empty system draw falls back to hidden products since 2026-11-26 (I1); not tested here
        with mock.patch.object(IQ, "SYSTEM_SHARE", 1), mock.patch.object(SY, "draw", lambda *a, **k: next(draws)), \
                mock.patch.object(IQ, "_list_question", lambda *a, **k: None), \
                mock.patch.object(models, "ask_json", fake), \
                mock.patch.object(sys, "argv", ["run_groundup_final.py", "--subject", "inorganic", "--seed", "1"]):
            self.entry.main()
        n = calls.count(bottom)                                             # asked again, then held (and the
        self.assertTrue(n >= 1 + IQ.REASKS and n % (1 + IQ.REASKS) == 0, n)  # pipeline's own recheck repeats it)
        self.assertNotIn(models.LADDER[1][1], calls)                       # never treated as "Granite failed"
        self.assertFalse(os.path.exists(self.cfg["output_file"])
                         and json.load(open(self.cfg["output_file"], encoding="utf-8")))

    def test_an_accepted_system_is_not_accepted_again(self):
        """Review #13: the signature held the random letters and statements, so the same system could be saved
        twice. Now the second draw of it stops before anything is paid (no rewrite, no letter check)."""
        self._system_run(glm_solves=False)
        with open(self.cfg["output_file"], encoding="utf-8") as f:
            self.assertEqual(len(json.load(f)), 1)
        self._system_run(glm_solves=False)                  # the same system again, new letters and statements
        self.assertEqual(self.checker_prompts, [])
        with open(self.cfg["output_file"], encoding="utf-8") as f:
            self.assertEqual(len(json.load(f)), 1)

    def test_list_signature_ignores_letters_and_order(self):
        from core.pipeline import inorg_list as IL
        c = IL.draw(random.Random(4))
        again = dict(c, _list=dict(c["_list"], species=list(reversed(c["_list"]["species"]))))
        a = _adapter()
        self.assertEqual(IQ._signature(a, c, "species_list"), IQ._signature(a, again, "species_list"))
        self.assertNotEqual(IQ._signature(a, c, "species_list"),
                            IQ._signature(a, IL.draw(random.Random(5)), "species_list"))

    def test_letter_check_never_sees_the_options(self):
        """Review #9: a true option ("the oxidation state of Cr in Q is +3") would tell the checker the answer."""
        self._system_run(glm_solves=False)
        self.assertEqual(len(self.checker_prompts), 1)
        p = self.checker_prompts[0]
        self.assertIn("Consider the following reactions (unbalanced):", p)
        for leak in ("(A)", "(B)", "Choose the correct", "Give the answer"):
            self.assertNotIn(leak, p)

    def test_glm_solving_stops_before_level_check_and_hints(self):
        """Review #7: flow.judge used to go on to a 2nd Jev call and hint re-solves, then the result was dropped."""
        from core.pipeline import qf_checks, stages
        jev, hints = [], []
        with mock.patch.object(IQ, "TOO_EASY_SOLVERS", ("glm-5.3-flash",)), \
                mock.patch.object(qf_checks, "_level_floor", lambda *a, **k: 1.0), \
                mock.patch.object(qf_checks, "jev_level", lambda text: jev.append(text) or 2.0), \
                mock.patch.object(stages, "solve_with_hint", lambda *a, **k: hints.append(a) or {}):
            self._system_run(glm_solves=True)
        self.assertEqual(len(jev), 1)                       # the gate before the ladder only
        self.assertEqual(hints, [])
        self.assertFalse(os.path.exists(self.cfg["output_file"])
                         and json.load(open(self.cfg["output_file"], encoding="utf-8")))

    def test_flow_judge_unchanged_for_other_subjects(self):
        """The stop is an inorganic wrapper around the blackboard; flow.judge's own code is not touched."""
        import inspect
        from core.pipeline import flow
        src = inspect.getsource(flow._judge)
        self.assertNotIn("TOO_EASY", src)
        self.assertIn("solve_with_hint", src)

    def test_granite_solved_system_is_remembered(self):
        from core.pipeline import inorg_system as SY
        self._system_run(glm_solves=True, bottom_solves=True)
        mem = SY.load_memory()["bottom_solved"]
        self.assertEqual(list(mem), self.system_cand["edges"])
        self.assertEqual(mem[self.system_cand["edges"][0]]["solver"], models.LADDER[0][0])

    def test_memory_feeds_the_next_draw(self):
        """A later run: the remembered system is 'tried' and the unconfirmed reaction 'bad' before drawing."""
        from core.blackboard import Blackboard
        from core.pipeline import inorg_system as SY
        SY._remember("bottom_solved", "system:a,b", {"solver": "granite-4.2-8b"})
        SY._remember("unconfirmed_edges", "e1", {"graph": "X", "checker": "Y"})
        seen = {}

        def fake_draw(graph, rng, tried=(), bad=(), asked=()):
            seen.update(tried=tried, bad=bad, asked=asked)
            return None
        with mock.patch.object(SY, "draw", fake_draw):
            IQ._system_question(_adapter(), random.Random(1), Blackboard("inorganic"), lambda e: None, 1)
        self.assertIn(("system:a,b",), seen["tried"])
        self.assertIn("e1", seen["bad"])

    def _products_run(self, checker_agrees):
        from core.pipeline import inorg_products as IP
        with open(self.cfg["graph_path"], encoding="utf-8") as f:
            edges = json.load(f)["edges"]
        cand = IP.draw(IP.with_naive(edges) + IP.variant_edges(), random.Random(2))   # as the pipeline draws
        rows = cand["_products"]["rows"]
        want = sum(cand["_products"]["truth"])
        bottom = models.LADDER[0][1]
        calls = []

        def fake(role, model, system, user, **kw):
            if role in ("designer", "generator") and "Write ONE" in user:
                raise AssertionError("a hidden-products question needs no designer or writer")
            if role == "step_checker":
                calls.append(user)
                prods = [{"n": i + 1, "formula": r["edge"]["to"], "charge": 0} for i, r in enumerate(rows)]
                if not checker_agrees:
                    prods[0]["formula"] = "XeF4"
                return {"products": prods}
            if role == "council":
                a = str(want + 1) if model in (bottom, models.LADDER[1][1]) else str(want)   # medium-hard
                return {"working": "w", "answer": a, "final_answer": a}
            return self.fake(role, model, system, user, **kw)
        draws = iter([dict(cand)] + [None] * 10)
        with mock.patch.object(IQ, "PRODUCTS_SHARE", 1),                 mock.patch.object(IP, "draw", lambda *a, **k: next(draws)),                 mock.patch.object(models, "ask_json", fake),                 mock.patch.object(sys, "argv", ["run_groundup_final.py", "--subject", "inorganic", "--seed", "1"]):
            self.entry.main()
        return cand, want, calls

    def test_hidden_products_question_end_to_end(self):
        """Reactions with hidden products: checked blind, keyed by code, judged by the ladder, saved."""
        cand, want, calls = self._products_run(checker_agrees=True)
        self.assertEqual(len(calls), 1)
        with open(self.cfg["output_file"], encoding="utf-8") as f:
            r = json.load(f)[0]
        self.assertEqual(int(r["answer"]), want)
        self.assertIn("product containing", r["question"])

    def test_product_check_disagreement_drops_the_question(self):
        self._products_run(checker_agrees=False)
        self.assertFalse(os.path.exists(self.cfg["output_file"])
                         and json.load(open(self.cfg["output_file"], encoding="utf-8")))


class CalibrationPerSubject(unittest.TestCase):
    """Each subject reads its own calibration files; one without them gets no calibrated check, never
    physical's numbers (until 2026-11-19 every loader hard-coded *_physical.json)."""

    def setUp(self):
        from core.pipeline import qf_draw
        self.tmp = tempfile.TemporaryDirectory()
        os.makedirs(os.path.join(self.tmp.name, "knowledge"))
        for kind, body in (("level", {"threshold": 2.8}), ("fit", {"threshold": 0.5}),
                           ("design_coherence", {"thresholds": {"glued_parts": 0.1}}),
                           ("coherence", {"thresholds": {"glued_parts": 0.2}})):
            with open(os.path.join(self.tmp.name, "knowledge", f"{kind}_calibration_physical.json"), "w") as f:
                json.dump(body, f)
        self.root = mock.patch.object(qf_draw, "_ROOT", self.tmp.name)
        self.root.start()

    def tearDown(self):
        self.root.stop()
        self.tmp.cleanup()

    def test_physical_reads_its_own_files(self):
        from core.pipeline import qf_checks, qf_draw
        self.assertEqual(qf_checks._level_floor("physical"), 2.8)
        self.assertEqual(qf_draw._fit_floor("physical"), 0.5)
        self.assertEqual(qf_checks._coherence_cuts(subject="physical")["glued_parts"], 0.2)

    def test_inorganic_never_borrows_physical(self):
        from core.pipeline import qf_checks, qf_design, qf_draw
        self.assertIsNone(qf_checks._level_floor("inorganic"))
        self.assertIsNone(qf_draw._fit_floor("inorganic"))
        self.assertEqual(qf_checks._coherence_cuts(subject="inorganic")["glued_parts"],
                         qf_checks.COHERENCE_REJECT_AT)
        with mock.patch("core.pipeline.refine.jev_decide", side_effect=AssertionError("Jev called")):
            self.assertIsNone(qf_design.design_problems({"system": "x"}, "inorganic"))

    def test_inorganic_reads_its_own_file_once_written(self):
        from core.pipeline import qf_checks
        with open(os.path.join(self.tmp.name, "knowledge", "level_calibration_inorganic.json"), "w") as f:
            json.dump({"threshold": 1.9}, f)
        self.assertEqual(qf_checks._level_floor("inorganic"), 1.9)


if __name__ == "__main__":
    unittest.main()
