"""
inorg_linked.py: linked steps that end in an amount or a property, for INORGANIC chemistry.

The hardest real questions work like this: a weighed start, one or two hidden products on the way, and one number at the end
(JEE Advanced 2022 P1 Q4 and Q5: 0.25 % and 1.78 % full marks). knowledge/inorg_linked.json has the steps: what is done ("op"),
the reactants and products, and for a trapped step the wrong reaction a good student would write.

    steps      every stored reaction whose equation code can read and balance, and the steps of the JSON file with wrong reactions
    draw       code: a path of 2 to 4 linked steps, at least one of them with a trap, more where a path has them
    design     Gemini Pro chooses what is asked (any of the 41 kinds of inorg_asks.py), about which substances, and what is given
    build      code: the numbers, and a check that the key can be worked out and that a trap changes it; if not, the reason goes back
               to Gemini (the author, 2027-01-02: the model chooses, not code)
    write      Gemini Flash words it
    evaluate   code: the key, the trap answers, and what the writer has to fix

The key comes only from the stored steps, never from a model (the author, 2027-01-02). Never a real question again with other
numbers: see copies().
"""

from __future__ import annotations

import functools
import glob
import itertools
import json
import os
import random
import re

from core import models
from core.engine import chem
from core.engine.base import ChainResult, EngineError
from core.engine.inorganic import species as S
from core.llm import CutOffError
from core.pipeline import inorg_asks as A
from core.pipeline import inorg_exceptions as EX
from core.pipeline import question_review, style_examples

with open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                       "knowledge", "inorg_linked.json"), encoding="utf-8") as _f:
    _DATA = json.load(_f)
OPS = _DATA["ops"]
LEFT_OUT = {(a, b) for a, b, _why in _DATA["not_in_a_question"]}      # no amounts can be worked out from these steps
MIN_STEPS, MAX_STEPS = 2, 4
MORE_TRAPS = 0.5               # share of questions from the few paths with two or three traps, while there are any
MIN_GAP = 0.03                 # a trap's answer differs from the key by more than this, or it decides nothing
DESIGN_TRIES = 3               # the designer chooses again when its choice cannot be worked out
WRITE_TRIES = 3
_ASCII = str.maketrans("₀₁₂₃₄₅₆₇₈₉⁺⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789+-0123456789")


# ── the steps ────────────────────────────────────────────────────────────────

def _side(text):
    out = {}
    for term in re.split(r"\s\+\s", text.strip()):
        term = re.sub(r"\((?:s|l|g|aq|conc|dil|excess|hot|cold)\b[^)]*\)|[↑↓]|\b(?:conc|dil|excess|hot|cold)\b\.?", "", term).strip().rstrip(".,")
        m = re.match(r"^(\d+(?:\.\d+)?|½)?\s*([A-Z\[(][^\s,;]*)$", term)
        if not m:
            return None
        sid = m[2].translate(_ASCII)
        out[sid] = out.get(sid, 0) + (0.5 if m[1] == "½" else float(m[1] or 1))
    return out


def read_equation(text: str, start: str, product: str):
    """({reactant: n}, {product: n}) of the first equation in a stored text that balances and has both species in it, or None."""
    for part in re.split(r"[;.]\s+|\n| and then ", text):
        sides = re.split(r"\s*(?:→|⇌)\s*", part)
        if len(sides) != 2:
            continue
        left, right = _side(sides[0]), _side(sides[1])
        if not left or not right or start not in left or product not in right or product in left:
            continue
        net, charge = {}, 0
        try:
            for sign, side in ((-1, left), (1, right)):
                for sid, n in side.items():
                    body, q = S.to_formula_charge(sid)
                    charge += sign * n * q
                    for el, k in chem.parse_formula(body)[0].items():
                        net[el] = net.get(el, 0) + sign * n * k
        except (EngineError, ValueError, IndexError):
            continue
        if all(abs(v) < 1e-9 for v in net.values()) and abs(charge) < 1e-9:
            return left, right
    return None


