"""
inorg_two.py: amount questions of INORGANIC with two routes. A sample is split into two equal halves, each half goes its own way, and the
answer joins both, so that two hard traps stand in one question.

The author, 2027-01-02: "I need hard questions". Of ten real questions that ask for an amount through reactions the student has to find, the
three hardest (0.25, 0.94 and 1.78 % fully right) hold two separate traps that change the number, nearly all others one (5 to 42 %). Of our
135 linked sequences 132 hold one. No reaction is new here: the routes are stored steps.

Gemini picks the pair and what is asked, models word it; the key is code's. Only questions are offered whose number changes for the student who
falls for the trap of the first route alone, and for the one who falls for that of the second alone.
"""

from __future__ import annotations

import functools
import itertools
import json
import random
import re

from core import models
from core.engine import chem
from core.engine.base import ChainResult, EngineError
from core.engine.inorganic import species as S
from core.pipeline import inorg_asks as A
from core.pipeline import inorg_linked as L
from core.pipeline import question_review, style_examples

KINDS = {"mass": "the mass (in g) of B, when the mass of A from the other half is told",
         "mass_sum": "the combined mass (in g) of A and B, when the mass of the whole sample is told",
         "mass_ratio": "the ratio of the mass of A to the mass of B (no amount told)",
         "mole_ratio": "the ratio of the number of moles of A to that of B (no amount told)"}
MOST_STEPS = 5           # of both routes together
_LETTERS = "XYZWQRABCDE"


def _hard(t) -> bool:
    from core.pipeline.inorg_products import level
    return level(t["source"]) != "easy"


def _ids(start, ops) -> set:
    return {q for s, _, _ in L.follow(start, ops) for q in re.findall(r"20\d\dP\d_Q\d+", s["source"])}


@functools.lru_cache(maxsize=1)
def pairs() -> dict:
    """{"W3": (start, (ops, traps), (ops, traps))}: two routes from one start, each with its own hard trap, that have no product, no real
    question and no hard trap in common, and none of which names a product of the other among its reagents."""
    routes = {}
    for start, ops, traps in L.PATHS:
        routes.setdefault(start, []).append((ops, traps))
    for (start, op), s in L.STEPS.items():                          # a route may be one step
        if "wrong" in s and not re.search(r"[+-]$", start) and "·" not in start and L._weighable(s) and (start, s["to"]) not in L.LEFT_OUT:
            routes.setdefault(start, []).append(((op,), [{"step": 0, "right": s["to"], "wrong": s["wrong"]["to"], "why": s["wrong"]["why"], "source": s["source"]}]))
    out = []
    for start, found in routes.items():
        found = [(ops, traps) for ops, traps in found if any(map(_hard, traps))]
        for (o1, t1), (o2, t2) in itertools.combinations(found, 2):
            if not 3 <= len(o1) + len(o2) <= MOST_STEPS:
                continue
            r1, r2 = L.follow(start, o1), L.follow(start, o2)
            made = [{r["product"] for _, r, _ in r1} | {t["wrong"] for t in t1}, {r["product"] for _, r, _ in r2} | {t["wrong"] for t in t2}]
            used = [{x for _, r, _ in road for x in r["in"]} for road in (r1, r2)]
            if made[0] & (made[1] | used[1]) or made[1] & used[0] or _ids(start, o1) & _ids(start, o2):
                continue
            cand = _cand(start, (o1, t1), (o2, t2))
            if workable(cand):
                out.append((start, (o1, t1), (o2, t2)))
    return {f"W{n}": p for n, p in enumerate(out, 1)}


def _cand(start, one, two) -> dict:
    return {"_two": {"start": start, "routes": [one, two]}}


def candidate(pick, tried=(), bad=()) -> tuple:
    """(candidate, None) of a picked pair, or (None, why not)."""
    if pick.get("pair") not in pairs():
        return None, f"pair {pick.get('pair')!r} is not an id of the list"
    start, one, two = pairs()[pick["pair"]]
    roads = [L.follow(start, ops) for ops, _ in (one, two)]
    edges = [f"linked:{start}", *(f"op:{o}" for o in one[0]), "other half", *(f"op:{o}" for o in two[0])]
    if tuple(edges) in {tuple(t) for t in tried}:
        return None, "asked before"
    if any(s.get("edge", {}).get("id") in bad for road in roads for s, _, _ in road):
        return None, "holds a reaction whose product was not confirmed"
    ways = [[r["product"] for _, r, _ in road] for road in roads]
    traps = [*one[1], *two[1]]
    return {"edges": edges, "nodes": [start, *ways[0], *ways[1]], "chapters": list(dict.fromkeys(s["chapter"] for road in roads for s, _, _ in road)),
            "txs": [], "trap_ids": [], "description": f"{start} → {' → '.join(ways[0])} | {start} → {' → '.join(ways[1])}",
            # the run treats it as a linked question; no statements beside the amount
            "_linked": {"start": start, "ops": list(one[0]), "traps": traps, "exceptions": [], "weight": L.trap_weight(traps)},
            "_two": {"start": start, "routes": [one, two]},
            "_hint": "Work out each half by itself, with the balanced equation of every step, before you join them."}, None


