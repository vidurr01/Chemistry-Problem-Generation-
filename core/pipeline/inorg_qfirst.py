"""
inorg_qfirst.py — the question-first flow for INORGANIC chemistry (same pattern as physical's qfirst.py).

    draw       a random walk of 2-4 reactions in the inorganic graph (knowledge/reaction_graph_inorg.json), kept
               only if a species after the start has a property code can compute (core/engine/inorganic/species)
    design     the designer (models.DESIGNER) plans ONE question on that chain: which species are hidden (X, Y),
               what the student is told, what is asked, the format (msq, mcq_correct, mcq_incorrect, count,
               identify) and the trap; Jev's design check, as for physical
    write      the writer (models.GENERATOR) writes the stem and every option as a CHECKABLE CLAIM
               (species, property, value); no option is judged by a model
    evaluate   code decides every claim with the property functions, so the key is code's ("the coder")
    check      GPT-6 Luna, blind, names every product (before the design); Jev's level check before the ladder
    judge      flow.judge: the same ladder, grading by code, hold rule; accepted -> saved like physical

What differs from physical is only the draw (a reaction chain, not formulas) and the answer key (properties of
graph species, not a program over engine steps).
"""

from __future__ import annotations

import json
import os
import random
import re

from core import dedup, models
from core.pipeline import question_review
from core.engine.base import ChainResult, EngineError
from core.engine.inorganic import species as S
from core.llm import CutOffError

MAX_DRAWS = 10           # inorganic only; medium-hard rejects more draws (spend cap still applies)
CHAIN_MIN, CHAIN_MAX = 1, 4   # 1 since 2027-01-01: of 75 real inorganic questions (2019-25) 12 use 2 or more linked reactions
# Gemini's thinking for inorganic designs. "high" was tried on 2027-01-02: about 11 cents a design against 2, little gain (the author: low)
DESIGN_LEVEL, DESIGN_CAP = models.GEMINI3_DESIGN_LEVEL, models.GEMINI3_DESIGN_CAP
EASY_WEIGHT = 0.5        # an easy trap against 1 for a hard one (inorg_products.hard_traps), for its chance; none is removed (the author)
PLAIN_CHANCE = 0.1       # in draw(): of a trap that only the formula itself shows (three times that for a hard one)
# what the traps of a question are worth together, exceptions included; at least one hard trap of a reaction and one exception are
# among them (the author, 2027-01-02)
MIN_TOTAL = 2.5
MIN_WEIGHT = 1           # the same for the reactions alone in draw(), which only free trials use
# chance of 1, 2 or 3 trapped reactions in a question: more are preferred (the author, 2027-01-02; until then 2 at most, as in real
# papers). Three, since an exception may be the fourth of four statements.
GEMINI_PICKS = True      # stage 1: Gemini picks the material (inorg_pick.py); False: draw() in code, for free trials and tests
TRAP_COUNTS = {1: 0.1, 2: 0.4, 3: 0.5}
STATEMENT_FACTS = 4      # fewer separate facts (n_facts) than four statements need: the question asks for the product instead
LETTERS = "ABCD"
FORMATS = ("msq", "mcq_correct", "mcq_incorrect", "count", "identify", "respectively", "matching")
# options that are species or pairs, not statements: they hold no exception, so their traps alone make MIN_TOTAL (the author: keep them)
ASKS_SPECIES = ("identify", "respectively", "matching")
CLAIM_RETRIES = 2        # claims code cannot read, or a fault the question review found: sent back with the exact fix
# Kind shares, 2026-11-26 (docs/live_review_2026-11-26.md, I2/I4). Accepted out of judged, all attempts logged so far:
# hidden products 18/33 (55 %), species list 14/56 (25 %), reaction system 11/56 (20 %); hidden products also gave
# every inorganic question graded Advanced by hand (24 Nov; hp_3, hp_6). Before: system 0.7, products 0.0 (retired
# 25 Nov as "not a real JEE format"; real papers do ask hidden products then a property, B2), list 0.3.
# All 0 since 2026-12-31 (the author): questions are designed and written by API models, as for organic and physical, and
# code only decides the claims. The kinds worded by code are made only with INORG_ONLY.
SYSTEM_SHARE = 0.0       # "one reaction system, products as letters" (inorg_system.py); its pool is nearly used up
PRODUCTS_SHARE = 0.0     # "hidden products" counts (inorg_products.py)
# "how many species in this list" (inorg_list.py): 0 since 2026-11-26 (was 0.2, before that 0.3): recall only,
# Granite solved 8 of 8 in live review rounds 1-3. INORG_ONLY=list still makes one.
LIST_SHARE = 0.0
# Linked steps that end in an amount or a property (inorg_linked.py): on since 2027-01-02 (the author). Designed and written by
# API models, which choose what to ask from a long list; the key is code's, from stored equations. The rest are reactions.
LINKED_SHARE = 0.25
# Inorganic only. A model listed here solving a question makes it "too easy". GLM was listed on 2026-11-25 and
# removed the same day: on 17 real Advanced inorganic questions with student results, altered so nothing could be
# recalled (calibration/ladder_vs_students_inorganic.py), GLM solved 4 of 6 hard and 4 of 6 medium ones, while
# Granite solved 1 of 6 hard, 2 of 6 medium, 4 of 5 easier. "Granite fails" is the medium-hard bar; GLM only labels.
TOO_EASY_SOLVERS = ()
# Granite answers up to BOTTOM_TRIES times and FAILS only if right at most BOTTOM_MAX_RIGHT times; asking stops once
# decided (a 2nd right answer: solved; BOTTOM_TRIES - BOTTOM_MAX_RIGHT wrong: failed). Measured 2026-11-25
# (calibration/granite_tries_stability.py, Granite 7-10 tries on 44 real question versions): real questions are
# nearly all-or-nothing for Granite, so "3 tries, >= 2" flipped only 6%; the flips came from our borderline drafts
# (Granite right ~half the time), which "3, >= 2" accepted 50% of the time, this rule 19%. Real accepted: hard 83 ->
# 81%, medium 80 -> 69%, easier 23 -> 20%, Mains 30 -> 25%.
BOTTOM_TRIES, BOTTOM_MAX_RIGHT = 5, 1
REASKS = 2                             # an unreadable answer is asked again up to twice; never a failure


# ── draw ─────────────────────────────────────────────────────────────────────

BLOCKED_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                            "knowledge", "inorg_blocked_edges.json")


def blocked_edges() -> set:
    """Edge ids never used for a question (wrong or condition-dependent; graph audit of 2026-11-24)."""
    try:
        with open(BLOCKED_PATH, encoding="utf-8") as f:
            b = json.load(f)
    except OSError:
        return set()
    return set(b.get("wrong", {})) | set(b.get("depends_on_conditions", {}))


def _with_twins(graph, edge_ids) -> set:
    """The edge ids plus every edge with the same start and product (I3, 2026-11-26: the graph has P₄ + NaOH → PH₃
    twice, P4_to_PH3_p and P4_to_PH3_p_2; the blind check refused one and the next draw took the other)."""
    pairs = {(e["from"], e["to"]) for i in edge_ids for e in [graph["edges"].get(i)] if e}
    return set(edge_ids) | {i for i, e in graph["edges"].items() if (e["from"], e["to"]) in pairs}


def _graph(adapter):
    if not hasattr(adapter, "_g"):
        from core.pipeline.inorg_products import _load_variants, source_products, trap_reactions
        with open(adapter.config["graph_path"], encoding="utf-8") as f:
            g = json.load(f)
        with open(adapter.config["concept_book_path"], encoding="utf-8") as f:
            sources = json.load(f)["structural_operators"]["add_reaction_step"]["valid_transformations"]
        blocked = blocked_edges()
        g["edges"] = [{**e, **source_products(e, _elements(e["to"]), sources)} for e in g["edges"] if e["id"] not in blocked]
        g["edges"] += [{**e, "others": [], "source_complete": False} for e in trap_reactions()]     # Luna names the others
        printed = _load_variants().get("print_reagents_for_graph_edges", {})     # one of several alternatives, not all at once
        g["edges"] = [{**e, "reagents": printed[e["id"]]} if e["id"] in printed else e for e in g["edges"]]
        out = {}
        for e in g["edges"]:
            out.setdefault(e["from"], []).append(e)
        adapter._g = {"nodes": {n["id"]: n for n in g["nodes"]}, "out": out, "edges": {e["id"]: e for e in g["edges"]}}
        adapter._ask = {}
    return adapter._g


def _ask(adapter, sid):
    if sid not in adapter._ask:
        adapter._ask[sid] = S.askable(sid)
    return adapter._ask[sid]


def _facts(adapter, sid) -> dict:
    """What a statement may say of a product: its approved facts, and what it is when nothing else tells it from its trap."""
    if not hasattr(adapter, "_plain"):
        adapter._plain = {t["right"] for ts in _traps(adapter).values() for t in ts if "identity" in t["changes"]}
    return {**_ask(adapter, sid), **_lone_pairs(sid, _ask(adapter, sid)), **({"identity": sid} if sid in adapter._plain else {})}


def _lone_pairs(sid, facts) -> dict:
    """{"lone_pairs": n} of the central atom where the shape is among the facts: it follows from the same electron count."""
    from core.engine.inorganic import properties as E
    if not {"shape", "central_shape"} & set(facts):
        return {}
    try:
        oxo = S._oxo_text(*S.to_formula_charge(sid))
        return {"lone_pairs": (E.vsepr(oxo[0], central=oxo[1]) if oxo else E.vsepr(sid))["lone_pairs"]}
    except (EngineError, ValueError, KeyError, IndexError):
        return {}


def _values(cand, sid, wrong=None) -> dict:
    """What code knows of a product for a claim; of the tempting wrong one in its place, for the student who fell for the trap."""
    if wrong is not None:
        known = {**_element_zero(wrong), **S.known(wrong)}
        return {**known, **_lone_pairs(wrong, known), "identity": wrong}
    facts = S.askable(sid)
    return {**facts, **_lone_pairs(sid, facts), **cand["_props"].get(sid, {}), "identity": sid}


def _holds(row, look):
    """True or False for a claim, also one that joins two: "join" (both hold), "relation" (two numbers compared), "sum" (two added).
    look(species, property) gives a value; it raises KeyError when there is none. None: a value of the claim cannot be read."""
    from core.pipeline.inorg_products import same_species
    if "join" in row:
        parts = [_holds(p, look) for p in row["join"]]
        return None if None in parts else all(parts)
    try:
        if "relation" in row:
            r = row["relation"]
            a, b = float(look(*r["left"])), float(look(*r["right"]))
            return {"equal": abs(a - b) < 0.02, "greater": a > b + 0.02, "less": a < b - 0.02}.get(r.get("is"))
        if "sum" in row:
            return abs(sum(float(look(*x)) for x in row["sum"]["of"]) - float(row["sum"]["value"])) < 0.02
    except (TypeError, ValueError):
        return None
    prop, have = str(row.get("property") or "").strip(), look(row.get("species"), str(row.get("property") or "").strip())
    return same_species(have, row.get("value"), None) if prop == "identity" else S.compare(prop, have, row.get("value"))


def _joined(row) -> bool:
    return bool({"join", "relation", "sum"} & set(row))


def n_facts(props: dict) -> int:
    """How many separate facts: d electrons, unpaired electrons, magnetism and moment all follow from one number, so count once."""
    return len({re.sub(r"(d_electrons|unpaired|magnetism|spin_only_moment)$", "electrons", k) for k in props})


