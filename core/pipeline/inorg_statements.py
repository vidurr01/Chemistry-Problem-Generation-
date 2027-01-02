"""
inorg_statements.py: "which of the following statements is/are correct?" for INORGANIC chemistry, built by code from the
trap rules of real papers (docs/inorg_trap_rules.md).

Each rule in knowledge/inorg_statements.json has a true statement, the tempting false version of it, and the real question
that shows it. Code picks four rules of one theme and, for each, the true or the false version, so the key is known. This
covers what the engine cannot compute: products, colours, precipitates, trends, extraction, solids.
"""

from __future__ import annotations

import json
import os
import re

from core.engine.base import ChainResult
from core.pipeline.inorg_products import HARD_BELOW, student_result

LETTERS = "ABCD"
with open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                       "knowledge", "inorg_statements.json"), encoding="utf-8") as _f:
    _DATA = json.load(_f)
RULES, THEMES = _DATA["rules"], _DATA["themes"]
for _r in RULES:               # as for the traps of reactions (the author, 2027-01-02): a rule whose real question many students got right is easy
    if (student_result(_r["source"]) or 0) >= HARD_BELOW:
        _r["easy"] = True

# Reagents and products that many statements name; sharing one does not make two statements depend on each other.
_COMMON = {"NH₃", "H₂O", "HNO₃", "H₂SO₄", "NaOH", "HCl", "O₂", "N₂", "H₂", "SO₂", "NO₂", "CO₂", "CN⁻", "Cl⁻", "CO"}


def formulas(text: str) -> set:
    """The species a statement is about: every formula in it except the common ones."""
    found = re.findall(r"\[[^\]]+\][₀-₉]*[⁰¹²³⁴-⁹⁺⁻]*|[A-Z][A-Za-z₀-₉()]*[₀-₉⁰¹²³⁴-⁹⁺⁻]+|(?:[A-Z][a-z]?){2,}\b", text)
    return {f for f in found if f not in _COMMON}


ANY_SHARE = 0.5                # questions in which one statement may be any approved exception, whatever the topic (the author)
EASY_WEIGHT = 0.5              # an easy rule is drawn half as often (the author: keep easy ones, with less weight)
# the concept book: E... its exceptions, F... its student mistakes; SAME_AS: an entry -> the rule that already says it
SAME_AS = _DATA["same_as"]
_EXCEPTIONS = [r for r in RULES if r["id"][0] in "EF"]


def weight(rule, used) -> float:
    return (EASY_WEIGHT if rule.get("easy") else 1) * (1 + used.get(rule["id"], 0)) ** -2


def draw(rng, tried=(), used=None):
    """A candidate for one question, or None. used: {rule id: accepted questions using it}; a rule is drawn with weight
    1/(1 + uses)^2, an easy one with half of that. No two statements name the same species: one could give the other away."""
    tried, used = {tuple(t) for t in tried or ()}, used or {}
    for _ in range(300):
        theme = rng.choice(RULES)["theme"]
        pool = [r for r in RULES if r["theme"] == theme]
        picked, names, any_slot = [], set(), rng.randrange(4) if rng.random() < ANY_SHARE else None
        false = rng.sample(range(4), rng.choice((2, 2, 3)))          # false ones: more are preferred (the author), one stays true
        while pool and len(picked) < 4:
            source = _EXCEPTIONS if len(picked) == any_slot else pool
            r = rng.choices(source, weights=[weight(r, used) for r in source])[0]
            if r["id"] in {s["id"] for s in picked}:
                continue
            if r in pool:
                pool.remove(r)
            truth = len(picked) not in false
            s = {"id": r["id"], "text": r["true" if truth else "false"], "truth": truth, "source": r["source"],
                 "right": r["true"], "theme": r["theme"]}
            if not names & formulas(s["text"]):
                picked.append(s)
                names |= formulas(s["text"])
        edges = sorted(f"statement:{s['id']}" for s in picked)
        if len(picked) < 4 or tuple(edges) in tried:
            continue
        easy = {r["id"] for r in RULES if r.get("easy")}
        false_ones = [s["id"] for s in picked if not s["truth"]]
        if sum(EASY_WEIGHT if i in easy else 1 for i in false_ones) < 2 or easy.issuperset(false_ones):
            continue                                            # worth 2 or more and one of them hard, as in every kind (the author)
        return {"edges": edges, "nodes": [], "chapters": [THEMES[theme]["chapter"]], "txs": [], "trap_ids": [],
                "description": f"statements on {THEMES[theme]['topic']} ({', '.join(s['id'] for s in picked)})",
                "_statements": picked, "_topic": THEMES[theme]["topic"] if all(s["theme"] == theme for s in picked) else None,
                "_hint": "Judge each statement by itself; the usual rule fails in some of them."}
    return None


def question(cand):
    """(stem, ChainResult) for a candidate from draw()."""
    rows = cand["_statements"]
    about = f" about {cand['_topic']}" if cand["_topic"] else ""
    lead = f"Which of the following statements{about} is/are correct?"
    stem = "\n".join([lead] + [f"({a}) {s['text']}." for a, s in zip(LETTERS, rows)])
    trace = [{"tx": [], "src": s["id"], "dst": "statement", "formula": f"{s['right']} (source: {', '.join(s['source'])})",
              "inputs": {"option": a, "statement": s["text"]}, "outputs": {"statement true": s["truth"]}}
             for a, s in zip(LETTERS, rows)]
    traps = [{"id": f"option{a}", "desc": f"believes: {s['text']}", "wrong_answer": a}
             for a, s in zip(LETTERS, rows) if not s["truth"]]
    res = ChainResult(answer="".join(a for a, s in zip(LETTERS, rows) if s["truth"]), unit="", kind="letters", asks=lead,
                      trace=trace, traps=traps, constants=[])
    res.options = [s["text"] for s in rows]
    res.form = "inorganic_statements"
    return stem, res