def _roads(cand, wrong=(None, None)):
    T = cand["_two"]
    return [L.follow(T["start"], ops, w) for (ops, _), w in zip(T["routes"], wrong)]


def table(cand) -> dict:
    """{"1:product_2": (formula, what it is)} of everything that can be weighed in either half."""
    out = {}
    for n, road in enumerate(_roads(cand), 1):
        for ref, (sid, roles, *_r) in A.refs(A.Road(road)).items():
            if ref != "start" and "neutral" in roles:
                out[f"{n}:{ref}"] = (sid, "reagent" if "reagent" in roles else "product" if "product" in roles else "by-product")
    return out


def value(cand, ask, wrong=(None, None)) -> float | None:
    """The answer, also for a student who takes one step of a half wrong."""
    try:
        roads = [A.Road(r) for r in _roads(cand, wrong)]
        (i, a), (j, b) = ((int(x[0]) - 1, x[2:]) for x in ask["about"])
        get = (lambda n, ref: roads[n].mol(ref)) if ask["kind"] == "mole_ratio" else (lambda n, ref: roads[n].mass(ref))
        x, y = get(i, a), get(j, b)                                  # for one mole of the start in each half
        if not x or not y:
            return None
        if ask["kind"] == "mass":
            return ask["amount"] / x * y
        if ask["kind"] == "mass_sum":
            return ask["amount"] / 2 / chem.molar_mass(cand["_two"]["start"]) * (x + y)
        return x / y
    except (EngineError, ValueError, KeyError, TypeError, ZeroDivisionError):
        return None


def _slips(cand) -> list:
    """[(half, trap, the wrong steps)] of every hard trap."""
    return [(n, t, tuple(t["step"] if k == n else None for k in (0, 1))) for n, (_ops, traps) in enumerate(cand["_two"]["routes"]) for t in traps if _hard(t)]


def build(cand, design, rng) -> tuple:
    """(ask, None) for what the designer chose, with the amount put in, or (None, why it cannot be used)."""
    here, kind, about = table(cand), design.get("kind"), design.get("about")
    if kind not in KINDS:
        return None, f"kind {kind!r} is not in the list"
    if not isinstance(about, list) or len(about) != 2 or any(x not in here for x in about) or about[0][0] == about[1][0]:
        return None, f"\"about\" must name one substance of each half by its id, not {about!r}"
    roles = [here[x][1] for x in about]
    if "reagent" in (roles[:1] if kind == "mass" else roles):
        return None, "only the mass that is asked for may be that of a reagent"
    if here[about[0]][0] == here[about[1]][0]:
        return None, f"{here[about[0]][0]} stands in both halves"
    for ops, _ in cand["_two"]["routes"]:
        if real := L.built_like(cand["_two"]["start"], ops, [here[x][0] for x in about]):
            return None, f"this is built like the real question {real[0]}"
    why = "its value cannot be worked out"
    for m in rng.sample(L._DATA["moles"], len(L._DATA["moles"])):
        ask = {"kind": kind, "about": about}
        if kind == "mass":
            n, ref = int(about[0][0]) - 1, about[0][2:]
            ask["amount"] = A._sig(m * A.Road(_roads(cand)[n]).mass(ref))
        elif kind == "mass_sum":
            ask["amount"] = A._sig(2 * m * chem.molar_mass(cand["_two"]["start"]))
        v = value(cand, ask)
        if v is None or not 0.1 <= v <= 5000:
            why = "the answer is too small or too large for a question"
            continue
        fell = {n: any(L._differs(v, value(cand, ask, w)) for k, _t, w in _slips(cand) if k == n) for n in (0, 1)}
        if all(fell.values()):
            return ask, None
        return None, f"the hard trap of half {1 if not fell[0] else 2} does not change the answer"
    return None, why