def _traps(adapter) -> dict:
    """{edge id: [{"right", "wrong", "why", "hard", "changes": {property: (right value, wrong value)}}]}: the tempting wrong
    products (inorg_products.rivals) that change the answer to something we may ask. Only the right product needs approved
    facts: of the wrong one nothing is stated, it only has to give another answer (until 2027-01-02 both needed them)."""
    if not hasattr(adapter, "_trap"):
        from core.pipeline import inorg_products as IP
        edges = _graph(adapter)["edges"]
        adapter._trap, hard = {}, IP.hard_traps()
        for i, found in IP.rivals(IP.with_naive(edges.values()) + IP.variant_edges()).items():
            if i not in edges:                     # a condition variant: a rival for others, never drawn itself
                continue
            ours = _ask(adapter, edges[i]["to"])
            for wrong, why in dict(found).items():
                # Cu with dilute HNO3 gives NO and Cu(NO3)2: both right. Only rivals found by code; a stored trap stays
                if wrong in IP.made_too(edges[i]) and wrong != edges[i].get("naive"):
                    continue
                same = [re.search(r"\[[^\]]+\]", x) for x in (edges[i]["to"], wrong)]
                bare = [x[-1] in "+-" for x in (edges[i]["to"], wrong)]
                if all(same) and same[0][0] == same[1][0] and bare[0] != bare[1]:      # Na[Al(OH)4] and [Al(OH)4]-: both right
                    continue
                theirs = {**_element_zero(wrong), **S.known(wrong)}
                changes = {k: (v, theirs[k]) for k, v in ours.items() if k in theirs and theirs[k] != v}
                changes = changes or {"identity": (edges[i]["to"], wrong)}        # "X is CuCl2": the author leaves no trap unused
                if changes:
                    adapter._trap.setdefault(i, []).append({"right": edges[i]["to"], "wrong": wrong, "why": why, "hard": i in hard,
                                                          "changes": changes})
    return adapter._trap


def _element_zero(sid) -> dict:
    """{"oxidation_state:I": 0} for I2: known() leaves elements out."""
    m = re.fullmatch(r"([A-Z][a-z]?)\d*", sid)
    return {f"oxidation_state:{m[1]}": 0} if m else {}


def _elements(sid) -> str:
    """"Cu and N" for Cu(NO3)2 (H and O only when there is nothing else); "" for a product that is no formula
    ("cement"), which no check can compare."""
    from core.engine.chem import parse_formula
    try:
        els = list(parse_formula(S.to_formula_charge(sid)[0].split("·")[0])[0])
    except EngineError:
        return ""
    return " and ".join([x for x in els if x not in ("H", "O")] or els)


def _chains(adapter) -> list:
    """Every chain that can make a question (a few hundred at most): CHAIN_MIN..CHAIN_MAX connected reactions, the last
    one with a trap (_traps): in an earlier step the next one gives the trap away. Reactions whose source names a second product with the same element are never used."""
    if not hasattr(adapter, "_all"):
        from core.pipeline.inorg_products import _reaction
        g, adapter._all = _graph(adapter), []
        out = {s: [e for e in es if not e["others"] and _reaction(e) and _elements(e["to"])]   # _reaction None: its text
               for s, es in g["out"].items()}                                                  # names the product

        def walk(path, nodes):
            traps = _traps(adapter).get(path[-1]["id"]) if path else None
            if len(path) >= CHAIN_MIN and traps:
                adapter._all.append((path, nodes, traps))
            if len(path) < CHAIN_MAX:
                for e in out.get(nodes[-1], []):
                    if e["to"] not in nodes:
                        walk([*path, e], [*nodes, e["to"]])
        for start in out:
            walk([], [start])
    return adapter._all


_THEMES = {}


def _theme(e) -> set:
    """_work_theme, once per reaction."""
    key = (e["id"], e["from"], e["to"])
    if key not in _THEMES:
        _THEMES[key] = _work_theme(e)
    return _THEMES[key]


def _work_theme(e) -> set:
    """What makes two reactions belong together, as in a real paper: the element that goes from the start into the product, and
    the reagents. Cl and F count only when nothing else is carried over (ClO2 -> Cl2O6, not CoCl2)."""
    from core.pipeline.inorg_products import _atoms, _reagent_set
    both = (_atoms(S.to_formula_charge(e["from"])[0]) & _atoms(S.to_formula_charge(e["to"])[0])) - {"H", "O", "K", "Na"}
    common = {"o2", "conc. hno3", "conc. h2so4"}                     # air and acids link nothing
    return (both - {"Cl", "F"} or both) | {f"reagent {r}" for r in _reagent_set(e) - common}


def trap_uses(adapter, tried) -> dict:
    """{trapped product: earlier questions that turn on it}, reaction and linked questions together. tried: their edges. Without this
    the same trap came back with another chain around it (16 of 58 questions of an older set were repeats)."""
    import collections
    from core.pipeline import inorg_linked
    traps, uses = _traps(adapter), collections.Counter()
    for edges in tried:
        linked = inorg_linked.TRAPS_OF.get(tuple(edges))
        ends = linked if linked is not None else [t for e in edges for t in traps.get(e, ())]
        uses.update({t["right"] for t in ends})
    return uses


def stated_weight(traps) -> float:
    """What the traps are worth in statements: one whose only sign is the formula of the product cannot be used there, it would be printed."""
    hard = {}
    for t in traps:
        if set(t["changes"]) - {"identity"}:
            hard[t["right"]] = hard.get(t["right"], False) or t["hard"]
    return sum(1 if h else EASY_WEIGHT for h in hard.values())


def trap_weight(picked) -> float:
    """What the traps of the picked chains are worth: 1 for each product with a hard trap, EASY_WEIGHT for one with easy traps only."""
    hard = {}
    for t in (t for _, _, traps in picked for t in traps):
        hard[t["right"]] = hard.get(t["right"], False) or t["hard"]
    return sum(1 if h else EASY_WEIGHT for h in hard.values())


def _pick_chains(adapter, rng, tried, bad, uses=()) -> list:
    """One to three chains (TRAP_COUNTS) that belong together: by element or reagent (_theme), else by chapter. An easy trap never
    stays alone (MIN_WEIGHT). First a trap by its weight, then a chain that ends on it (some traps end many chains, most only
    one). No species is in two chains: one would give the other away."""
    from core.pipeline.inorg_linked import easy_chance
    picked, want = [], rng.choices(list(TRAP_COUNTS), TRAP_COUNTS.values())[0]
    while len(picked) < want or trap_weight(picked) < MIN_WEIGHT:
        ids = {path[-1]["id"] for path, _, _ in picked}
        by_trap, near = {}, {}                     # near: only the chapter in common
        for path, nodes, traps in _chains(adapter):
            if any(e["id"] in bad for e in path):
                continue
            if any(set(n) & set(nodes) for _, n, _ in picked):
                continue
            related = not picked or any(_theme(p[-1]) & _theme(path[-1]) for p, _, _ in picked)
            if not related and all(p[-1].get("chapter") != path[-1].get("chapter") for p, _, _ in picked):
                continue
            if any(path[-1]["id"] in t and ids & t for t in tried):       # two traps meet in one question only
                continue
            for t in {(t["right"], t["wrong"], t["hard"]) for t in traps}:
                (by_trap if related else near).setdefault(t, []).append((path, nodes, traps))
        by_trap = by_trap or near
        if not by_trap:
            break
        names = sorted(by_trap)
        easy = easy_chance(hard for *_, hard in names)
        plain = {n: all("identity" in t["changes"] for *_, ts in by_trap[n] for t in ts if (t["right"], t["wrong"]) == n[:2]) for n in names}
        weights = [(1 if n[2] else easy) * ((3 if n[2] else 1) * PLAIN_CHANCE if plain[n] else 1) * (1 + dict(uses).get(n[0], 0)) ** -2 for n in names]
        picked.append(rng.choice(by_trap[rng.choices(names, weights)[0]]))
    new = {e["id"] for path, _, _ in picked for e in path}
    if (len(picked) > 1 or trap_weight(picked) < MIN_WEIGHT) and sum(n_facts(_facts(adapter, s)) for _, n, _ in picked for s in n[1:]) < STATEMENT_FACTS:
        return []                                  # too few facts for four statements: only one product could be asked about
    return [] if not new or any(new <= t for t in tried) else picked


def draw(adapter, rng, tried=(), bad=()):
    """One question's reactions: one to three related chains, each ending on a trap (_pick_chains). tried: edge ids of earlier questions.
    bad: edge ids the blind check did not confirm. A candidate dict, or None when no new combination is found."""
    uses, tried = trap_uses(adapter, tried), [set(t) for t in tried]
    picked = next((p for _ in range(200) if (p := _pick_chains(adapter, rng, tried, bad, uses))), None)
    if picked is None:
        return None
    return candidate(adapter, picked)


def candidate(adapter, picked) -> dict:
    """The candidate of a question on the picked chains [(path, nodes, traps)]."""
    path, nodes = [e for p, _, _ in picked for e in p], [s for _, n, _ in picked for s in n]
    props = {sid: p for _, n, _ in picked for sid in n[1:] if (p := _facts(adapter, sid))}
    return {"edges": [e["id"] for e in path], "nodes": nodes,
            "chapters": list(dict.fromkeys(e.get("chapter", "") for e in path)),
            "txs": [t for e in path for t in (e.get("tx_ids") or [])], "trap_ids": [], "_weight": trap_weight(picked),
            "_path": path, "_props": props, "_traps": [t for _, _, ts in picked for t in ts],
            "description": " | ".join(" → ".join(n) for _, n, _ in picked),
            "_hint": "Identify each species formed in the sequence first; then judge every option about it on "
                     "its own (oxidation state, electrons, geometry), not by its general idea."}


def chain_text(cand) -> str:
    lines = []
    for i, e in enumerate(cand["_path"], 1):
        if i == 1 or e["from"] != cand["_path"][i - 2]["to"]:
            lines.append(f"Sequence starting from {e['from']}:")
        cond = f"; {e['conditions']}" if e.get("conditions") else ""
        lines.append(f"Step {i}: {e['from']} --[{', '.join(e.get('reagents') or [])}{cond}]--> {e['to']}")
    return "\n".join(lines)


def props_text(cand) -> str:
    lines = []
    for sid, props in cand["_props"].items():
        items = []
        for k, v in props.items():
            name = (f"oxidation state of {k.split(':', 1)[1]}" if k.startswith("oxidation_state:")
                    else S.DESCRIPTIONS.get(k, k))
            items.append(f"{k} ({name}) = {v}")
        lines.append(f"- {sid}: " + "; ".join(items))
    return "\n".join(lines)