def _stored_steps() -> dict:
    """{(start, op): step}: the JSON file's steps, then every reaction of the concept book with a balanced equation."""
    from types import SimpleNamespace

    from core.pipeline import inorg_products as IP
    from core.pipeline import inorg_qfirst as IQ
    from subject_config import get_subject_config
    steps = {(s["from"], s["op"]): s for s in _DATA["steps"]}
    have = {(s["from"], s["to"]) for s in _DATA["steps"]}
    own = set(have)
    config = get_subject_config("inorganic")
    with open(config["concept_book_path"], encoding="utf-8") as f:
        book = json.load(f)["structural_operators"]["add_reaction_step"]["valid_transformations"]
    adapter = SimpleNamespace(config=config, subject="inorganic")
    wrong, notes = IQ._traps(adapter), IP._load_variants()
    sources = {**{k: v for k, v in notes.get("hard", {}).items()},
               **{k: v["source"] for k, v in notes.get("naive_for_graph_edges", {}).items() if isinstance(v, dict) and "source" in v}}
    # first the ones with exact conditions: they stand in for the same reaction of the book
    beside = lambda e: "inorg_hard_traps_to_decide" in str(e.get("by"))        # another way to the same product: it replaces nothing
    for e in sorted(IQ._graph(adapter)["edges"].values(), key=lambda e: (beside(e), "equation" not in e)):
        said = IP._reaction(e)
        if e.get("synthetic") or (e["from"], e["to"]) in (own if beside(e) else have) or not said:
            continue
        found = next((x for t in e["tx_ids"] if (x := read_equation(str(book[t].get("mechanism", "")), e["from"], e["to"]))), None) or (
            read_equation(e["equation"], e["from"], e["to"]) if e.get("equation") else None)
        if not found:
            continue
        have.add((e["from"], e["to"]))
        op = said.split(", ", 1)[1] if ", " in said else "on its own"        # what is done to it, as our reactions print it
        step = {"from": e["from"], "op": op, "to": e["to"], "left": found[0], "right": found[1], "chapter": e["chapter"], "edge": e,
                "source": "; ".join([f"concept book {book[t]['id']}" for t in e["tx_ids"]] + ([e["source"]] if e.get("source") else []) + ([sources[e["id"]]] if e["id"] in sources else []))}
        for t in wrong.get(e["id"], [])[:1]:
            step["wrong"] = {"to": t["wrong"], "why": t["why"]}
        plain = notes.get("naive_for_graph_edges", {}).get(e["id"]) or (
            {"naive": e["naive"], "why": e["naive_why"]} if e.get("naive") else None)
        if "wrong" not in step and plain:          # no fact tells the two apart, but the amounts do
            step["wrong"] = {"to": plain["naive"], "why": plain["why"]}
        steps.setdefault((e["from"], op), step)
    return steps


def reaction(s, wrong=False) -> dict:
    """{"product", "in"/"out": {species: moles for one mole of the start}, "equation"} of a step, or of its wrong version."""
    if wrong and "out" not in s["wrong"]:
        # only the wrong product is stored: its amount follows from the atoms that the start brings in
        sid, body = s["wrong"]["to"], lambda x: chem.parse_formula(S.to_formula_charge(x)[0])[0]
        a, b = body(s["from"]), body(sid)
        shared = [x for x in b if x in a and x not in ("O", "H", "K", "Na")] or [x for x in b if x in a]
        if not shared:
            raise EngineError(f"{sid} has no atom of {s['from']}")
        n = a[shared[0]] / b[shared[0]]
        return {"product": sid, "in": {s["from"]: 1.0}, "out": {sid: n}, "equation": f"{s['from']} → {n:g} {sid} (wrong)",
                "partial": True}
    r = s["wrong"] if wrong else s
    if "left" in r:
        left, right = r["left"], r["right"]
    else:
        reactants, products = r.get("in", s["in"]), r["out"]
        n = chem.balance(reactants, products)
        left, right = dict(zip(reactants, n)), dict(zip(products, n[len(reactants):]))
    start = left[s["from"]]
    show = lambda side: " + ".join(f"{'' if n == 1 else f'{n:g}'}{x}" for x, n in side.items())
    return {"product": r["to"], "in": {x: n / start for x, n in left.items()}, "out": {x: n / start for x, n in right.items()},
            "equation": f"{show(left)} → {show(right)}"}


_REACTIONS = {}


def _reaction(key, wrong):
    if (key, wrong) not in _REACTIONS:
        _REACTIONS[key, wrong] = reaction(STEPS[key], wrong)
    return _REACTIONS[key, wrong]


def follow(start: str, ops, wrong_at=None):
    """[(step, reaction, moles of the step's start per mole of the first start)], the steps a student takes who gets step wrong_at
    wrong; None when that road ends (the wrong product does not react so)."""
    at, moles, road = start, 1.0, []
    for i, op in enumerate(ops):
        if (at, op) not in STEPS:
            return None
        r = _reaction((at, op), i == wrong_at)
        road.append((STEPS[at, op], r, moles))
        at, moles = r["product"], moles * r["out"][r["product"]]
    return road


STEPS = _stored_steps()


def _real_pairs() -> dict:
    """{(product, next product): real questions} for two steps that one real question joins."""
    ids = lambda s: set(re.findall(r"20\d\dP\d_Q\d+", s["source"]))
    # 2021P2_Q6 states separate facts on phosphorus acids, it joins no steps
    return {(a["to"], b["to"]): both for a in STEPS.values() for b in STEPS.values() if a["to"] == b["from"] and (both := (ids(a) & ids(b)) - {"2021P2_Q6"})}


_REAL_PAIRS = _real_pairs()


def copies(start, ops) -> set:
    """Real questions this path repeats: two of its steps come from the same one (P4 + NaOH, then CuSO4, is 2022 P1 Q5), or make
    the same two products in a row from another start (NH4Cl for (NH4)2SO4, then NiCl2, is 2018 P1 Q6 in disguise)."""
    seen, twice, steps = set(), set(), [s for s, _, _ in follow(start, ops)]
    for s in steps:
        ids = set(re.findall(r"20\d\dP\d_Q\d+", s["source"]))
        twice |= seen & ids
        seen |= ids
    for a, b in zip(steps, steps[1:]):
        twice |= _REAL_PAIRS.get((a["to"], b["to"]), set())
    return twice