def workable(cand) -> dict:
    """{kind: [(A, B)]}: every choice in which each half's hard trap changes the answer by itself."""
    T = cand["_two"]
    if "workable" not in T:
        here, out = table(cand), {}
        for kind in KINDS:
            for a, b in itertools.permutations(here, 2):
                if a[0] != b[0] and (kind in ("mass",) or a[0] == "1") and build(cand, {"kind": kind, "about": [a, b]}, random.Random(0))[0]:
                    out.setdefault(kind, []).append((a, b))
        T["workable"] = out
    return T["workable"]


def steps_text(cand) -> str:
    T = cand["_two"]
    return "\n".join(f"HALF {n}:\n" + L.steps_text({"_linked": {"start": T["start"], "ops": ops}}) for n, (ops, _) in enumerate(T["routes"], 1))


def traps_text(cand) -> str:
    return "\n".join(f"HALF {n}:\n" + L.traps_text({"_linked": {"traps": traps}}) for n, (_, traps) in enumerate(cand["_two"]["routes"], 1))


def menu() -> str:
    from core.pipeline.inorg_pick import _mark
    lines = []
    for i, (start, *routes) in pairs().items():
        ways = []
        for ops, traps in routes:
            way = ""
            for n, (s, _r, _m) in enumerate(L.follow(start, ops)):
                way += f" -> {s['to']}" + "".join(f" [trap{_mark(t['source']) if _hard(t) else ''}: {t['wrong']}]" for t in traps if t["step"] == n)
            ways.append(way[4:])
        lines.append(f"{i}: {start}: half 1 -> {ways[0]}; half 2 -> {ways[1]}")
    return "\n".join(lines)


def check(cand) -> list:
    """Stage 1: Luna names the products of every concept-book step of both halves blind."""
    from core.pipeline import inorg_qfirst as IQ
    edges = [s["edge"] for road in _roads(cand) for s, _, _ in road if "edge" in s]
    return IQ.check_products({"_path": edges, "_known": True}) if edges else []


def _show(cand, x, letters) -> str:
    n, ref = int(x[0]) - 1, x[2:]
    name = A.label(A.Road(_roads(cand)[n]), ref, lambda sid: letters.get(sid, sid))
    role = table(cand)[x][1]
    return f"{name} {'used' if role == 'reagent' else 'formed'} from the {('first', 'second')[n]} half"


def given_text(cand, ask, letters=None) -> str:
    start = letters.get(cand["_two"]["start"], cand["_two"]["start"]) if letters else cand["_two"]["start"]
    if ask["kind"] == "mass":
        return f"{ask['amount']:g} g of {_show(cand, ask['about'][0], letters or {})}"
    return f"{ask['amount']:g} g of {start} in all, before it is halved" if ask["kind"] == "mass_sum" else ""


def ask_text(cand, ask, letters=None) -> str:
    a, b = (_show(cand, x, letters or {}) for x in ask["about"])
    return {"mass": f"the mass (in g) of {b}", "mass_sum": f"the combined mass (in g) of {a} and {b}", "mass_ratio": f"the ratio of the mass of {a} to the mass of {b}",
            "mole_ratio": f"the ratio of the number of moles of {a} to the number of moles of {b}"}[ask["kind"]]


def key(cand, ask) -> ChainResult:
    """The answer and the trap answers, from the stored steps alone."""
    right = value(cand, ask)
    traps = []
    for n, (_ops, found) in enumerate(cand["_two"]["routes"]):
        for t in found:
            w = value(cand, ask, tuple(t["step"] if k == n else None for k in (0, 1)))
            if L._differs(right, w):
                traps.append({"id": f"wrong_{n + 1}_{t['wrong']}", "desc": f"half {n + 1}: takes {t['wrong']} for {t['right']}: {t['why']}", "step": n + 1, "wrong_answer": round(w, 2)})
    trace = [{"tx": [], "src": s["from"], "dst": s["to"], "formula": f"half {n}: {r['equation']} (source: {s['source']})",
              "inputs": {f"moles of {s['from']} for one mole of {cand['_two']['start']} in this half": float(f"{m:.4g}")},
              "outputs": {f"moles of {s['to']}": float(f"{m * r['out'][s['to']]:.4g}")}}
             for n, road in enumerate(_roads(cand), 1) for s, r, m in road]
    res = ChainResult(answer=round(right, 2), unit="", kind="number", asks=ask_text(cand, ask), trace=trace, traps=traps, constants=[])
    res.tolerance, res.options, res.form, res.given = 0.01, [], f"inorganic_two:{ask['kind']}", given_text(cand, ask)
    return res