def check_products(cand) -> list:
    """Every step whose product GPT-6 Luna, told only the start and the conditions, names differently from the graph:
    [{"edge", "graph", "checker"}]; and every step whose source leaves a product out, when Luna names a second one with the
    same element. [] = all agree. A failed call holds every step (never a pass)."""
    from core.pipeline import inorg_products as IP
    listing = "\n".join(f"{i}. {IP._reaction(e)}  ->  the product containing {_elements(e['to'])}"
                        for i, e in enumerate(cand["_path"], 1))
    prompt = f"""Inorganic reactions (JEE Advanced / NCERT, standard textbook outcome). For each, name the product that
contains the named element(s) (the main one if the reaction gives several). Write its formula as the species actually formed
(a salt as the neutral salt, an ion in solution as the ion with its charge).
"others": the formulas of ALL other products of the same reaction that contain the named element(s); [] if there are none.
{listing}
Return JSON: {{"products": [{{"n": 1, "formula": "e.g. K2MnO4 or MnO4", "charge": 0, "others": ["e.g. MnO2"]}}, ...]}}"""
    try:
        out = models.ask_json("step_checker", IP.CHECKER, "You are an expert inorganic chemist. Output JSON only.",
                              prompt, temperature=0.0, max_tokens=6000)
        got = {int(p.get("n")): p for p in out.get("products") or [] if isinstance(p, dict)}
    except Exception as e:                         # noqa: BLE001  a failed call is a result, never a pass
        return [{"edge": s["id"], "graph": s["to"], "checker": f"error: {str(e)[:100]}"} for s in cand["_path"]]
    bad, hard, naive = [], set(IP.trap_sources()), IP._load_variants().get("naive_for_graph_edges", {})
    for i, s in enumerate(cand["_path"], 1):
        p = got.get(i) or {}
        trap = s.get("naive") or (naive.get(s["id"]) or {}).get("naive")
        if s["id"] in hard and trap and IP.same_species(trap, p.get("formula"), p.get("charge")):
            continue                               # Luna fell into the very trap that an official JEE key settles
        # asked what forms or how much of it, a second product that our equation has too does no harm
        other = [x for x in p.get("others") or [] if not ((cand.get("_known") or cand.get("_condition")) and any(
            IP.same_species(y, x, None) for y in IP.made_too(s)))]
        also = [] if s["source_complete"] else IP.clashing(s["to"], _elements(s["to"]), other)
        if not any(IP.same_species(x, p.get("formula"), p.get("charge")) for x in (s["to"], *s.get("also_named", ()))):
            bad.append({"edge": s["id"], "graph": s["to"], "checker": json.dumps({k: p.get(k) for k in ("formula", "charge")})})
        elif also:
            bad.append({"edge": s["id"], "graph": s["to"], "checker": f"also gives {', '.join(also)}"})
    return bad


# ── design ───────────────────────────────────────────────────────────────────

def traps_text(cand) -> str:
    return "\n".join(f"- a student may answer {t['wrong']} instead of {t['right']} ({t['why']}). It changes "
                     + "; ".join(f"{k}: {right}, not {wrong}" for k, (right, wrong) in t["changes"].items())
                     for t in cand["_traps"])


JOIN_RULE = """- Every statement about a product must turn from true to false, or back, for a student who took the tempting wrong product. One plain property
  is enough. Two products may also be compared; then give, in place of species, property and value, one of:
  "join": [{"species": "X", "property": "...", "value": "..."}, {"species": "Y", "property": "...", "value": "..."}] (true when both hold);
  "relation": {"left": ["X", "property"], "right": ["Y", "property"], "is": "equal" or "greater" or "less"} (number properties only);
  "sum": {"of": [["X", "property"], ["Y", "property"]], "value": 7}.
  The text says exactly what the claim says, no more and no less.
"""
EXCEPTION_FIELD = '\n  "exceptions": [{"id": "<id of the approved fact>", "version": "true or false"}],'

# for the designer and the writer alike (2027-01-01: a rule only the designer had was broken by the writer)
TRAP_RULES = """- Everything the student is told about a trapped species must fit the tempting wrong product too, or the trap is gone. That
  holds for later steps and for describing words: with PCl3 as X and PCl5 as the trap, "the liquid X" or "X gives H3PO3 with
  water" gives X away. Stop the sequence before such a step, and leave such a word out.
- Add no condition that the reaction sequence does not state (no "excess", "complete" or "dilute" of your own).
- Think of everything in the vessel: a by-product or an excess reagent that the next reagent also attacks must be taken out first in the
  text (filtered off, extracted, boiled off), or the step is wrong.
- No two statements may contradict or follow from each other: then one decides the other and the rest do nothing. The d
  electrons, unpaired electrons, magnetism, moment and bond order of one species count as one property: use only one of them."""


def exceptions_text(cand) -> str:
    """The prompt block that offers approved exceptions (inorg_exceptions.py); "" when this question holds none."""
    from core.pipeline import inorg_exceptions as EX
    if not cand.get("_exceptions"):
        return ""
    return f"""
MORE TRAPS, at most half of the options. {f'All traps of a question together are worth {MIN_TOTAL} or more (hard 1, easy 0.5), at least one is a hard one of a reaction, and those above are not enough: the format must not be "identify", "respectively" or "matching", and' if cand.get("_weight", MIN_TOTAL) < MIN_TOTAL else 'They are not needed here, and a loose one spoils the question. If one truly belongs, up to'} {'one to three' if cand.get("_weight", MIN_TOTAL) < MIN_TOTAL else 'three'} options or items are of these approved facts, each in its true or in its
false form, as a trap beside the others. Take one only if the student needs the same
chemistry for it as for X, Y and Z; never one that the text of the question settles. Take one that is close to the chemistry of the sequence (the same element, the same kind of
compound or reaction), so that it does not look out of place, and that a good student easily misjudges. All the others are about the
species above.
{EX.listing(cand["_exceptions"])}
"""


def design_question(subject_name: str, cand) -> dict:
    if cand.get("_condition"):                     # every option a reaction of its own (inorg_options.py)
        from core.pipeline import inorg_options
        return inorg_options.design(cand)
    from core.pipeline.qf_design import finish_design
    few = sum(n_facts(p) for p in cand["_props"].values()) < STATEMENT_FACTS - (3 if cand.get("_exceptions") else 0)
    several = len({t["right"] for t in cand.get("_traps", ())}) > 1
    short = "respectively" if several else "identify"
    prompt = f"""You are a senior JEE Advanced {subject_name} paper setter. DESIGN (do not write) ONE question that would
sit among the hardest of a real paper, built on the reaction sequence(s) below (true chemistry, from our reaction graph):
{chain_text(cand)}

Properties code can compute for the species formed (the answer key comes ONLY from these):
{props_text(cand)}

WHAT MAKES IT HARD: a HIDDEN species. Hide one or more species of the sequence (call them X, Y, Z): the student
is told what is done (reagents, conditions, observations a chemist would see) but not what forms, so they must
work out the species first and then reason about its properties. The trap: a tempting wrong species that a
good student might choose. Hide the last species of EVERY sequence and make each of these traps decide at least one statement,
so that whoever falls for any of them gets a wrong answer. Never print the trap: a statement "X is <formula>" of a trapped product, right or
wrong, tells the student what to check. Ask for a property that follows from knowing X. No option may hold the formula
of a hidden product at all; where nothing but the formula can be asked, leave that product out of the statements.
EVERY statement about the products must depend on a trap: a student who took the tempting wrong product judges it the other way round. A property
that the right and the wrong product share is useless. Short, plain statements of one property are best ("Y is paramagnetic"): the question is
hard since all of them fall together when the student is wrong about Y, and nothing in the text warns him. Never hint at a trap in what the student is told:
{traps_text(cand)}
{TRAP_RULES}

Choose the format:
- "msq": four statements, one or more correct; "mcq_correct": exactly one correct; "mcq_incorrect": exactly one
  NOT correct; "count": "the total number of correct statements/species among the following is" over 6-8 items (integer answer);
  "identify": which species is X (four candidate species, one correct). The tempting wrong product is one of the four;
  "respectively": "X, Y (and Z) are, respectively," with four options of two or three species each, exactly one right. Only when two or
  more products are hidden. Every trap must make one of the wrong options.
  "matching": List-I with four hidden products, each given by how it is made, against List-II with five entries, at least two of them a
  listed property with its value, the others formulas; four options, exactly one right. Only with four or more products. Every trap makes a tempting wrong pair.
  You choose. Know what students did in 122 real inorganic questions: a number as the answer was fully right for 15 % (median), several right
  options for 11 %, one right option for 35 %, matching for 55 %. With a number nothing warns the student, and one wrong judgement spoils it.
  So prefer "count" where six items or more can be made, then "msq"; take the others only where they suit the chemistry clearly better.
{f'The format must be "{short}": there are too few facts here for four statements.' if few else ""}
Every statement or item must be about a species above and one of its listed properties, so code can decide it.
For "identity" the statement says what the species is ("X is CuCl") and the value is a formula. Only for the lists of "matching",
never for a statement.
{exceptions_text(cand)}
{question_review.lessons_block("inorganic", cand["nodes"])}
Rules: use every sequence as given (do not change reagents or products); never invent a property or value;
nothing the student must work out is given away in the question.

If no hard question can be built on this sequence, return only {{"impossible": "why"}}.

Before you answer, solve your question as a top student would. If each option falls to one remembered fact, design it again.

Return JSON:
{{"system": "the sequence as the student meets it (what is done, what is observed)",
  "hidden": {{"X": "<species id from the sequence>", "...": "..."}},
  "hidden_link": "what the student must work out and from what",
  "route": "how a solver goes from the given facts to the answer",
  "student_must_notice": "the non-obvious point that decides the answer",
  "trap": "the tempting wrong species or property, and why",
  "given": "what the question states", "asked": "what is asked",
  "format": "one of msq, mcq_correct, mcq_incorrect, count, identify, respectively, matching",{EXCEPTION_FIELD if cand.get("_exceptions") else ""}
  "why_hard": "one sentence"}}"""
    think = {"max_tokens": DESIGN_CAP, "reasoning_effort": DESIGN_LEVEL} \
        if models.DESIGNER.startswith("google/gemini-3") else {"max_tokens": 8000}
    try:
        d = models.ask_json("designer", models.DESIGNER, "You design hard chemistry exam questions. Output JSON only.",
                            prompt, temperature=0.8, retry_cut_off=False, **think)
    except CutOffError as e:
        d = finish_design(prompt, e)
    if d.get("impossible") and not d.get("system"):
        return {"impossible": str(d["impossible"])}
    if not d.get("system") or not isinstance(d.get("hidden"), dict):
        raise ValueError("the designer returned no usable design")
    d["format"] = short if few else d.get("format") if d.get("format") in FORMATS else "msq"
    made = set(cand["nodes"]) - {cand["nodes"][0]} if "_path" not in cand else {e["to"] for e in cand["_path"]}
    if not few and (d["format"] == "identify" and several or d["format"] == "respectively" and not several
                    or d["format"] == "matching" and (len(made) < 4 or sum(any(k != "identity" for k in p) for p in cand["_props"].values()) < 4)
                    or d["format"] in ASKS_SPECIES and cand.get("_total") and cand["_weight"] < MIN_TOTAL):
        d["format"] = "msq"                        # these hold no exception: their traps alone have to be worth MIN_TOTAL
    d["hidden"] = {str(k): str(v) for k, v in d["hidden"].items() if str(v) in cand["nodes"]}
    d.setdefault("situation", d["system"])
    d.setdefault("insight", d.get("student_must_notice", ""))
    d.setdefault("links", d.get("route", ""))
    return d


# ── write ────────────────────────────────────────────────────────────────────