_COMMON = {"H2O", "HCl", "HNO3", "H2SO4", "NaOH", "O2", "H2", "K", "I", "H", "O", "N", "S", "C", "A", "B", "D", "P", "Q", "R", "X", "Y", "Z", "J", "G", "T",
           "II", "III", "IV"}


@functools.lru_cache(maxsize=1)
def _real_formulas() -> dict:
    """{real JEE Advanced question: the formulas its text names}, common reagents and the line of atomic masses left out."""
    out = {}
    for f in glob.glob(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "data", "jee_advanced", "*.json")):
        with open(f, encoding="utf-8") as h:
            for q in json.load(h)["questions"]:
                text = re.split(r"\[?Given|Atomic (?:mass|number)", q["question_text"])[0].translate(_ASCII)
                found = set(re.findall(r"(?<![A-Za-z])(?:\[?(?:[A-Z][a-z]?\d*|\((?:[A-Z][a-z]?\d*)+\)\d*)+\]?\d*)(?![a-z])", text)) - _COMMON
                if str(q.get("topic")).startswith("Inorg") and len(found) >= 2:
                    out[q["id"].replace("_Chem", "")] = found
    from core.pipeline.inorg_products import _load_variants
    return {**out, **{i: set(q["formulas"]) for i, q in _load_variants().get("real_questions_not_stored", {}).items() if i != "_about"}}


def built_like(start, ops, asked) -> list:
    """Real questions this one repeats in another dress: everything they name is on our road, and what we ask about is among it (moles of HF
    from XeF4 by way of XeF6, and the real 2022P2_Q4: from Xe; the comparison of texts did not see it, 2027-01-02)."""
    here = {x for _, r, _ in follow(start, ops) for x in (*r["in"], *r["out"])}
    elements = {el for x in here for el in re.findall(r"[A-Z][a-z]?", x)}
    on_road = lambda f: f in here or re.fullmatch(r"[A-Z][a-z]?", f) and f in elements
    return sorted(i for i, named in _real_formulas().items() if named & set(asked) and all(on_road(f) for f in named))


def _weighable(s) -> bool:
    """Every species of the step has atomic masses in our table (Te has none)."""
    try:
        r = reaction(s)
        return all(chem.molar_mass(S.to_formula_charge(x)[0]) for x in (*r["in"], *r["out"], *([s["wrong"]["to"]] if "wrong" in s else ())))
    except (EngineError, ValueError, KeyError):
        return False


def _paths() -> list:
    """Every (start, ops, traps) a question can use, found once."""
    out, by_start = [], {}
    for (frm, op), s in STEPS.items():
        if not _weighable(s):
            continue
        by_start.setdefault(frm, []).append(op)

    def walk(start, at, ops, seen):
        for op in by_start.get(at, ()):
            s = STEPS[at, op]
            if s["to"] in seen or (at, s["to"]) in LEFT_OUT:
                continue
            path = (*ops, op)
            road = follow(start, path)
            traps = [{"step": i, "right": x["to"], "wrong": x["wrong"]["to"], "why": x["wrong"]["why"], "source": x["source"]}
                     for i, (x, _, _) in enumerate(road)
                     if x.get("wrong") and follow(start, path, i)]     # a wrong product that reacts no further traps nobody
            if len(path) >= MIN_STEPS and traps and not copies(start, path):
                out.append((start, path, traps))
            if len(path) < MAX_STEPS:
                walk(start, s["to"], path, seen | {s["to"]})
    for start in by_start:
        if not re.search(r"[+-]$", start) and "·" not in start:      # something that can be weighed
            walk(start, start, (), {start})
    return out


PATHS = _paths()


_NEEDS = {"any": "any substance", "neutral": "one that can be weighed (no ion)", "product": "a product", "gas": "a gas",
          "step": "a product, for its step", "reagent": "a reagent", "solution": "a reagent used in solution", "soluble": "a soluble product",
          "start": "the start", "last": "the last product", "trapped": "a trapped product"}


def _needs(want) -> str:
    return " that is also ".join(_NEEDS[w] for w in want.split("+"))


def _table(cand) -> dict:
    return A.refs(A.Road(follow(cand["_linked"]["start"], cand["_linked"]["ops"])))