def design_question(subject_name, cand, previous=None, problem=None) -> dict:
    from core.pipeline.inorg_qfirst import DESIGN_CAP, DESIGN_LEVEL
    here = table(cand)
    subs = "\n".join(f"- {x}: {sid} ({role})" for x, (sid, role) in here.items())
    ways = []
    for kind, found in workable(cand).items():
        by = {}
        for a, b in found:
            by.setdefault(a, []).append(b)
        ways.append(f"- {kind}: {KINDS[kind]}\n" + "\n".join(f"    A {a}: B {', '.join(bs)}" for a, bs in by.items()))
    redo = f"\nYOUR EARLIER CHOICE {json.dumps(previous, ensure_ascii=False)} cannot be used: {problem}. Choose again.\n" if problem else ""
    prompt = f"""You are a senior JEE Advanced {subject_name} paper setter. DESIGN (do not write) ONE numerical question that would sit among the
hardest of a real paper. A sample of {cand["_two"]["start"]} is divided into two equal halves, each half goes its own way, and the answer joins both
(true chemistry; change nothing and add no other reaction):
{steps_text(cand)}

THE TRAPS, one in each half. A student who falls for either gets another number, even if the other half is right:
{traps_text(cand)}

SUBSTANCES (id: formula):
{subs}

WHAT CAN BE ASKED; take one of these, no other:
{chr(10).join(ways)}
{redo}
Choose yourself, as a paper setter would:
- "kind" and "about": [A, B], the combination that makes the HARDEST fair question and that a chemist would want to know. Telling the mass of a product
  from the end of one half and asking about the other half is often the hardest: the student has to go back through one half and forward through the other.
- "hidden": the products the student has to work out, as {{"X": "<formula>"}}, of both halves. Hide every trapped product and every step between.
- "story": in three or four sentences, what is done with each half and what is observed, with every reagent and condition. Before each next step say how the
  product is taken out of the vessel when something else there would react too. What is told must fit the tempting wrong product too, or the trap is gone.
  No colour and no name of a class that tells a hidden product. Do not rebuild a real JEE question.
{question_review.lessons_block("inorganic", cand.get("nodes", []))}
Return JSON: {{"kind": "...", "about": ["id", "id"], "hidden": {{"X": "formula"}}, "story": "...", "why_hard": "one sentence"}}"""
    think = {"max_tokens": DESIGN_CAP, "reasoning_effort": DESIGN_LEVEL} if models.DESIGNER.startswith("google/gemini-3") else {"max_tokens": 8000}
    return models.ask_json("designer", models.DESIGNER, "You design hard chemistry exam questions. Output JSON only.", prompt, temperature=0.9, **think)


def check_design(cand, design) -> str | None:
    """Why the designer's hidden products cannot be used, or None; a trapped product it forgot is given a letter."""
    made = {x for road in _roads(cand) for _, r, _ in road for x in r["out"]}
    hidden = design.get("hidden")
    if not isinstance(hidden, dict) or not set(hidden.values()) <= made or any(not re.fullmatch(r"[A-Z]", str(k)) for k in hidden):
        return f"hidden {hidden!r} must give a capital letter for products of the steps"
    for sid in sorted({t["right"] for _, traps in cand["_two"]["routes"] for t in traps} - set(hidden.values())):
        hidden[next(x for x in _LETTERS if x not in hidden)] = sid
    return None


def write_question(subject_name, cand, design, ask, previous=None, found=()) -> dict:
    letters = {v: k for k, v in design["hidden"].items()}
    examples = style_examples.stems("inorganic", "numerical", random.Random())
    redo = (f"\nYOUR PREVIOUS DRAFT, rejected:\n{previous}\nFix every one of these and change nothing that was right:\n" + "\n".join(f"- {p}" for p in found) + "\n") if previous else ""
    prompt = f"""Write ONE JEE Advanced {subject_name} question from this design, worded exactly as a real JEE Advanced paper words its
questions. Plain text, Unicode subscripts, no LaTeX.

A sample of {cand["_two"]["start"]} is divided into two equal halves. The steps (true chemistry):
{steps_text(cand)}

DESIGN: {json.dumps({k: design.get(k) for k in ("hidden", "story")}, ensure_ascii=False)}
GIVEN: {given_text(cand, ask, letters) or "no amount at all"}
ASKED, in your own words but with every number and unit in it: {ask_text(cand, ask, letters)}
{redo}
Rules:
- Say that the sample is divided into two equal halves (or parts), and what is done with each.
- Never name or give the formula of a hidden product; call it by its letter as in the design. Never hint at a trap: no telling colour, no class of substance
  that gives it away. Do not show an equation.
- Keep every separation of the story. State every reagent and condition needed, and that the reactions go to completion. Add no amount that is not under GIVEN.
- End with the question line and a blank: "... is ____." Do not write atomic masses, rounding or the answer; code adds them.
{style_examples.block(examples)}
Return JSON: {{"stem": "the question"}}"""
    out = models.ask_json("generator", models.GENERATOR, "You write chemistry exam questions. Output JSON only.", prompt, temperature=0.7, max_tokens=3000)
    if not out.get("stem"):
        raise ValueError("the writer returned no stem")
    return {"stem": str(out["stem"]).strip(), "_style_examples": examples}