def write_question(subject_name: str, cand, design, previous: dict | None = None, found=()) -> dict:
    """previous: the rejected draft; found: every problem found in any draft so far, so an early one does not come back."""
    fmt = design["format"]
    shape = {
        "msq": 'exactly 4 "options"', "mcq_correct": 'exactly 4 "options", exactly one true',
        "mcq_incorrect": 'exactly 4 "options", exactly one false', "identify": 'exactly 4 "options", each a species',
        "respectively": 'exactly 4 "options", each with one species for every hidden label, exactly one right',
        "matching": '4 entries in "list1", 5 in "list2" and exactly 4 "options"',
        "count": '6 to 8 "items"',
    }[fmt]
    redo = ("\nYOUR PREVIOUS DRAFT, rejected:\n"
            + json.dumps({k: previous.get(k) for k in ("stem", "labels", "list1", "list2", "options", "items") if previous.get(k)},
                         ensure_ascii=False)
            + "\nFix every one of these, also those of earlier drafts, and change nothing that was right:\n"
            + "\n".join(f"- {p}" for p in found) + "\n") if previous else ""
    exception_rule = ("" if fmt in ASKS_SPECIES or not cand.get("_exceptions") else
                      '- At most half of the options or items are approved facts instead, as many as the traps need to be worth 2.5: {"exception": "<id>", "version": "true" or "false"}, those of '
                      f"the design ({json.dumps(design.get('exceptions'), ensure_ascii=False)}). Code prints their words. The stem must allow it: "
                      'ask which statements are correct, not only which are correct about X.\n' + exceptions_text(cand))
    # real JEE Advanced questions of this format, for wording only, as organic (style_examples.copied rejects a copy)
    from core.pipeline import style_examples
    examples = style_examples.stems("inorganic", fmt, random.Random())
    prompt = f"""Write ONE JEE Advanced {subject_name} question from this design, one that belongs among the hardest questions
of a real paper, worded exactly as a real JEE Advanced paper words its questions. Plain text, Unicode subscripts, no
LaTeX.

DESIGN:
{json.dumps({k: design.get(k) for k in ("system", "hidden", "hidden_link", "route", "student_must_notice", "trap", "given", "asked", "format")}, ensure_ascii=False, indent=1)}

The reaction sequence(s) (true chemistry):
{chain_text(cand)}

What code can check (species id: property key = value):
{props_text(cand)}
{question_review.lessons_block("inorganic", cand["nodes"])}{redo}
Rules:
- The stem must NOT name or give the formula of a hidden species; call it X, Y, Z as in the design.
- Format "{fmt}": {shape}. Every option or item is a CLAIM code checks: "species" (a species id from the list, or a
  hidden label X/Y/Z), "property" (a property key from the list, exactly), "value" (the value the statement asserts).
  A false claim states a WRONG value on purpose (the trap's value where possible). "text" is the option as printed.
{exception_rule}{JOIN_RULE}- For "identify", each option has "text" and "species" (a species id: the right one, the trap's wrong product and two other plausible ones;
  property and value are omitted) and "asked_label" names the hidden label asked about.
- For "respectively", "labels" names every hidden product and the stem ends: "X and Y are, respectively,". Leave "options" empty: they are
  made in a step of their own.
- For "matching": "list1" has four {{"text": "how it is made, never its formula", "species": "<species id>"}}, "list2" five {{"text": "...",
  "property": "<property key, or identity for a formula>", "value": "..."}}, each option is {{"pairs": {{"P": 1, "Q": 4, "R": 2, "S": 5}}}} (P to S are list1,
  1 to 5 are list2). Each of P to S fits exactly one entry. The fifth entry of list2 fits the tempting wrong product of a hard trap, and an
  option pairs it so. Each right pair also stands in a wrong option: one pair alone must not give the answer. Code prints lists and options.
- Do not write the option letters or the answer; code adds them.
{TRAP_RULES}
  If the design breaks one of these, correct it in the question.
{style_examples.block(examples)}
Return JSON: {{"stem": "the question without its options", "format": "{fmt}", "labels": {{"X": "<species id>"}},
  "asked_label": "X (identify only)", "options": [{{"text": "...", "species": "...", "property": "...", "value": "..."}}],
  "items": [{{"text": "...", "species": "...", "property": "...", "value": "..."}}]}}"""
    out = models.ask_json("generator", models.GENERATOR, "You write chemistry exam questions. Output JSON only.",
                          prompt, temperature=0.4, max_tokens=4000)
    if not out.get("stem"):
        raise ValueError("the writer returned no stem")
    out["format"] = fmt
    out["_style_examples"] = examples
    return out


def write_options(subject_name: str, cand, q, found=()) -> list:
    """The four options of "X and Y are, respectively," from a Gemini call of their own (the author, 2027-01-02: here the options
    decide how hard the question is). Code checks them in evaluate()."""
    labels = {str(k): str(v) for k, v in (q.get("labels") or {}).items()}
    lures = "\n".join(f"- {k}: right is {v}; tempting wrong: "
                      + ("; ".join(f"{t['wrong']} ({t['why']})" for t in cand["_traps"] if t["right"] == v) or "none stored") for k, v in labels.items())
    redo = "\nYour last options were rejected:\n" + "\n".join(f"- {p}" for p in found) + "\n" if found else ""
    prompt = f"""You are a senior JEE Advanced {subject_name} paper setter. The question below is ready. Make ONLY its four options: they decide how
hard it is.

QUESTION:
{q["stem"]}

THE HIDDEN PRODUCTS AND WHAT STUDENTS TAKE THEM FOR:
{lures}
{redo}
Rules:
- Each option gives one species for each of {', '.join(labels)}. Exactly one option is right everywhere.
- Every species in the options is a right product or a tempting wrong one from the lines above, nothing else: no option is ruled out at a glance.
- Each wrong option is what a real student ends with after one or two particular mistakes.
- The right species of each letter also stands in at least one wrong option, so that finding one product alone does not give the answer.
- No two options are the same. Put the right one in any place.
Return JSON: {{"options": [{{"species": {{{', '.join(f'"{k}": "<formula>"' for k in labels)}}}}}, ... four of them]}}"""
    out = models.ask_json("options", models.DESIGNER, "You set hard chemistry exam papers. Output JSON only.", prompt, temperature=0.7,
                          max_tokens=4000, **({"reasoning_effort": models.GEMINI3_DESIGN_LEVEL} if models.GEMINI3_DESIGN_LEVEL else {}))
    return out.get("options") or []


def write(subject_name: str, cand, design, previous=None, found=()) -> dict:
    """The draft of a question. For "respectively" its options come from write_options; when only they were wrong, the stem stays."""
    if cand.get("_condition"):                     # every option a reaction of its own (inorg_options.py)
        from core.pipeline import inorg_options
        return inorg_options.write(subject_name, cand, previous, found)
    if design["format"] != "respectively":
        return shuffle(write_question(subject_name, cand, design, previous=previous, found=found))
    mine = [p for p in found if p.startswith("respectively: ")]
    q = dict(previous) if previous and len(mine) == len(found) else write_question(subject_name, cand, design, previous=previous, found=found)
    q["options"] = write_options(subject_name, cand, q, mine)
    return shuffle(q)


# ── evaluate (the answer key, by code) ───────────────────────────────────────

def _resolve(sid, labels):
    s = str(sid or "").strip()
    return labels.get(s, s)