def build(cand, design, rng) -> tuple:
    """(ask, None) for what the designer chose, with numbers put in, or (None, why it cannot be used)."""
    L, table = cand["_linked"], _table(cand)
    road = follow(L["start"], L["ops"])
    wrong = [follow(L["start"], L["ops"], t["step"]) for t in L["traps"]]
    kind, about, told = design.get("kind"), design.get("about"), design.get("given")
    if kind not in A.ASKS:
        return None, f"kind {kind!r} is not in the list"
    want = A.ASKS[kind][1]
    if not isinstance(about, list) or len(about) != len(want) or any(x not in table for x in about) or len(set(about)) != len(about):
        return None, f"{kind} needs {len(want)} different substance id(s) of the list in \"about\", not {about!r}"
    for x, w in zip(about, want):
        if not (x.startswith("product_") if w == "step" else set(w.split("+")) <= table[x][1]):
            return None, f"{kind} needs {_needs(w)}; {x} ({table[x][0]}) is not"
    if kind in A.NO_AMOUNT:
        told = None
    elif not isinstance(told, dict) or told.get("id") not in table:
        return None, f"{kind} needs \"given\": a substance id of the list and a form"
    elif told["id"] in about:
        return None, "what is given is what is asked"
    if real := built_like(L["start"], L["ops"], [table[x][0] for x in about]):
        return None, f"this is built like the real question {real[0]}"
    seen = [table[x] for x in about] + ([table[told["id"]]] if told else [])
    first, last = min(t[2] for t in seen), max(t[3] for t in seen)
    if not kind.startswith("gas_total") and (last - first if len(seen) > 1 else last) < 2:
        return None, "what is given and what is asked lie in the same step: nothing is linked"
    why = "its value cannot be worked out from the stored chemistry"
    moles = [L["moles"], *rng.sample(_DATA["moles"], len(_DATA["moles"]))]
    for m in moles if told else moles[:1]:
        given = None
        if told:
            given = next((g for g in A.given_choices(A.Road(road), table, m, rng) if (g["ref"], g["form"]) == (told["id"], told.get("form"))), None)
            if given is None:
                return None, f"{told['id']} ({table[told['id']][0]}) cannot be given as {told.get('form')!r}"
        for p in rng.sample(A.NUMBERS.get(kind, (None,)), len(A.NUMBERS.get(kind, (None,)))):
            ask = {"kind": kind, "refs": about, "p": p, "given": given}
            if kind in A.RELATIVE:
                base = A.value(road, {"kind": "mass", "refs": ["start" if A.RELATIVE[kind] == "start" else about[0]], "given": given})
                if not base:
                    continue
                ask["p"] = A._sig(p * base)
            v = A.value(road, ask)
            if v is None:
                continue
            if not 0.1 <= abs(v) <= 5000:
                why = f"the answer ({v:.3g}) is too small or too large for a question"
                continue
            if any(_differs(v, A.value(w, ask, right=False)) for w in wrong):
                return ask, None
            why = "no trap changes the answer: a student who takes the wrong product gets the same number"
    return None, why


def _differs(right, wrong) -> bool:
    return wrong is not None and abs(wrong - right) > max(MIN_GAP * max(abs(right), abs(wrong)), 0.02)


TRAPS_OF = {(f"linked:{start}", *(f"op:{o}" for o in ops)): traps for start, ops, traps in PATHS}


def easy_chance(hard) -> float:
    """The chance of an easy trap against 1 for a hard one: half, and less when the easy ones are so many that they would crowd
    the hard ones out. Together they come at most as often as the hard ones."""
    hard = list(hard)
    return min(0.5, sum(hard) / max(1, len(hard) - sum(hard))) or 0.5


def trap_weight(traps) -> float:
    """A hard trap counts 1 (inorg_products.level: proven by student results, or not measured), an easy one half."""
    from core.pipeline.inorg_products import level
    return sum(0.5 if level(t["source"]) == "easy" else 1 for t in traps)


def candidate(start, ops, traps, used=None) -> dict:
    """The candidate of a question on one path. used: {kind of thing asked: how often}, for the designer."""
    road = follow(start, ops)
    nodes = [start] + [r["product"] for _, r, _ in road]
    return {"edges": [f"linked:{start}", *(f"op:{o}" for o in ops)], "nodes": nodes,
            "chapters": list(dict.fromkeys(s["chapter"] for s, _, _ in road)), "txs": [], "trap_ids": [], "description": " → ".join(nodes),
            "_linked": {"start": start, "ops": list(ops), "traps": traps, "moles": _DATA["moles"][0], "used": dict(used or {}),
                        "weight": trap_weight(traps)},
            "_hint": "Write the balanced equation of every step first; one product is not the one that comes to mind first."}


def draw(rng, tried=(), used=None, bad=(), uses=None):
    """A candidate for one question, or None; bad: reaction ids that a product check refused; uses: {trapped product: earlier
    questions}, a used one is drawn less. First how many traps, then a trap, then a path with it: some fit many paths."""
    tried = {tuple(t) for t in tried or ()}
    more = rng.random() < MORE_TRAPS
    for several in (more, not more):
        pool = {}
        for start, ops, traps in PATHS:
            key = (f"linked:{start}", *(f"op:{o}" for o in ops))
            if (len(traps) > 1) == several and key not in tried and not (bad and any(s.get("edge", {}).get("id") in bad for s, _, _ in follow(start, ops))):
                pool.setdefault((traps[0]["right"], traps[0]["wrong"]), []).append((key, start, ops, traps))
        if pool:
            names = sorted(pool)
            hard = {n: any(trap_weight([t]) == 1 for *_, ts in pool[n] for t in ts if (t["right"], t["wrong"]) == n) for n in names}
            easy = easy_chance(hard.values())
            trap = rng.choices(names, [(1 if hard[n] else easy) * (1 + (uses or {}).get(n[0], 0)) ** -2 for n in names])[0]
            key, start, ops, traps = rng.choice(pool[trap])
            cand = candidate(start, ops, traps, used)
            cand["_linked"]["moles"] = rng.choice(_DATA["moles"])
            return cand
    return None