def evaluate(cand, design, ask, q) -> list:
    """What the writer has to fix, found by code."""
    stem, out, roads, start = q["stem"], [], _roads(cand), cand["_two"]["start"]
    traps = [t for _, found in cand["_two"]["routes"] for t in found]
    made = {r["product"] for road in roads for _, r, _ in road}
    reagents = {x for road in roads for _, r, _ in road for x in r["in"]} - made
    for sid in sorted(({t[k] for t in traps for k in ("right", "wrong")} | set(design["hidden"].values())) - reagents - {start}):
        if L.names(stem, sid):
            out.append(f"the question names {sid}, which the student has to work out or must not be warned of")
    if not re.search(r"\bhalves\b|\b(?:equal|identical) (?:parts|portions|halves|amounts|samples)\b", stem, re.I):
        out.append("say that the sample is divided into two equal halves")
    want, found = set(L._AMOUNT.findall(given_text(cand, ask))), set(L._AMOUNT.findall(stem))
    fixed = {n for road in roads for s, _, _ in road for n in re.findall(r"\d+(?:\.\d+)?", s["op"])} | {"1"}
    if want - found:
        out.append(f"the question must state {', '.join(sorted(want - found))} exactly as in GIVEN")
    if found - want - fixed:
        out.append(f"the question states an amount that is not in the design: {', '.join(sorted(found - want - fixed))}")
    if "→" in stem:
        out.append("do not show an equation")
    if hint := L.colour_hint(stem, design["hidden"]):
        out.append(f'"{hint}" tells the student what the hidden product is: leave the colour out')
    if not re.search(r"_{2,}", stem):
        out.append('end with the question line and a blank: "... is ____."')
    if real := question_review.nearest_real(stem):
        out.append(f"this is too close to the real question {real[0][0]}: build it up in another way")
    if hit := style_examples.copied(stem, q.get("_style_examples")):
        out.append(f'the draft copies the wording of a real JEE question ("{hit}")')
    return out


def full_stem(cand, ask, stem) -> str:
    sids = [] if ask["kind"] == "mole_ratio" else [table(cand)[x][0] for x in ask["about"]] + ([cand["_two"]["start"]] if ask["kind"] == "mass_sum" else [])
    sids += [t["wrong"] for _, traps in cand["_two"]["routes"] for t in traps] if sids else []          # or the list would rule the wrong ones out
    masses = f"\n[Given: atomic masses: {', '.join(chem.atomic_masses_used([S.to_formula_charge(x)[0] for x in sids]))}]" if sids else ""
    return f"{stem}{masses}\nGive the answer rounded to two decimal places."


def make(subject_name, cand, bb):
    """(stem, result) of a question designed and written by models and keyed by code, or None."""
    design, problem, ask = {}, None, None
    for attempt in range(1, L.DESIGN_TRIES + 1):
        chosen = {k: design.get(k) for k in ("kind", "about") if design.get(k)}
        try:
            design = design_question(subject_name, cand, chosen, problem)
            problem = check_design(cand, design)
            if not problem:
                ask, problem = build(cand, design, random.Random())
        except ValueError as e:
            problem, design = str(e), {}
        bb.note("design", attempt=attempt, problem=problem, **{k: design.get(k) for k in ("kind", "about", "hidden", "story", "why_hard")})
        if not problem:
            break
        print(f"    design sent back: {problem[:160]}")
    if problem:
        return None
    result = key(cand, ask)
    print(f"  [design] gives {result.given or 'no amount'}; asks {result.asks}")
    facts = result.trace + [{"tx": [], "src": "what the key answers", "dst": result.asks, "formula": f"two equal halves; given: {result.given or 'no amount'}",
                             "inputs": {}, "outputs": {result.asks: result.answer}}]
    previous, found = None, []
    for attempt in range(1, L.WRITE_TRIES + 1):
        try:
            q = write_question(subject_name, cand, design, ask, previous, found)
        except ValueError as e:
            print(f"    question reply unusable: {str(e)[:120]}")
            continue
        probs, stem = evaluate(cand, design, ask, q), full_stem(cand, ask, q["stem"])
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