def evaluate(cand, q) -> tuple:
    """(result, problems). Every claim decided by code; problems the writer can fix are listed."""
    if cand.get("_condition"):                     # every option a reaction of its own (inorg_options.py)
        from core.pipeline import inorg_options
        return inorg_options.evaluate(cand, q)
    fmt = q["format"]
    labels = {str(k): str(v) for k, v in (q.get("labels") or {}).items()}
    problems = [f"label {k} is {v!r}, which is not a species of the sequence" for k, v in labels.items()
                if v not in cand["nodes"]]
    stem = str(q["stem"])
    for lab, sid in labels.items():
        for name in {sid, _display(cand, sid)}:
            if name and len(name) > 2 and re.search(r"(?<![A-Za-z0-9])" + re.escape(name) + r"(?![a-z0-9])", stem):
                problems.append(f"the stem names the hidden species {lab} ({name}); call it {lab} only")
    rows = q.get("items") if fmt == "count" else q.get("options")
    rows = [r for r in (rows or []) if isinstance(r, dict)]
    from core.pipeline import style_examples
    hit = style_examples.copied(" ".join([stem] + [str(r.get("text", "")) for r in rows]), q.get("_style_examples"))
    if hit:
        problems.append(f"the draft copies the wording of a real JEE question (\"{hit}\"): use the real questions "
                        f"for style only and write your own sentences")
    need = (6, 8) if fmt == "count" else (4, 4)
    if not need[0] <= len(rows) <= need[1]:
        problems.append(f"format {fmt} needs {need[0]}" + (f" to {need[1]}" if need[1] != need[0] else "")
                        + f" claims, the draft has {len(rows)}")
    truth, trace = [], []
    from core.pipeline import inorg_exceptions as EX
    from core.pipeline.inorg_products import same_species
    offered = cand.get("_exceptions") or ()
    if offered and fmt not in ASKS_SPECIES and sum("exception" in r for r in rows) > max(1, len(rows) // 2):
        problems.append("at most half of the options or items may be approved facts of the list, given by their ids")
    def look(species, prop):
        sid = _resolve(species, labels)
        have = _values(cand, sid) if sid in cand["nodes"] else {}
        if prop not in have:
            raise KeyError(f"{prop!r} is not known for {species!r} (known: {', '.join(have) or 'not a species of the question'})")
        return have[prop]
    if fmt == "matching":
        problems += _match(cand, q, labels, rows, truth, trace)
    elif fmt == "respectively":
        from core.pipeline.inorg_products import pretty
        given = [{str(k): str(v) for k, v in r["species"].items()} if isinstance(r.get("species"), dict) else {} for r in rows]
        if len(labels) < 2 or any(set(g) != set(labels) for g in given):
            problems.append("respectively: every option needs one species for each of the hidden labels, two or more")
        elif missing := {t["right"] for t in cand.get("_traps", ())} - set(labels.values()):
            problems.append(f"respectively: the trapped product {', '.join(sorted(missing))} needs a label too")
        else:
            for right in dict.fromkeys(t["right"] for t in cand.get("_traps", ())):
                lab, wrong = next(k for k, v in labels.items() if v == right), [t["wrong"] for t in cand["_traps"] if t["right"] == right]
                if not any(same_species(w, g[lab], None) for w in wrong for g in given):
                    problems.append(f"respectively: one option must give {' or '.join(wrong)} for {lab}")
            if len({tuple(sorted(g.items())) for g in given}) != len(given):
                problems.append("respectively: two options are the same")
            # the options make this format hard or easy (the author, 2027-01-02)
            fair = [*labels.values(), *(t["wrong"] for t in cand.get("_traps", ()))]
            strange = sorted({v for g in given for v in g.values() if not any(same_species(f, v, None) for f in fair)})
            if strange:
                problems.append(f"respectively: {', '.join(strange)} is neither a right product nor a tempting wrong one of this question: "
                                "it is ruled out at a glance")
            problems += _open([{k: same_species(labels[k], v, None) for k, v in g.items()} for g in given], "respectively")
        for i, (r, g) in enumerate(zip(rows, given)):
            r["text"] = ", ".join(pretty(g[k]) for k in labels if k in g)
            truth.append(bool(g) and all(same_species(labels.get(k, ""), v, None) for k, v in g.items()))
            trace.append({"tx": [], "src": ", ".join(labels), "dst": "identity", "formula": "the species formed in the sequences",
                          "inputs": {"option": LETTERS[i] if i < 4 else i + 1, "species": g},
                          "outputs": {"is the hidden species": truth[-1], "hidden species": labels}})
    elif fmt == "identify":
        asked = labels.get(str(q.get("asked_label") or "").strip())
        if asked is None:
            problems.append("identify: asked_label must be a hidden label with its species in labels")
        from core.pipeline.inorg_products import same_species
        wrong = [t["wrong"] for t in cand.get("_traps", ()) if t["right"] == asked]
        if wrong and not any(same_species(w, r.get("species"), None) for w in wrong for r in rows):
            problems.append(f"identify: one option must be the tempting wrong product {' or '.join(wrong)}")
        for i, r in enumerate(rows):
            sid = _resolve(r.get("species"), labels)
            truth.append(asked is not None and sid == asked)
            trace.append({"tx": [], "src": sid, "dst": "identity", "formula": "the species formed in the sequence",
                          "inputs": {"option": LETTERS[i] if i < 4 else i + 1, "species": sid, "asked": q.get("asked_label")},
                          "outputs": {"is the hidden species": truth[-1], "hidden species": asked}})
    else:
        for i, r in enumerate(rows):
            if "exception" in r:
                if r["exception"] not in offered or str(r.get("version")) not in ("true", "false"):
                    problems.append(f"claim {i + 1}: {r['exception']!r} with version {r.get('version')!r} is not an approved fact of the list")
                    truth.append(None)
                    continue
                r["text"] = EX.text(r["exception"], r["version"])      # the approved words, never the writer's
                truth.append(r["version"] == "true")
                trace.append(EX.row(r["exception"], r["version"], i + 1))
                continue
            if _joined(r):
                try:
                    ok = _holds(r, look)
                    if ok is None:
                        problems.append(f"claim {i + 1}: a value of it cannot be read, or the property is no number")
                except (KeyError, TypeError) as e:
                    ok = None
                    problems.append(f"claim {i + 1}: {e.args[0] if e.args else e}")
                truth.append(ok)
                trace.append({"tx": [], "src": "joined claim", "dst": "statement", "formula": "computed by code from the stored facts of both products",
                              "inputs": {"claim": i + 1, **{k: r[k] for k in ("join", "relation", "sum") if k in r}, "labels": labels},
                              "outputs": {"claim true": ok}})
                continue
            sid = _resolve(r.get("species"), labels)
            prop = str(r.get("property") or "").strip()
            props = {k: v for k, v in _values(cand, sid).items() if k != "identity" or k in cand["_props"].get(sid, {})} if sid in cand["nodes"] else {}
            if sid not in cand["nodes"]:
                problems.append(f"claim {i + 1}: species {r.get('species')!r} is not in the sequence")
                truth.append(None)
                continue
            if prop not in props:
                problems.append(f"claim {i + 1}: property {prop!r} cannot be computed for {sid} "
                                f"(computable: {', '.join(props) or 'none'})")
                truth.append(None)
                continue
            ok = same_species(sid, r.get("value"), None) if prop == "identity" else S.compare(prop, props[prop], r.get("value"))
            if ok is None:
                problems.append(f"claim {i + 1}: value {r.get('value')!r} cannot be read for {prop}")
            truth.append(ok)
            trace.append({"tx": [], "src": sid, "dst": prop,
                          "formula": f"{S.DESCRIPTIONS.get(prop, prop)} computed by code (core/engine/inorganic)",
                          "inputs": {"claim": i + 1, "species": sid, "claimed value": r.get("value")},
                          "outputs": {"computed value": props[prop], "claim true": ok}})
    if fmt not in ASKS_SPECIES:                    # a trap that no claim turns on is there for show only
        said = {(_resolve(r.get("species"), labels), str(r.get("property") or "").strip()) for r in rows}
        unused, rights = [], list(dict.fromkeys(t["right"] for t in cand.get("_traps", ()) if not cand.get("_total") or set(t["changes"]) - {"identity"}))
        for right in rights:
            turns = {k for t in cand["_traps"] if t["right"] == right for k in t["changes"]}
            if cand.get("_total"):                 # picked by Gemini: some claim must really change for the student who fell for it
                if not any(_falls(cand, labels, r, t) is not None for r in rows for t in cand["_traps"] if t["right"] == right):
                    unused.append((right, turns))
            elif not any((right, k) in said for k in turns):
                unused.append((right, turns))
        room = len(rows) - sum("exception" in r for r in rows)           # more traps than statements: as many as there is room for
        if len(rights) - len(unused) < min(len(rights), room):
            for right, turns in unused:
                problems.append(f"no statement turns on the trapped product {right}: one must be about its {' or '.join(sorted(turns))}")
        if cand.get("_total"):                     # picked by Gemini: what its question really uses
            hard = {r: any(u["hard"] for u in cand["_traps"] if u["right"] == r) for r in rights}
            left = {right for right, _ in unused}
            extra = [r["exception"] for r in rows if r.get("exception") in EX.POOL]
            total = sum(1 if h else EASY_WEIGHT for right, h in hard.items() if right not in left) + EX.worth(extra)
            if not any(h for right, h in hard.items() if right not in left):
                problems.append("at least one statement must turn on a hard trap of the reactions")
            for n, r in enumerate(rows, 1):
                if "exception" in r:
                    continue
                shown = [k for k, v in labels.items() for x in {v, _display(cand, v)}
                         if x and len(x) > 1 and re.search(r"(?<![A-Za-z0-9])" + re.escape(x) + r"(?![A-Za-z0-9₀-₉])", str(r.get("text", "")))]
                if r.get("property") == "identity" or shown:
                    problems.append(f"statement {n} prints the formula of a hidden product: the student must find it himself. Ask for a property instead")
            idle = [n for n, r in enumerate(rows, 1) if "exception" not in r and not any(_falls(cand, labels, r, t) for t in cand["_traps"])]
            if idle:
                problems.append(f"statement(s) {', '.join(map(str, idle))} stay the same for a student who fell for a trap: use a property that "
                                "the tempting wrong product does not share")
            if total < MIN_TOTAL:
                problems.append(f"the traps it uses are worth {total:g}, {MIN_TOTAL} are needed (hard 1, easy 0.5): use more of the traps or approved facts")
    if not problems:
        if cand.get("_total") and fmt in ASKS_SPECIES and cand["_weight"] < MIN_TOTAL:
            problems.append(f"format {fmt} holds no approved fact, and its traps are worth {cand['_weight']:g}, {MIN_TOTAL} are needed")
        n_true = sum(bool(t) for t in truth)
        if fmt == "msq" and not 1 <= n_true <= 3:
            problems.append(f"msq needs 1 to 3 true options, the draft has {n_true}")
        if fmt in ("mcq_correct", *ASKS_SPECIES) and n_true != 1:
            problems.append(f"{fmt} needs exactly one true option, the draft has {n_true}")
        if fmt == "mcq_incorrect" and n_true != 3:
            problems.append(f"mcq_incorrect needs exactly one false option, the draft has {4 - n_true} false")
        if fmt == "count" and n_true in (0, len(rows)):
            problems.append("count: not every item may be true or false (the trap must change the count)")
    if problems:
        return None, problems
    texts = [str(r.get("text") or "").strip() for r in rows]
    if fmt == "count":
        answer = sum(bool(t) for t in truth)
        traps = [{"id": f"item{i + 1}", "desc": f"misjudges item {i + 1}",
                  "wrong_answer": answer + (-1 if truth[i] else 1)} for i in range(len(rows))]
        res = ChainResult(answer=answer, unit="", kind="count", asks=q.get("stem"), trace=trace, traps=traps,
                          constants=[])
        res.tolerance = 0.001
    else:
        if fmt == "mcq_incorrect":
            answer = "".join(LETTERS[i] for i, t in enumerate(truth) if not t)
        else:
            answer = "".join(LETTERS[i] for i, t in enumerate(truth) if t)
        traps = [{"id": f"option{LETTERS[i]}", "desc": f"chooses option {LETTERS[i]}", "wrong_answer": LETTERS[i]}
                 for i, t in enumerate(truth) if (t if fmt == "mcq_incorrect" else not t)]
        res = ChainResult(answer=answer, unit="", kind="letters", asks=q.get("stem"), trace=trace, traps=traps,
                          constants=[])
    res.options = texts
    res.form = f"inorganic_question_first:{fmt}"
    return res, []


PQRS = "PQRS"


def _open(rights, fmt) -> list:
    """rights: for each option {label: is it right there}. One product alone must not decide the question: its right value stands in
    two options or more."""
    return [f"{fmt}: whoever finds {k} alone has the answer: give its right value in a wrong option too" for k in rights[0]
            if sum(r[k] for r in rights) < 2] if rights else []


def _falls(cand, labels, row, t):
    """(truth, what the student who took t["wrong"] for t["right"] thinks) when the trap changes the claim, else None."""
    def look(species, prop, fallen=True):
        sid = _resolve(species, labels)
        have = _values(cand, sid, t["wrong"] if fallen and sid == t["right"] else None)
        return have[prop] if prop in have else None
    claim = {k: v for k, v in row.items() if k not in ("exception", "version")}
    if not (_joined(claim) or claim.get("property")) or row.get("version") == "false":
        return None
    try:
        truth, thinks = _holds(claim, lambda s, p: look(s, p, False)), _holds(claim, look)
    except (KeyError, TypeError):
        return None
    return (truth, bool(thinks)) if truth is not None and truth != bool(thinks) else None


def shuffle(q, rng=random) -> dict:
    """Options, and both lists of a matching question, in random order: the writer likes to put the right one first and in step."""
    if q.get("format") == "matching" and len(q.get("list1") or ()) == 4 and len(q.get("list2") or ()) == 5:
        one, two = rng.sample(range(4), 4), rng.sample(range(5), 5)        # new place -> old place
        q["list1"], q["list2"] = [q["list1"][i] for i in one], [q["list2"][i] for i in two]
        for o in q.get("options") or ():
            old = o.get("pairs") if isinstance(o, dict) else None
            if isinstance(old, dict) and set(old) == set(PQRS) and set(old.values()) <= {1, 2, 3, 4, 5}:
                o["pairs"] = {PQRS[n]: two.index(old[PQRS[i]] - 1) + 1 for n, i in enumerate(one)}
    if q.get("format") != "count" and isinstance(q.get("options"), list):
        q["options"] = rng.sample(q["options"], len(q["options"]))
    return q


def _fits(cand, sid, entry):
    """Does a List-II entry hold for a species? None when code cannot tell."""
    from core.pipeline.inorg_products import same_species
    prop = str(entry.get("property") or "").strip()
    if prop == "identity":
        return same_species(sid, entry.get("value"), None)
    props = {**S.askable(sid), **cand["_props"].get(sid, {})}
    if prop in props:
        return S.compare(prop, props[prop], entry.get("value"))
    if prop.startswith("oxidation_state:") and not re.search(re.escape(prop.split(":")[1]) + r"(?![a-z])", sid):
        return False                               # the element is not in it
    return None


def _match(cand, q, labels, rows, truth, trace) -> list:
    """The key of a matching question, into truth and trace; what the writer has to fix."""
    one, two, problems = [x for x in q.get("list1") or [] if isinstance(x, dict)], [x for x in q.get("list2") or [] if isinstance(x, dict)], []
    if len(one) != 4 or len(two) != 5:
        truth.extend([None] * len(rows))
        return [f"matching needs 4 entries in list1 and 5 in list2, the draft has {len(one)} and {len(two)}"]
    made, right = {e["to"] for e in cand.get("_path", ())} or set(cand["nodes"][1:]), {}
    if sum(str(e.get("property") or "") != "identity" for e in two) < 2:
        problems.append("List-II holds formulas almost only: at least two entries must be a property with its value")
    for p, item in zip(PQRS, one):
        sid = _resolve(item.get("species"), labels)
        if sid not in made:
            problems.append(f"{p}: {item.get('species')!r} is not a product of the sequences")
            continue
        if re.search(r"(?<![A-Za-z0-9])" + re.escape(sid) + r"(?![A-Za-z0-9(\[])", str(item.get("text", "")).translate(str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789"))):
            problems.append(f"{p} gives the formula {sid}: say how it is made")
        fits = [_fits(cand, sid, e) for e in two]
        if None in fits:
            problems.append(f"code cannot tell if List-II entry {fits.index(None) + 1} holds for {sid}: use its formula or a property listed for all four")
        elif sum(fits) != 1:
            problems.append(f"{p} ({sid}) fits {sum(fits)} entries of List-II, it must fit exactly one")
        else:
            right[p] = fits.index(True) + 1
        trace.append({"tx": [], "src": sid, "dst": "List-II", "formula": "decided by code from the stored facts and reactions", "inputs": {"entry": p},
                      "outputs": {"fits": right.get(p)}})
    sids = [_resolve(x.get("species"), labels) for x in one]
    for t in cand.get("_traps", ()):               # the student who takes the wrong product must find a partner for it
        if t["right"] not in sids:
            problems.append(f"the trapped product {t['right']} is not in list1")
    hard = [t["wrong"] for t in cand.get("_traps", ()) if t["hard"]] or [t["wrong"] for t in cand.get("_traps", ())]
    if hard and not any(_says(w, e) for w in hard for e in two):        # four right entries leave room for one wrong one
        problems.append(f"no List-II entry fits a tempting wrong product: one must fit {' or '.join(dict.fromkeys(hard))}")
    pairs = [{str(k): v for k, v in r["pairs"].items()} if isinstance(r.get("pairs"), dict) else {} for r in rows]
    if any(set(x) != set(PQRS) or not set(x.values()) <= {1, 2, 3, 4, 5} for x in pairs):
        problems.append('every option needs "pairs" with P, Q, R and S, each 1 to 5')
    elif len({tuple(sorted(x.items())) for x in pairs}) != len(pairs):
        problems.append("two options are the same")
    elif len(right) == 4:
        problems += _open([{p: x[p] == right[p] for p in PQRS} for x in pairs], "matching")
        for p, sid in zip(PQRS, sids):
            lures = {n for n, e in enumerate(two, 1) for t in cand.get("_traps", ()) if t["right"] == sid and _says(t["wrong"], e)}
            if lures and not any(x[p] in lures for x in pairs):
                problems.append(f"matching: one option must pair {p} with its tempting wrong entry {' or '.join(map(str, sorted(lures)))}")
    for r, x in zip(rows, pairs):
        r["text"] = "; ".join(f"{p} → {x[p]}" for p in PQRS if p in x)
        truth.append(len(right) == 4 and x == right)
    return list(dict.fromkeys(problems))


def _says(sid, entry) -> bool:
    """A List-II entry fits a tempting wrong product, of which no approved fact is needed."""
    from core.pipeline.inorg_products import same_species
    prop = str(entry.get("property") or "").strip()
    if prop == "identity":
        return same_species(sid, entry.get("value"), None)
    known = {**_element_zero(sid), **S.known(sid)}
    return prop in known and bool(S.compare(prop, known[prop], entry.get("value")))


def _display(cand, sid):
    return sid


def full_stem(q, result) -> str:
    stem = str(q["stem"]).strip()
    if q["format"] == "count":
        lines = "\n".join(f"({i + 1}) {t}" for i, t in enumerate(result.options))
        return f"{stem}\n{lines}\nGive the answer as an integer."
    if q["format"] == "matching":
        stem += "\nList-I\n" + "\n".join(f"({p}) {x['text']}" for p, x in zip(PQRS, q["list1"]))
        stem += "\nList-II\n" + "\n".join(f"({n}) {x['text']}" for n, x in enumerate(q["list2"], 1))
    lines = "\n".join(f"({LETTERS[i]}) {t}" for i, t in enumerate(result.options))
    tail = ("Choose all the correct options." if q["format"] == "msq" else "Choose the one correct option.")
    return f"{stem}\n{lines}\n{tail}"


# ── run ──────────────────────────────────────────────────────────────────────

def run(adapter, coverage, bb, log, chapter=None, rng=None) -> dict:
    """Like qfirst.run, for inorganic. {"status": "accepted", "payload"} or {"status": "none"}; raises Parked."""
    from core.pipeline import inorg_exceptions, inorg_system as SY, qf_checks
    from core.pipeline.qf_design import design_problems
    from core.pipeline.qfirst import over_budget
    rng = rng or random.Random()
    cap = adapter.config.get("max_run_spend")
    name = adapter.config["display_name"]
    only = os.environ.get("INORG_ONLY")            # "products" / "list" / "statements" / "linked" / "system": one kind only
    for n_draw in range(1, MAX_DRAWS + 1):
        if over_budget(cap):
            break
        if only in ("products", "list", "statements", "linked"):
            made = _list_question(adapter, rng, bb, log, n_draw, kind=only)
            if made is not None:
                return made
            continue
        if GEMINI_PICKS and not only:              # stage 1 is Gemini's: reactions, traps and exceptions
            from core.pipeline import inorg_pick
            done = _accepted_engines(adapter)
            pick = inorg_pick.next_pick(adapter, [*bb.tried_edges(), *(tuple(e.get("graph_edges") or ()) for e in done)],
                                        _with_twins(_graph(adapter), SY.load_memory()["unconfirmed_edges"]), _asked_kinds(done))
            if pick is None:
                print("  Gemini picked nothing that can be keyed")
                break
            kind, cand = pick
            print(f"  [pick] {kind}: {cand['description']} ({cand['_why_hard'][:160]})")
            if kind == "linked":
                made = _list_question(adapter, rng, bb, log, n_draw, kind="linked", cand=cand)
                if made is not None:
                    return made
                continue
        r = 1.0 if GEMINI_PICKS and not only else 0.0 if only == "system" else rng.random()
        if (only == "system" or r < SYSTEM_SHARE) and not getattr(adapter, "_systems_empty", False):
            made = _system_question(adapter, rng, bb, log, n_draw)
            if made is not None:
                return made
            if not getattr(adapter, "_systems_empty", False) or only == "system":
                continue
            # I1 (2026-11-26): no system left wasted 6 of 10 draws of a run; this draw becomes a hidden-products one,
            # and the rest of the run skips systems
            print("  (no reaction system left: this draw makes a hidden-products question instead)")
            made = _list_question(adapter, rng, bb, log, n_draw, kind="products")
            if made is not None:
                return made
            continue
        if r < SYSTEM_SHARE:                       # systems used up earlier in this run: a hidden-products draw
            r = 0.0
        else:
            r -= SYSTEM_SHARE
        if r < PRODUCTS_SHARE + LIST_SHARE + LINKED_SHARE:
            made = _list_question(adapter, rng, bb, log, n_draw, kind="products" if r < PRODUCTS_SHARE
                                  else "list" if r < PRODUCTS_SHARE + LIST_SHARE else "linked")
            if made is not None:
                return made
            continue
        if not GEMINI_PICKS or only:
            accepted = [tuple(e.get("graph_edges") or ()) for e in _accepted_engines(adapter)]
            refused = _with_twins(_graph(adapter), SY.load_memory()["unconfirmed_edges"])
            cand = draw(adapter, rng, tried=[*bb.tried_edges(), *accepted], bad=refused)
        if cand is None:
            print("  no reaction chains left")
            break
        if "_exceptions" not in cand and (rng.random() < inorg_exceptions.SHARE or cand.get("_weight", 1) < MIN_WEIGHT):
            cand["_exceptions"] = inorg_exceptions.offer(rng, [*cand["nodes"], *(t["wrong"] for t in cand["_traps"])],
                                                         inorg_exceptions.used_in(_accepted_engines(adapter)))
        print(f"\n╔═══ DRAW {n_draw}: {cand['description']} ({', '.join(cand['chapters'])}) ═══╗")
        bb.start_chain(cand)
        bad = check_products(cand)                 # before the design, the dearest call
        bb.note("product_check", disagree=bad)
        if bad:
            for b in bad:                          # kept for later runs (not a failed call: that says nothing)
                if not b["checker"].startswith("error:"):
                    SY._remember("unconfirmed_edges", b["edge"], {"graph": b["graph"], "checker": b["checker"],
                                                                  "from": "chain"})
            log({"event": "product_disagreement", "chain": cand["edges"], "reactions": bad})
            print(f"  ✗ product check (GPT-6 Luna, blind) differs on {len(bad)} step(s): "
                  + "; ".join(f"{b['graph']} vs {b['checker']}" for b in bad)[:240] + "; next draw")
            continue
        try:
            design = design_question(name, cand)
        except ValueError as e:
            bb.note("design_unusable", error=str(e)[:300])
            print(f"    design unusable: {str(e)[:160]}")
            continue
        if "impossible" in design:
            bb.note("impossible", reason=design["impossible"], at="design")
            print(f"    designer: no hard question on this sequence: {design['impossible'][:160]}")
            log({"event": "formulas_impossible", "chain": cand["edges"]})
            continue
        bb.note("design", **{k: v for k, v in design.items() if not k.startswith("_")})
        print(f"  [design] hides {design['hidden']}; format {design['format']}; trap: {str(design.get('trap'))[:110]}")
        problem = design_problems(design, adapter.subject)
        if problem:
            bb.note("design_rejected", problem=problem)
            print(f"    design rejected: {problem[:160]}")
            continue
        previous, found, made, failed = None, [], None, "question_failed"
        for attempt in range(1 + CLAIM_RETRIES):
            if over_budget(cap):
                return {"status": "none"}
            try:
                q = write(name, cand, design, previous=previous, found=found)
            except ValueError as e:
                bb.note("question", attempt=attempt + 1, error=str(e)[:300])
                print(f"    question reply unusable: {str(e)[:120]}")
                continue
            result, probs = evaluate(cand, q)
            if not probs:
                probs = question_review.problems(full_stem(q, result), result.trace)
                if probs and probs[0].startswith("not reviewed by"):      # an outage, not a fault: ask again once
                    probs = question_review.problems(full_stem(q, result), result.trace)
                question_review.remember("inorganic", probs, cand["nodes"])
            bb.note("question", attempt=attempt + 1, **{k: q.get(k) for k in ("stem", "format", "labels", "list1", "list2", "options",
                                                                               "items", "asked_label")})
            if probs and probs[0].startswith("not reviewed by"):          # the writer has nothing to fix: drop it
                bb.note("not_reviewed", attempt=attempt + 1, problems=probs)
                print(f"    {probs[0]}: asked twice, question dropped; next draw")
                failed = "not_reviewed"
                break
            if probs:
                bb.note("question_rejected", attempt=attempt + 1, problems=probs)
                print(f"    claims rejected: {'; '.join(probs)[:220]}")
                previous, found = q, found + [p for p in probs if p not in found]
                continue
            made = (q, result)
            break
        if made is None:
            log({"event": failed, "chain": cand["edges"]})
            continue
        q, result = made
        stem = full_stem(q, result)
        values = {"options": result.options, "mode": q["format"], "labels": q.get("labels") or {}}
        bb.note("qfirst", stem=stem, answer=result.answer, trace=result.trace, traps=result.traps)
        n_true = sum(1 for t in result.trace if t["outputs"].get("claim true") or t["outputs"].get("is the hidden species"))
        print(f"  [key] {result.answer} (computed by code: {n_true} true claim(s))")
        sig = dedup.signature(adapter.subject, cand["txs"] or cand["edges"], values)
        if dedup.duplicate_of(sig):
            print("  [dedup] same as an accepted question; next draw")
            continue
        floor = qf_checks._level_floor(adapter.subject)
        lvl = qf_checks.jev_level(stem) if floor is not None else None
        if lvl is not None:
            print(f"    [level] Jev: {lvl:.2f}; floor {floor:.2f}")
            bb.note("level", score=lvl, floor=floor)
            if lvl < floor:
                log({"event": "too_easy", "chain": cand["edges"], "reason": f"level {lvl:.2f} < {floor:.2f}"})
                print("  ✗ below JEE Advanced level (before the ladder is paid for); next draw")
                continue
        decision = _judge_medium_hard(adapter, cand, values, result, stem, bb, log, sig)
        log({"event": decision["decision"], "chain": cand["edges"], "round": bb.current["rounds"], "stem": stem,
             "answer": result.answer, "reason": decision.get("reason")})
        if decision["decision"] == "accept":
            return {"status": "accepted", "payload": {
                "cand": cand, "plan": None, "values": values, "scenario": f"inorganic question-first ({q['format']})",
                "result": result, "stem": stem, "decision": decision, "sig": sig, "solver_code": None}}
        print(f"  ✗ {decision['decision']}" + (f" ({decision.get('reason')})" if decision.get("reason") else "")
              + "; next draw")
    return {"status": "none"}


def _asked_kinds(engines) -> dict:
    """{kind of thing asked: accepted linked questions with it}."""
    import collections
    return collections.Counter(str(e.get("form", "")).partition("inorganic_linked:")[2] for e in engines)


def _list_question(adapter, rng, bb, log, n_draw, kind="list", cand=None):
    """One count question built and keyed by code, then judged like any other: kind "list" (how many species
    in this list, inorg_list.py), "statements" (which are correct, inorg_statements.py), "linked" (linked steps that end in
    an amount or a property, inorg_linked.py) or "products" (hidden products of
    listed reactions, inorg_products.py).
    The accepted result, or None (a product not confirmed, too easy, a duplicate, nothing left to draw)."""
    import collections
    from core.pipeline import flow, inorg_exceptions as EX, inorg_linked, inorg_list, inorg_products, inorg_statements, inorg_system as SY
    if kind == "products":
        if not hasattr(adapter, "_bad_products"):
            adapter._bad_products = set()          # reactions the blind check did not confirm in this run
        edges = inorg_products.with_naive(list(_graph(adapter)["edges"].values())) + inorg_products.variant_edges()
        used = {f: 0 for f in inorg_products.FAMILIES}   # accepted hidden-products questions per family
        for e in _accepted_engines(adapter):
            f = str(e.get("form", "")).partition("inorganic_hidden_products:")[2]
            if f in used:
                used[f] += 1
        prefer = min(sorted(used), key=lambda f: (used[f], rng.random()))
        # refused reactions from earlier runs too, with their duplicates (live review round 3: the ambiguous SO2/H2SO3
        # reaction came back every run); a failed call is never kept
        g = _graph(adapter)
        refused = _with_twins(g, set(SY.load_memory()["unconfirmed_edges"]) | adapter._bad_products)
        asked = asked_reaction_sets(adapter)
        cand = inorg_products.draw(edges, rng, tried=bb.tried_edges(), bad=refused, prefer=prefer, asked=asked,
                                   used=collections.Counter(e for a in asked for e in a))
    elif kind == "statements":
        cand = inorg_statements.draw(rng, tried=bb.tried_edges(), used=used_statements(adapter))
    elif kind == "linked" and cand is None:
        done = _accepted_engines(adapter)
        tried = [*bb.tried_edges(), *(tuple(e.get("graph_edges") or ()) for e in done)]
        cand = inorg_linked.draw(rng, tried=tried, uses=trap_uses(adapter, tried), used=_asked_kinds(done),
                                 bad=_with_twins(_graph(adapter), SY.load_memory()["unconfirmed_edges"]))
    elif kind == "list":
        cand = inorg_list.draw(rng, tried=bb.tried_edges(), used=used_list_conditions(adapter))
    if cand is None:
        print(f"  nothing left to draw ({kind})")
        return None
    # the answer becomes m + n (inorg_exceptions.py), always when a linked question has one easy trap only
    also = kind != "statements" and (rng.random() < EX.COUNT_SHARE or cand.get("_linked", {}).get("weight", MIN_TOTAL) < MIN_TOTAL)
    told = [s for t in cand.get("_linked", {}).get("traps", ()) for s in (t["right"], t["wrong"])] + [
        *cand.get("nodes", ()), *cand.get("_list", {}).get("species", ())]
    if also and kind == "linked" and "exceptions" not in cand["_linked"]:
        cand["_linked"]["exceptions"] = EX.offer(rng, told, EX.used_in(_accepted_engines(adapter)))
    print(f"\n╔═══ DRAW {n_draw}: {cand['description']} ({', '.join(cand['chapters'])}) ═══╗")
    bb.start_chain(cand)
    if kind == "products":                         # every product named blind before anything else is paid for
        bad = inorg_products.check(cand)
        bb.note("product_check", disagree=bad)
        if bad:
            adapter._bad_products.update(b["edge"] for b in bad)
            for b in bad:                          # kept for later runs (not a failed call: that says nothing)
                if not str(b.get("checker", "")).startswith("error:"):
                    SY._remember("unconfirmed_edges", b["edge"], {"graph": b["graph"], "checker": b["checker"],
                                                                  "from": "hidden_products"})
            log({"event": "product_disagreement", "chain": cand["edges"], "reactions": bad})
            print(f"  ✗ product check (GPT-6 Luna, blind) differs on {len(bad)} reaction(s): "
                  + "; ".join(f"{b['graph']} vs {b['checker']}" for b in bad)[:240] + "; next draw")
            return None
        print(f"  [product check] all {len(cand['_products']['rows'])} products confirmed (GPT-6 Luna, blind)")
        stem, result = inorg_products.question(cand)
    else:
        bad = inorg_linked.check(cand) if kind == "linked" else []      # before the design, the dearest call
        bb.note("product_check", disagree=bad)
        if bad:
            for b in bad:                          # kept for later runs (not a failed call: that says nothing)
                if not b["checker"].startswith("error:"):
                    SY._remember("unconfirmed_edges", b["edge"], {"graph": b["graph"], "checker": b["checker"], "from": "linked"})
            log({"event": "product_disagreement", "chain": cand["edges"], "reactions": bad})
            print("  ✗ product check (GPT-6 Luna, blind) differs: " + "; ".join(f"{b['graph']} vs {b['checker']}" for b in bad)[:240] + "; next draw")
            return None
        made = (inorg_linked.make(adapter.config["display_name"], cand, bb) if kind == "linked"      # worded by models, keyed by code
                else (inorg_statements if kind == "statements" else inorg_list).question(cand))
        if made is None:
            log({"event": "question_failed", "chain": cand["edges"]})
            return None
        stem, result = made
    if also and kind != "linked" and (picked := EX.choose(rng, told, EX.used_in(_accepted_engines(adapter)))):
        EX.add_count(result, picked)
        stem = (f"{stem.removesuffix('Give the answer as an integer.').strip()} m. Of the three statements below, n are correct.\n"
                f"{EX.block(picked)}\nThe value of m + n is ____.\nGive the answer as an integer.")
    real = question_review.nearest_real(stem.split("[Given")[0])      # code keeps real questions out, whatever a prompt says
    if real:
        print(f"  ✗ too close to the real question {real[0][0]}; next draw")
        return None
    mode = {"products": "hidden_products", "list": "species_list"}.get(kind, kind)
    values = {"options": result.options, "mode": mode,
              "labels": {}}
    bb.note("qfirst", stem=stem, answer=result.answer, trace=result.trace, traps=result.traps)
    print(f"  [question] {stem.splitlines()[0]}")
    print(f"  [key] {result.answer} (computed by code)")
    # hidden products (retired) keep their old signature so earlier accepted ones still match
    sig = (_signature(adapter, cand, mode) if kind != "products"
           else dedup.signature(adapter.subject, cand["edges"], values))
    if dedup.duplicate_of(sig):                    # before the level check is paid for
        print("  [dedup] same as an accepted question; next draw")
        return None
    from core.pipeline import qf_checks            # Jev's level check, calibrated on real inorganic papers
    floor = qf_checks._level_floor(adapter.subject)
    if floor is not None:                          # live run of 2026-11-24: a Main-level list (1.33) was accepted
        lvl = qf_checks.jev_level(stem)
        if lvl is not None:
            print(f"    [level] Jev: {lvl:.2f}; floor {floor:.2f}")
            bb.note("level", score=lvl, floor=floor)
            if lvl < floor:
                log({"event": "too_easy", "chain": cand["edges"], "reason": f"level {lvl:.2f} < {floor:.2f}"})
                print("  ✗ below JEE Advanced level (before the ladder is paid for); next draw")
                return None
    decision = _judge_medium_hard(adapter, cand, values, result, stem, bb, log, sig)
    log({"event": decision["decision"], "chain": cand["edges"], "round": bb.current["rounds"], "stem": stem,
         "answer": result.answer, "reason": decision.get("reason")})
    if decision["decision"] == "accept":
        return {"status": "accepted", "payload": {
            "cand": cand, "plan": None, "values": values, "scenario": {
                "products": "inorganic hidden products (count)", "list": "inorganic species list (count)",
                "statements": "inorganic statements", "linked": "inorganic linked steps"}[kind],
            "result": result, "stem": stem, "decision": decision, "sig": sig, "solver_code": None}}
    print(f"  ✗ {decision['decision']}" + (f" ({decision.get('reason')})" if decision.get("reason") else "")
          + "; next draw")
    return None


def _accepted_engines(adapter) -> list:
    """The engine records of accepted inorganic questions (rejected-on-review ones left out), [] if none."""
    path = adapter.config.get("output_file")
    try:
        with open(path, encoding="utf-8") as f:
            recs = json.load(f)
    except (OSError, ValueError, TypeError):
        return []
    try:                                           # tools/results.py reject lists ids here; outputs/ keeps the record
        with open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))),
                               "results", "rejected.json"), encoding="utf-8") as f:
            rejected = set(json.load(f))
    except (OSError, ValueError, TypeError):
        rejected = set()
    return [r.get("engine") or {} for r in recs if isinstance(r, dict) and not r.get("rejected")
            and r.get("question_id") not in rejected]