# ── design and write: models choose and word, code decides ───────────────────

def steps_text(cand) -> str:
    L, lines = cand["_linked"], []
    for i, (s, r, _) in enumerate(follow(L["start"], L["ops"]), 1):
        op = OPS.get(s["op"])
        done = op["text"].format(s=s["from"], t=s["to"]) if op else f"{s['from']} gives {s['to']} ({s['op']})"
        left = [x for x in r["out"] if x not in (s["to"], "H2O")]
        lines.append(f"Step {i}: {done}. Equation: {r['equation']}" + (f" (also in the vessel: {', '.join(left)}, and any excess reagent)" if left else ""))
    return "\n".join(lines)


def check(cand) -> list:
    """Stage 1, as for reaction questions: GPT-6 Luna names the product of every concept-book step blind; what differs from ours.
    The steps of the JSON file were checked the same way once, equation included (outputs/stage1_check_linked_20270102.json)."""
    from core.pipeline import inorg_qfirst as IQ
    if "_two" in cand:                             # two halves, two routes (inorg_two.py)
        from core.pipeline import inorg_two
        return inorg_two.check(cand)
    L = cand["_linked"]
    edges = [s["edge"] for s, _, _ in follow(L["start"], L["ops"]) if "edge" in s]
    return IQ.check_products({"_path": edges, "_known": True}) if edges else []


def traps_text(cand) -> str:
    return "\n".join(f"- step {t['step'] + 1}: a student may take {t['wrong']} for {t['right']}" + (
        " but with the wrong equation" if t["wrong"] == t["right"] else "") + f" ({t['why']})" for t in cand["_linked"]["traps"])


def _given(cand, ask, show=lambda sid: sid) -> str:
    g, L = ask["given"], cand["_linked"]
    return A.given_text(g, A.label(A.Road(follow(L["start"], L["ops"])), g["ref"], show)) if g else ""


def workable(cand) -> dict:
    """{kind: {(ids asked about): [ids that can be given]}}: every choice whose answer changes for a student who falls for a trap. The
    designer chooses among them; before 2027-01-02 it was told the rules only, and most of its choices were sent back."""
    L = cand["_linked"]
    if "workable" in L:
        return L["workable"]
    table, out, rng = _table(cand), {}, random.Random(0)
    forms = {}
    for g in A.given_choices(A.Road(follow(L["start"], L["ops"])), table, L["moles"], rng):
        forms.setdefault(g["ref"], g["form"])
    for kind, (_g, want, _text, _f) in A.ASKS.items():
        fits = [[x for x in table if (x.startswith("product_") if w == "step" else set(w.split("+")) <= table[x][1])] for w in want]
        for about in itertools.product(*fits):
            if kind.endswith("_sum") and about[::-1] in out.get(kind, {}):        # A + B is B + A
                continue
            told = [None] if kind in A.NO_AMOUNT else [{"id": x, "form": form} for x, form in forms.items()]
            good = [t and t["id"] for t in told if not build(cand, {"kind": kind, "about": list(about), "given": t}, rng)[1]]
            if good:
                out.setdefault(kind, {})[about] = good
    L["workable"] = out
    return out


def choices_text(cand) -> str:
    """The substances and the things to ask that work on these steps, for the designer."""
    blanks = {"s": "…", "e": "its key element", "start": "the start", "p": "…"}
    lines = []
    for k, ways in workable(cand).items():
        lines.append(f"- {k}: {A.ASKS[k][2].format('A', 'B', **blanks)}")
        by_given = {}
        for about, told in ways.items():
            by_given.setdefault(", ".join(told) if told != [None] else "null", []).append(json.dumps(list(about)))
        lines += [f"    given {told}: about {' or '.join(abouts)}" for told, abouts in by_given.items()]
    kinds = "\n".join(lines)
    L = cand["_linked"]
    known = {g["ref"]: [] for g in A.given_choices(A.Road(follow(L["start"], L["ops"])), _table(cand), 0.1, random.Random(0))}
    for g in A.given_choices(A.Road(follow(L["start"], L["ops"])), _table(cand), 0.1, random.Random(0)):
        known[g["ref"]].append(g["form"])
    subs = "\n".join(f"- {ref}: {x[0]} ({', '.join(sorted(x[1] - {'any', 'neutral'})) or 'by-product'})"
                     + (f"; can be given as {', '.join(known[ref])}" if ref in known else "") for ref, x in _table(cand).items())
    used = [k for k, n in sorted(cand["_linked"].get("used", {}).items(), key=lambda x: -x[1]) if k][:8]
    return f"SUBSTANCES (id: formula):\n{subs}\n\nTHINGS TO ASK that work on these steps (whoever falls for the trap gets another number); take one of them, no other:\n{kinds}" + (
        f"\n\nAsked often in earlier questions, take another kind if one is as good: {', '.join(used)}" if used else "")


