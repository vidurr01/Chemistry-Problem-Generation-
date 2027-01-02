"""The inorganic "which statements are correct" question from the trap rules (core/pipeline/inorg_statements.py)."""

import collections
import json
import os
import random
import re
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.pipeline import inorg_statements as ST     # noqa: E402

DOC = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "docs", "inorg_trap_rules.md")


class Bank(unittest.TestCase):
    def test_every_rule_is_complete(self):
        self.assertEqual(len({r["id"] for r in ST.RULES}), len(ST.RULES))
        for r in ST.RULES:
            self.assertIn(r["theme"], ST.THEMES)
            self.assertTrue(all(s.startswith(("JEE Advanced 20", "JEE Main 20", "exception note ", "student mistake ")) for s in r["source"]) and r["source"])
            self.assertTrue(r["true"] and r["false"] and r["true"] != r["false"], r["id"])

    def test_every_real_question_of_the_rule_list_is_used(self):
        with open(DOC, encoding="utf-8") as f:
            doc = f.read().split("## Other species")[0]
        asked = set(re.findall(r"20\d\dP\d_Q\d+|20\d\d \d+[A-Z][a-z]+-[ME12] Q\d+", doc))
        used = {s.split(" ", 2)[2] for r in ST.RULES for s in r["source"] if s.startswith("JEE")}
        self.assertEqual(asked - used, {"2024P2_Q17"})              # its key is only on solution sites

    def test_every_exception_and_student_mistake_of_the_book_is_in(self):
        """The author, 2027-01-02: add all of them, easy ones with less weight. Each is a rule or the same as one."""
        with open(os.path.join(os.path.dirname(os.path.dirname(DOC)), "knowledge", "concept_book_inorg.json"), encoding="utf-8") as f:
            book = json.load(f)["interpretive_operators"]
        ids = {r["id"] for r in ST.RULES}
        for letter, n in (("E", len(book["number_of_exceptions"]["exceptions"])), ("F", len(book["conceptual_fragility"]["concepts"]))):
            for k in range(1, n + 1):
                i = f"{letter}{k:03d}"
                self.assertNotEqual(i in ids, i in ST.SAME_AS, i)
                while i in ST.SAME_AS:
                    i = ST.SAME_AS[i]
                self.assertIn(i, ids)

    def test_labels_follow_the_results_of_students(self):
        rules = {r["id"]: r for r in ST.RULES}
        self.assertFalse(rules["C38"].get("easy"))                   # five isomers: 8 % right, 90 % wrong
        from core.pipeline import inorg_exceptions as EX, inorg_products as IP
        self.assertEqual(EX.label("C38"), "PROVEN: 8 % right, 90 % wrong")
        self.assertEqual(EX.label("R24"), "PROVEN: 2 % right")       # 2022: the stored wrong answers do not add up
        for r in ST.RULES:
            if (IP.student_result(r["source"]) or 0) >= 20:
                self.assertEqual(EX.label(r["id"]), "easy", r["id"])

    def test_easy_ones_come_half_as_often(self):
        easy, hard = {"id": "x", "easy": True}, {"id": "x"}
        self.assertEqual(ST.weight(easy, {}) / ST.weight(hard, {}), 0.5)
        self.assertEqual(ST.weight(hard, {"x": 1}), 0.25)

    def test_the_wording_does_not_give_the_key_away(self):
        for r in ST.RULES:                       # ", because" stood only in false statements (2027-01-01)
            self.assertNotIn(", because", r["true"] + r["false"], r["id"])

    def test_statements_the_engine_can_check_agree_with_it(self):
        from core.engine.inorganic import properties as P
        for text, sid, want in [("[RuCl₆]²⁻ is low spin and has two unpaired electrons", "[RuCl6]2-", 2),
                                ("[CuF₆]³⁻ has two unpaired electrons", "[CuF6]3-", 2)]:
            self.assertIn(text, {r["true"] for r in ST.RULES})
            self.assertEqual(P.complex_info(sid)["unpaired"], want)


class Draw(unittest.TestCase):
    def test_every_draw(self):
        mixed, themes, rules = 0, set(), {r["id"]: r for r in ST.RULES}
        for seed in range(300):
            c = ST.draw(random.Random(seed))
            ids = [k.split(":")[1] for k in c["edges"]]
            self.assertEqual(len(set(ids)), 4)
            found = collections.Counter(rules[i]["theme"] for i in ids)
            main = found.most_common(1)[0][0]
            others = [i for i in ids if rules[i]["theme"] != main]
            self.assertLessEqual(len(others), 1)                          # one may be any exception, whatever the topic
            self.assertTrue(all(i[0] in "EF" for i in others))
            self.assertEqual("statements about" in ST.question(c)[0], not others)
            themes.add(main)
            mixed += bool(others)
            names = [ST.formulas(s["text"]) for s in c["_statements"]]
            for i in range(4):
                for j in range(i):
                    self.assertFalse(names[i] & names[j], seed)         # one must not give another away
            stem, res = ST.question(c)
            for s, letter in zip(c["_statements"], "ABCD"):
                self.assertEqual(s["text"], rules[s["id"]]["true" if s["truth"] else "false"])
                self.assertEqual(letter in res.answer, s["truth"])
                self.assertIn(f"({letter}) {s['text']}", stem)
            self.assertIn(len(res.answer), (1, 2))                       # two or three false ones: more traps are preferred (the author)
            self.assertEqual(res.kind, "letters")
            self.assertGreaterEqual(sum(0.5 if rules[s["id"]].get("easy") else 1 for s in c["_statements"] if not s["truth"]), 2)
        self.assertEqual(themes, set(ST.THEMES))
        self.assertGreater(mixed, 75)

    def test_used_rules_come_back_less(self):
        ids = [r["id"] for r in ST.RULES if r["theme"] == "S"]
        used = {i: 9 for i in ids[:5]}
        hits = [0, 0]
        for seed in range(400):
            for k in ST.draw(random.Random(seed), used=used)["edges"]:
                i = k.split(":")[1]
                if i in ids:
                    hits[i not in used] += 1
        self.assertLess(hits[0], hits[1] / 3)

    def test_tried_sets_are_not_drawn_again(self):
        c = ST.draw(random.Random(5))
        self.assertNotEqual(ST.draw(random.Random(5), tried={tuple(c["edges"])})["edges"], c["edges"])


if __name__ == "__main__":
    unittest.main()