def asked_reaction_sets(adapter) -> list:
    """The reaction ids of each accepted hidden-products question (live runs hp_8-10 repeated XeF₂, NO₂⁺, the CO shift
    and Al₄C₃: only a few reactions carry a geometry trap)."""
    out = []
    for e in _accepted_engines(adapter):
        for key in e.get("graph_edges") or []:
            if str(key).startswith("products:"):
                out.append(frozenset(str(key).split(":", 3)[3].split(",")))
    return out


def asked_species_sets(adapter) -> list:
    """For each accepted reaction-system question, the set of lettered species it asks about. A new system that
    asks about two of the same species is the same question to a student whatever reaction leads in (batch
    2026-11-25: NaNO₂ + NH₄Cl → N₂ → NH₃ accepted after NH₄NO₂ → N₂ → NH₃ and NaNO₃ → ... → N₂ → NH₃)."""
    out = []
    for e in _accepted_engines(adapter):
        labels = (e.get("givens") or {}).get("labels") or {}
        if str(e.get("form", "")).startswith("inorganic_system") and labels:
            out.append(frozenset(labels))
    return out


def asked_fact_pairs(adapter) -> set:
    """(species, fact key) pairs accepted reaction-system questions already state, e.g. ("NO", "bond_order")."""
    out = set()
    for e in _accepted_engines(adapter):
        if not str(e.get("form", "")).startswith("inorganic_system"):
            continue
        for t in e.get("trace") or []:
            m = re.search(r"\(species (.+)\)\s*$", str(t.get("formula", "")))
            if m:
                out.add((m.group(1), t.get("dst")))
    return out