def check_design(cand, design) -> str | None:
    """Why the designer's choice cannot be used, or None."""
    L = cand["_linked"]
    hidden = design.get("hidden")
    # also a product beside the path may be hidden: CuI next to the I2 that goes on
    made = {x for _, r, _ in follow(L["start"], L["ops"]) for x in r["out"]}
    if not isinstance(hidden, dict) or not set(hidden.values()) <= made or any(not re.fullmatch(r"[A-Z]", str(k)) for k in hidden):
        return f"hidden {hidden!r} must give a capital letter for products of the steps"
    if L.get("exceptions") and (problem := EX.choice_problem(design.get("statements"), L["exceptions"])):
        return problem
    for sid in sorted({t["right"] for t in L["traps"]} - set(hidden.values())):       # a trapped product is always hidden
        hidden[next(x for x in "XYZWQR" if x not in hidden)] = sid
    return None


def key(cand, ask) -> ChainResult:
    """The answer and the trap answers, from the stored steps alone."""
    L = cand["_linked"]
    road = follow(L["start"], L["ops"])
    right = A.value(road, ask)
    whole = ask["kind"] in A.WHOLE and float(right).is_integer()
    traps = []
    for t in L["traps"]:
        w = A.value(follow(L["start"], L["ops"], t["step"]), ask, right=False)
        if _differs(right, w):
            traps.append({"id": f"wrong_{t['wrong']}", "desc": f"takes {t['wrong']} for {t['right']}: {t['why']}",
                          "step": t["step"] + 1, "wrong_answer": round(w, 2)})
    scale = 1.0
    if ask["given"]:
        scale = A.value(road, {"kind": "moles", "refs": ["start"], "given": ask["given"]})
    trace = []
    for s, r, m in road:
        trace.append({"tx": [], "src": s["from"], "dst": s["to"], "formula": f"{r['equation']} (source: {s['source']})",
                      "inputs": {f"moles of {s['from']}": float(f"{m * scale:.4g}")},
                      "outputs": {f"moles of {s['to']}": float(f"{m * scale * r['out'][s['to']]:.4g}")}})
    res = ChainResult(answer=int(right) if whole else round(right, 2), unit="", kind="count" if whole else "number",
                      asks=A.ask_text(ask, road), trace=trace, traps=traps, constants=[])
    res.tolerance = 0.001 if whole else 0.01
    res.options = []
    res.form = f"inorganic_linked:{ask['kind']}"
    res.given = _given(cand, ask)
    return res


def design_question(subject_name: str, cand, previous=None, problem=None) -> dict:
    from core.pipeline.qf_design import finish_design
    extra = f"""
TWO PARTS. The answer is m + n: m is the number you chose, n is how many of three approved facts are correct. Choose
"statements": three of these, each in its "true" or "false" version, not all alike, the ones a good student misjudges most easily:
{EX.listing(cand["_linked"]["exceptions"])}
""" if cand["_linked"].get("exceptions") else ""
    redo = f"\nYOUR EARLIER CHOICE {json.dumps(previous, ensure_ascii=False)} cannot be used: {problem}. Choose again.\n" if problem else ""
    field = ', "statements": [{"id": "...", "version": "true or false"}]' if extra else ""
    prompt = f"""You are a senior JEE Advanced {subject_name} paper setter. DESIGN (do not write) ONE numerical question that would
sit among the hardest of a real paper, on these linked steps (true chemistry; change nothing and add no other reaction):
{steps_text(cand)}

THE TRAP a good student may fall for. Whoever falls for it must get another final number:
{traps_text(cand)}

{choices_text(cand)}
{redo}
Choose yourself, as a paper setter would. Before you answer, solve your question as a top student would: if it is two routine lines, or if the text or
one of the statements shows the trap, choose again.
- "kind": what is asked at the end, the one that makes the HARDEST fair question here. The student must work out the hidden products,
  take the right equations through at least two steps and then do something more. A plain mass or number of moles is rarely the best.
- "about": the substance id(s) it is asked about, A first, then B. It must make chemical sense: a quantity that a chemist would want
  to know of that substance in this experiment, never a sum of things that have nothing to do with each other.
- "given": {{"id": the substance whose amount the student is told, "form": "mass", "moles", "gas" or "solution"}}, in another step than
  what is asked. Giving something late and asking for something early is often harder. null for kinds without an amount. Code puts in
  the numbers and works out the key.
- "hidden": the products the student has to work out, as {{"X": "<formula>"}}. Hide every trapped product. What is told must fit the
  tempting wrong product too, or the trap is gone.
- "story": in two or three sentences, what is done and observed. Before each next step say how the product is taken out of the vessel when
  something else there would react too (I2 is extracted from CuI before chlorine water is added). All of it in an order and a setting of your own. Do not rebuild a real JEE
  question. Name no colour that tells a hidden product (a purple salt is KMnO4), and do not say what kind of substance it is when that tells it.
{extra}{question_review.lessons_block("inorganic", cand["nodes"])}
Return JSON: {{"kind": "...", "about": ["id"], "given": {{"id": "...", "form": "..."}}, "hidden": {{"X": "formula"}}, "story": "...", "why_hard": "one sentence"{field}}}"""
    from core.pipeline.inorg_qfirst import DESIGN_CAP, DESIGN_LEVEL
    think = {"max_tokens": DESIGN_CAP, "reasoning_effort": DESIGN_LEVEL} \
        if models.DESIGNER.startswith("google/gemini-3") else {"max_tokens": 8000}
    try:
        return models.ask_json("designer", models.DESIGNER, "You design hard chemistry exam questions. Output JSON only.",
                               prompt, temperature=0.9, retry_cut_off=False, **think)
    except CutOffError as e:
        return finish_design(prompt, e)