def used_list_conditions(adapter) -> dict:
    """How many accepted species-list questions use each condition pair, e.g. {"magnetism=paramagnetic&
    hybridisation=d2sp3": 3}; the list draw favours the less used (batch 2026-11-25: 3 of the first 4 were that one)."""
    out = {}
    for e in _accepted_engines(adapter):
        for key in e.get("graph_edges") or []:
            if str(key).startswith("list:"):
                cond = str(key).split(":")[1]
                out[cond] = out.get(cond, 0) + 1
    return out


def used_statements(adapter) -> dict:
    """How many accepted questions use each rule of inorg_statements.py: {"R12": 3}."""
    import collections
    return dict(collections.Counter(str(k).split(":")[1] for e in _accepted_engines(adapter)
                                    for k in e.get("graph_edges") or [] if str(k).startswith("statement:")))


def _signature(adapter, cand, mode) -> str:
    """The duplicate-store signature of a code-built question: what the student works on, never its random
    dressing. cand["edges"] is already order-free (a system's sorted reaction ids; a list's conditions and sorted
    species). Before 2026-11-25 the signature also held the random letters and the shuffled options, so the same
    system or list could be accepted again with other letters or in another order (review item #13). For a system
    this means one accepted question per reaction system, whatever its form or statements."""
    return dedup.signature(adapter.subject, cand["edges"], {"mode": mode})


class _SolvedTooLow(Exception):
    """Raised inside flow.judge once the ladder's result is noted and a TOO_EASY_SOLVERS model solved first."""

    def __init__(self, council: dict):
        super().__init__(council.get("first_solver"))
        self.council = council


class _StopAtLadder:
    """The blackboard as flow.judge sees it, for inorganic only: every call goes to the real one, but the moment
    the ladder's result is noted with GLM first, the judgement stops. Without it flow.judge went on to a second
    Jev level call and an insight-hint re-solve for every failed model, then _medium_hard threw the result away
    (review item #7, 2026-11-25; run 11 draw 3 paid for both). flow.judge itself is unchanged."""

    def __init__(self, bb):
        self._bb = bb

    def __getattr__(self, name):
        return getattr(self._bb, name)

    def note(self, stage, **data):
        out = self._bb.note(stage, **data)
        if stage == "council" and data.get("first_solver") in TOO_EASY_SOLVERS:
            raise _SolvedTooLow(data)
        return out


def _readable(result, m) -> bool:
    """The member gave an answer code can read: a parsed answer line, or an option-letter / number answer.
    A garbled line ("[TYPE: chemistry] [CALC_VALUE:] ...", live run 12) is NOT a wrong answer: it says nothing
    about the question, only about the model's formatting."""
    from core.pipeline import flow
    if m.get("final_value") is not None:
        return True
    v = m.get("final_answer")
    if v is None:
        return False
    if result.kind == "letters":
        return bool(re.fullmatch(r"\s*\(?[A-D]\)?(?:\s*(?:,|and|&)?\s*\(?[A-D]\)?)*\s*\.?\s*", str(v)))
    return flow._code_match(result, m) is not None


def _measured_solver(result, solve):
    """stages.council_solve as the inorganic ladder uses it (the author, 2026-11-25, after the real-question
    measurement in calibration/ladder_vs_students_inorganic.py):
      - an unreadable answer is asked again, up to REASKS times; it never counts as a failure. Still unreadable:
        CouncilMemberFailed, so flow.judge parks the question (held, judged again next run), never a verdict;
      - the bottom step (Granite) answers up to BOTTOM_TRIES times and counts as solved once it is right more
        than BOTTOM_MAX_RIGHT times; it fails after BOTTOM_TRIES - BOTTOM_MAX_RIGHT wrong answers. A question
        Granite gets right about half the time is borderline, not medium-hard: it is not accepted."""
    from core.pipeline import flow
    from core.pipeline.stages import CouncilMemberFailed
    bottom = models.LADDER[0][0]

    def one(stem, name, spec):
        for k in range(1 + REASKS):
            m = solve(stem, [name], spec)[0]
            if _readable(result, m):
                return m
            print(f"    [{name}] unreadable answer ({str(m.get('final_answer'))[:50]!r}); asking again")
        raise CouncilMemberFailed(f"{name}: no readable answer in {1 + REASKS} tries")

    def measured(stem, names=None, spec=None):
        out = []
        for name in names or [n for n, _ in models.COUNCIL]:
            if name != bottom:
                out.append(one(stem, name, spec))
                continue
            tries, ok = [], []
            while (sum(ok) <= BOTTOM_MAX_RIGHT and len(ok) - sum(ok) < BOTTOM_TRIES - BOTTOM_MAX_RIGHT):
                tries.append(one(stem, name, spec))
                ok.append(flow._grade(result, tries[-1])["counts_as_solved"])
            n = sum(ok)
            solved = n > BOTTOM_MAX_RIGHT
            print(f"    [{name}] {n}/{len(tries)} tries right → {'solved' if solved else 'failed'} "
                  f"({', '.join(str(m.get('final_answer'))[:12] for m in tries)})")
            pick = next(m for m, s in zip(tries, ok) if s == solved)
            out.append({**pick, "bottom_tries": f"{n}/{len(tries)}",
                        "bottom_answers": [m.get("final_answer") for m in tries]})
        return out
    return measured


def _judge_medium_hard(adapter, cand, values, result, stem, bb, log, sig) -> dict:
    """flow.judge for inorganic, with the measured solver (_measured_solver) in place of stages.council_solve
    for this judgement only; flow.judge's own code is unchanged, and so are organic and physical.
    A failed call parks the question with its key (flow.Parked item), so the next run judges it again as it was
    (judge_parked; before 2027-01-02 it could not be rebuilt and went on hold)."""
    from unittest import mock
    from core.pipeline import flow, stages
    try:
        with mock.patch.object(stages, "council_solve", _measured_solver(result, stages.council_solve)):
            return _medium_hard(flow.judge(adapter, cand, None, values, result, stem, _StopAtLadder(bb), log))
    except flow.Parked as p:
        p.item.update(json.loads(json.dumps({"values": values, "result": vars(result), "sig": sig,
                                             "hint": cand.get("_hint")}, default=str)))
        raise
    except _SolvedTooLow as e:
        for g in e.council.get("members") or []:
            print(f"    [{g['name']}] {g.get('final_answer')} → {'solved' if g.get('counts_as_solved') else 'failed'}")
        solver = e.council["first_solver"]
        print(f"    inorganic: {solver} solved it → below medium Advanced (no level check or hints paid)")
        return {"decision": "too_easy", "reason": f"{solver} solved it (inorganic: medium-hard only)",
                "first_solver": solver, "graded": e.council.get("members") or []}


def judge_parked(adapter, cand, item, bb, log) -> tuple:
    """(result, decision) for a question parked by _judge_medium_hard: the stored key, the same ladder rules."""
    result = ChainResult.__new__(ChainResult)
    vars(result).update(item["result"])            # with options and form, which are set after a result is made
    return result, _judge_medium_hard(adapter, cand, item["values"], result, item["stem"], bb, log, item["sig"])


def _medium_hard(decision: dict) -> dict:
    """Inorganic only: an accepted question that GLM solves is lower-tier Advanced; the author wants medium to
    hard (2026-11-25), so it counts as too easy here. flow.judge itself is unchanged for every subject."""
    if decision.get("decision") == "accept" and decision.get("first_solver") in TOO_EASY_SOLVERS:
        print(f"    inorganic: {decision['first_solver']} solved it → below medium Advanced")
        return {**decision, "decision": "too_easy", "reason": f"{decision['first_solver']} solved it (inorganic: "
                                                                "medium-hard only)"}
    return decision


def _system_question(adapter, rng, bb, log, n_draw):
    """One "reaction system, products as letters" question (inorg_system.py): built and keyed by code, worded
    like a real paper, every letter confirmed blind, then the level gate and the ladder (medium-hard only).
    The accepted result, or None."""
    from core.pipeline import flow, inorg_system as SY, qf_checks
    if not hasattr(adapter, "_bad_system"):
        adapter._bad_system = set()                # edges whose product the blind check did not confirm
    memory = SY.load_memory()                      # what earlier runs learned (review item #6, 2026-11-25)
    g = _graph(adapter)
    cand = SY.draw(g, rng, tried=bb.tried_edges() | {(k,) for k in memory["bottom_solved"]},
                   bad=_with_twins(g, adapter._bad_system | set(memory["unconfirmed_edges"])),
                   asked=asked_species_sets(adapter))
    if cand is None:
        print("  no reaction system left")
        adapter._systems_empty = True
        return None
    cand["_system"]["asked_facts"] = asked_fact_pairs(adapter)   # the statements avoid what was asked before
    print(f"\n╔═══ DRAW {n_draw}: {cand['description']} ({', '.join(cand['chapters'])}) ═══╗")
    bb.start_chain(cand)
    sig = _signature(adapter, cand, "inorganic_system")
    if dedup.duplicate_of(sig):                    # checked before anything is paid for
        print("  [dedup] a question on this reaction system was already accepted; next draw")
        return None
    made = SY.question(cand, rng)
    if made is None:
        print("  ✗ no four mixed statements on this system; next draw")
        return None
    stem, result, form, prose = made
    print(f"  [question] {form}, {'prose' if prose else 'scheme'} opening; key {result.answer} (code)")
    bad = SY.check_letters(cand, result.opening)   # identity of every letter, blind (reactions only, no options)
    bb.note("letter_check", disagree=bad)
    if bad:
        for e, _b in SY.blamed_steps(cand, bad):  # not the correct steps after a misread one
            adapter._bad_system |= _with_twins(g, {e["id"]})
        SY.remember_unconfirmed(cand, bad)         # later runs skip it too (a failed call is not kept)
        log({"event": "letter_disagreement", "chain": cand["edges"], "letters": bad})
        print(f"  ✗ letter check (GPT-6 Luna, blind) differs on {len(bad)}: "
              + "; ".join(f"{b['letter']} {b['graph']} vs {b['checker']}" for b in bad)[:240] + "; next draw")
        return None
    print(f"  [letter check] all {len(cand['_system']['labels'])} letters confirmed (GPT-6 Luna, blind)")
    values = {"options": result.options, "mode": f"system_{form}", "labels": dict(cand["_system"]["labels"])}
    bb.note("qfirst", stem=stem, answer=result.answer, trace=result.trace, traps=result.traps)
    floor = qf_checks._level_floor(adapter.subject)
    if floor is not None:
        lvl = qf_checks.jev_level(stem)
        if lvl is not None:
            print(f"    [level] Jev: {lvl:.2f}; floor {floor:.2f}")
            bb.note("level", score=lvl, floor=floor)
            if lvl < floor:
                log({"event": "too_easy", "chain": cand["edges"], "reason": f"level {lvl:.2f} < {floor:.2f}"})
                print("  ✗ below JEE Advanced level (before the ladder is paid for); next draw")
                return None
    decision = _judge_medium_hard(adapter, cand, values, result, stem, bb, log, sig)
    log({"event": decision["decision"], "chain": cand["edges"], "round": bb.current["rounds"], "stem": stem,
         "answer": result.answer, "reason": decision.get("reason")})
    if decision["decision"] == "too_easy" and decision.get("first_solver") == models.LADDER[0][0]:
        SY.remember_bottom_solved(cand, decision["first_solver"], stem)    # easy whatever the statements
    if decision["decision"] == "accept":
        return {"status": "accepted", "payload": {
            "cand": cand, "plan": None, "values": values, "scenario": f"inorganic reaction system ({form})",
            "result": result, "stem": stem, "decision": decision, "sig": sig, "solver_code": None}}
    print(f"  ✗ {decision['decision']}" + (f" ({decision.get('reason')})" if decision.get("reason") else "")
          + "; next draw")
    return None