def _letters(design):
    """show() for texts: the letter of a hidden product, else the formula."""
    back = {v: k for k, v in design["hidden"].items()}
    return lambda sid: back.get(sid, sid)


def write_question(subject_name: str, cand, design, result, previous=None, found=()) -> dict:
    """The stem, without the atomic masses and the rounding line, which code adds."""
    L, show = cand["_linked"], _letters(design)
    ask = L["ask"]
    asked = A.ask_text(ask, follow(L["start"], L["ops"]), show)
    two = ("- The question has two parts. Call the number under ASKED m. Say that n is the number of correct statements among (P), (Q) and (R) "
           "given below, and ask for m + n. Code prints the three statements after your text: do not write or describe them.\n"
           if L.get("exceptions") else "")
    examples = style_examples.stems("inorganic", "numerical", random.Random())
    redo = (f"\nYOUR PREVIOUS DRAFT, rejected:\n{previous}\nFix every one of these and change nothing that was right:\n"
            + "\n".join(f"- {p}" for p in found) + "\n") if previous else ""
    prompt = f"""Write ONE JEE Advanced {subject_name} question from this design, worded exactly as a real JEE Advanced paper words its
questions. Plain text, Unicode subscripts, no LaTeX.

The steps (true chemistry):
{steps_text(cand)}

DESIGN: {json.dumps({k: design.get(k) for k in ("hidden", "story")}, ensure_ascii=False)}
GIVEN: {_given(cand, ask, show) or "no amount at all"}
ASKED, in your own words but with every number, unit and condition in it: {asked}
{redo}
Rules:
- Never name or give the formula of a hidden product; call it by its letter as in the design. Never hint at the trap, and do not
  show a balanced equation.
- Keep every separation of the story (filtered, extracted, boiled off). State every reagent and condition needed, and that the reactions go to completion. Add no amount that is not under GIVEN or ASKED.
- If ASKED speaks of a step, say in the text which reaction is meant.
{two}- End with the question line and a blank: "... is ____." Do not write atomic masses, rounding or the answer; code adds them.
{style_examples.block(examples)}
Return JSON: {{"stem": "the question"}}"""
    out = models.ask_json("generator", models.GENERATOR, "You write chemistry exam questions. Output JSON only.",
                          prompt, temperature=0.7, max_tokens=3000)
    if not out.get("stem"):
        raise ValueError("the writer returned no stem")
    return {"stem": str(out["stem"]).strip(), "_style_examples": examples}


def names(text: str, sid: str) -> bool:
    """The text gives the formula itself (Cu is not named by CuSO₄)."""
    text = text.translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))
    return bool(re.search(r"(?<![A-Za-z0-9(\[])" + re.escape(sid) + r"(?![A-Za-z0-9(\[\]⁺⁻])", text))


_TELLING = "(?:purple|violet|magenta|pink|green|blue|orange|red|golden)"       # white, brown and yellow fit too many substances to tell
_AMOUNT = re.compile(r"(?<![\d.])(\d+(?:\.\d+)?)\s*(?:mg|kg|g|mmol|mol|moles?|mL|L|M|atm|%)(?![A-Za-z])")


def colour_hint(stem, hidden) -> str | None:
    """The words that give a hidden product away by its colour ("purple salt X")."""
    letters = f"[{''.join(hidden)}]"                                            # the designer may use A, B, C; "A purple ..." is an article
    hint = re.search(rf"\b{_TELLING}\b[^.,;]{{0,30}}\b{letters}\b|\b(?!A\b){letters}\b[^.,;]{{0,15}}\b{_TELLING}\b", stem)
    return hint and hint[0]


def evaluate(cand, design, q) -> list:
    """What the writer has to fix, found by code."""
    stem, L, out = q["stem"], cand["_linked"], []
    ask, road = L["ask"], follow(L["start"], L["ops"])
    reagents = {x for _, r, _ in road for x in r["in"]} - set(cand["nodes"][1:])
    hidden = {t["right"] for t in L["traps"]} | set(design["hidden"].values())
    for sid in sorted((hidden | {t["wrong"] for t in L["traps"]}) - reagents - {L["start"]}):
        if names(stem, sid):
            out.append(f"the question names {sid}, which the student has to work out or must not be warned of")
    told = _given(cand, ask) + " " + A.ask_text(ask, road)
    want, found = set(_AMOUNT.findall(told)), set(_AMOUNT.findall(stem))
    fixed = {"22.4", "1", "0.082"} | {n for s, _, _ in road for n in re.findall(r"\d+(?:\.\d+)?", s["op"])}
    if want - {"1"} - found:
        out.append(f"the question must state {', '.join(sorted(want - found))} exactly as in GIVEN and ASKED")
    if found - want - fixed:
        out.append(f"the question states an amount that is not in the design: {', '.join(sorted(found - want - fixed))}")
    if L.get("exceptions") and not (re.search(r"m\s*\+\s*n", stem) and "(R)" in stem):
        out.append("ask for m + n, with n the number of correct statements among (P), (Q) and (R) given below")
    if "→" in stem:
        out.append("do not show an equation")
    if hint := colour_hint(stem, design["hidden"]):
        out.append(f'"{hint}" tells the student what the hidden product is: leave the colour out')
    if not re.search(r"_{2,}", stem):
        out.append('end with the question line and a blank: "... is ____."')
    real = question_review.nearest_real(stem)
    if real:
        out.append(f"this is too close to the real question {real[0][0]}: build it up in another way")
    hit = style_examples.copied(stem, q.get("_style_examples"))
    if hit:
        out.append(f'the draft copies the wording of a real JEE question ("{hit}")')
    return out


def full_stem(cand, ask, result, stem) -> str:
    """The question as printed: with the statements of its second part, the atomic masses it needs and the rounding line."""
    if cand["_linked"].get("exceptions"):
        stem = f"{stem}\n{EX.block(cand['_linked']['picked'])}"
    if result.kind == "count":
        return f"{stem}\nGive the answer as an integer."
    L = cand["_linked"]
    g, used = ask["given"], []
    if ask["kind"] not in A.NO_MASS:
        used += ask["refs"] + ([g["ref"]] if g else [])
    elif g and g["form"] == "mass":
        used.append(g["ref"])
    sids = [A.Road(follow(L["start"], L["ops"])).find(x)[0] for x in used]
    sids += [t["wrong"] for t in L["traps"]] if used else []
    masses = f"\n[Given: atomic masses: {', '.join(chem.atomic_masses_used([S.to_formula_charge(x)[0] for x in sids]))}]" if used else ""
    return f"{stem}{masses}\nGive the answer rounded to two decimal places."


def make(subject_name: str, cand, bb):
    """(stem, result) of a question designed and written by models and keyed by code, or None."""
    if "_two" in cand:
        from core.pipeline import inorg_two
        return inorg_two.make(subject_name, cand, bb)
    design, problem, ask = {}, None, None
    for attempt in range(1, DESIGN_TRIES + 1):
        chosen = {k: design.get(k) for k in ("kind", "about", "given", "statements") if design.get(k)}
        try:
            design = design_question(subject_name, cand, chosen, problem)
            problem = check_design(cand, design)
            if not problem:
                ask, problem = build(cand, design, random.Random())
        except ValueError as e:
            problem, design = str(e), {}
        bb.note("design", attempt=attempt, problem=problem,
                **{k: design.get(k) for k in ("kind", "about", "given", "hidden", "story", "why_hard", "statements")})
        if not problem:
            break
        print(f"    design sent back: {problem[:160]}")
    if problem:
        return None
    cand["_linked"]["ask"] = ask
    result = key(cand, ask)
    if cand["_linked"].get("exceptions"):
        cand["_linked"]["picked"] = design["statements"]
        EX.add_count(result, design["statements"])
    print(f"  [design] gives {result.given or 'no amount'}; asks {result.asks}")
    # the reviewers see what the key answers, so a question that asks something else is caught
    facts = result.trace + [{"tx": [], "src": "what the key answers", "dst": result.asks, "formula": f"given: {result.given or 'no amount'}",
                             "inputs": {}, "outputs": {result.asks: result.answer}}]
    previous, found = None, []
    for attempt in range(1, WRITE_TRIES + 1):
        try:
            q = write_question(subject_name, cand, design, result, previous, found)
        except ValueError as e:
            print(f"    question reply unusable: {str(e)[:120]}")
            continue
        probs, stem = evaluate(cand, design, q), full_stem(cand, ask, result, q["stem"])
        if not probs:
            probs = question_review.problems(stem, facts)
            if probs and probs[0].startswith("not reviewed by"):      # an outage, not a fault: ask again once
                probs = question_review.problems(stem, facts)
                if probs and probs[0].startswith("not reviewed by"):
                    print(f"    {probs[0]}: asked twice, question dropped")
                    return None
            question_review.remember("inorganic", probs, cand["nodes"])
        bb.note("question", attempt=attempt, stem=q["stem"], problems=probs)
        if not probs:
            return stem, result
        print(f"    rejected: {'; '.join(probs)[:220]}")
        previous, found = q["stem"], found + [p for p in probs if p not in found]
    return None
