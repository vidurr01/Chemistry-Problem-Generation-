"""
inorg_options.py: option questions of INORGANIC in which every option is a reaction of its own ("which of these give a paramagnetic
product?").

The author, 2027-01-02: option questions printed the product, held statements that had nothing to do with the question, and were easy. Of 48
real questions with several right options the ones fewest students solved are often of this kind (2014 P1 Q28: 7 % fully right, 2022 P2 Q11:
2 %): each option is another reaction to work out, so one mistake spoils the answer, and no product is printed.

Gemini chooses the question and its reactions from the groups below and words them. Code knows the key from the stored products: an option is
offered only when the student who takes the tempting wrong product judges it the other way round.
"""

from __future__ import annotations

import itertools
import random
import re

from core import models
from core.engine.base import ChainResult, EngineError
from core.engine.chem import parse_formula
from core.pipeline import inorg_products as IP
from core.pipeline import inorg_qfirst as IQ
from core.pipeline import question_review, style_examples

N = 4
SHARED = 1               # reactions a question may have in common with an earlier one (three runs gave nearly the same question, 2027-01-02)
MIN_HARD = 2             # hard traps in one question (the author, 2027-01-02: with one it was Mains level, with three above it)
LETTERS = "ABCD"
# {what is asked: the stored properties that answer it}; the metal's magnetism for salts and complexes alike
KINDS = {"magnetism": ("metal_ion_magnetism", "complex_magnetism"), "unpaired": ("metal_ion_unpaired", "complex_unpaired"),
         "shape": ("shape", "central_shape"), "hybridisation": ("hybridisation", "central_hybridisation")}
WORDS = {"magnetism": "the metal in the product is {v}", "unpaired": "the metal ion in the product has {v} unpaired electron(s)",
         "shape": "the product is {v} around its central atom", "hybridisation": "the central atom of the product is {v} hybridised"}
_IN_WORDS = {"H2O": "water|hydroly|aqueous|moist|steam", "O2": "oxygen|air", "H2": "hydrogen", "N2": "nitrogen", "Cl2": "chlorine", "Br2": "bromine",
             "I2": "iodine", "P4": "phosphorus", "S8": "sulphur|sulfur", "O3": "ozone", "CO2": "carbon dioxide", "NH3": "ammonia", "NaOH": "sodium hydroxide",
             "HCl": "hydrochloric", "HNO3": "nitric", "H2SO4": "sulphuric|sulfuric"}


def means(kind, value) -> str:
    """What an option has to fulfil, exactly."""
    if kind == "forms":
        return f"the reaction gives {IP.pretty(value)}"
    if kind.startswith("oxidation_state:"):
        return f"{kind.split(':')[1]} is in the oxidation state {float(value):+g} in the product that holds it"
    return WORDS[kind].format(v=value)


def _asked(prop):
    return prop if prop.startswith("oxidation_state:") else next((k for k, props in KINDS.items() if prop in props), None)


def _reactions(adapter) -> dict:
    """inorg_pick's table of reactions, made once."""
    if not hasattr(adapter, "_reaction_table"):
        from core.pipeline import inorg_pick
        adapter._reaction_table = inorg_pick._reactions(adapter)
    return adapter._reaction_table


def groups(adapter) -> dict:
    """{"Q3": (kind, value, {"R12": (true?, hard?, the trap)})} of every question that N of its reactions can make with traps worth MIN_TOTAL,
    a hard one among them, and with both right and wrong options."""
    if hasattr(adapter, "_option_groups"):
        return adapter._option_groups
    traps, found = IQ._traps(adapter), {}
    for i, e in _reactions(adapter).items():
        for t in traps.get(e["id"], ()):
            asks = [("forms", t["right"], True)]
            if t["wrong"] not in IP.made_too(e):                       # it does form, beside the product we ask about
                asks.append(("forms", t["wrong"], False))
            for prop, (right, wrong) in t["changes"].items():
                kind = _asked(prop)                                 # a property of "the product" only where one product can be meant
                if kind and not IP.unclear(e, kind.split(":")[1] if ":" in kind else None):
                    asks += [(kind, str(right), True), (kind, str(wrong), False)]
            for kind, value, truth in asks:
                found.setdefault((kind, value), {}).setdefault(i, (truth, t["hard"], t))
    good = []
    for (kind, value), rs in found.items():
        # two traps of one reaction may pull apart (right for one, wrong for the other): the truth is about the right product, the same for both
        weights = sorted((1 if hard else IQ.EASY_WEIGHT for _, hard, _ in rs.values()), reverse=True)[:N]
        if len(rs) >= N and len({x[0] for x in rs.values()}) == 2 and any(x[1] for x in rs.values()) and sum(weights) >= IQ.MIN_TOTAL:
            good.append((kind, value, rs))
    adapter._option_groups = {f"Q{n}": g for n, g in enumerate(good, 1)}
    return adapter._option_groups


def _real(adapter, edge) -> set:
    """The real questions a reaction's trap comes from."""
    if not hasattr(adapter, "_trap_sources"):
        adapter._trap_sources = IP.trap_sources()
    return set(re.findall(r"20\d\dP\d_Q\d+", adapter._trap_sources.get(edge["id"], "")))


def _together(adapter, a, b) -> bool:
    """Two reactions may stand in one question: not the same change, not from one real question."""
    return (a["from"], a["to"]) != (b["from"], b["to"]) and not _real(adapter, a) & _real(adapter, b)


def ready(adapter) -> dict:
    """The groups that can make a valid question of N reactions, MIN_HARD of them hard. The others stay in groups() and come in by
    themselves as soon as they can."""
    if not hasattr(adapter, "_options_ready"):
        table = _reactions(adapter)

        def fits(rs, ids):
            return (len({rs[i][0] for i in ids}) == 2 and sum(1 if rs[i][1] else IQ.EASY_WEIGHT for i in ids) >= IQ.MIN_TOTAL
                    and all(_together(adapter, table[a], table[b]) for a, b in itertools.combinations(ids, 2)))

        def makes_one(rs):
            hard = [i for i in rs if rs[i][1]]
            return any(fits(rs, (*h, *x)) for h in itertools.combinations(hard, MIN_HARD) for x in itertools.combinations([i for i in rs if i not in h], N - MIN_HARD))
        adapter._options_ready = {q: g for q, g in groups(adapter).items() if makes_one(g[2])}
    return adapter._options_ready


def sets(adapter, tried=(), bad=()) -> dict:
    """{"O12": (group, (four reactions))}: every set that keeps all the rules, with the earlier questions in mind. Gemini chooses among them;
    while it put sets together by itself, 9 of its 15 broke a rule (2027-01-02)."""
    table, before, pairs, out = _reactions(adapter), [set(t) for t in tried], {}, []

    def together(a, b):
        if (a, b) not in pairs:
            pairs[a, b] = _together(adapter, table[a], table[b])
        return pairs[a, b]
    for q, (_kind, _value, rs) in ready(adapter).items():
        for ids in itertools.combinations([i for i in rs if table[i]["id"] not in bad], N):
            if (sum(rs[i][1] for i in ids) >= MIN_HARD and len({rs[i][0] for i in ids}) == 2
                    and sum(1 if rs[i][1] else IQ.EASY_WEIGHT for i in ids) >= IQ.MIN_TOTAL
                    and all(together(a, b) for a, b in itertools.combinations(ids, 2))
                    and not any(len({table[i]["id"] for i in ids} & t) > SHARED for t in before)):
                out.append((q, ids))
    return {f"O{n}": x for n, x in enumerate(out, 1)}


def menu(adapter, ready_sets) -> str:
    table, lines = _reactions(adapter), []
    for q, (kind, value, rs) in ready(adapter).items():
        mine = {o: ids for o, (g, ids) in ready_sets.items() if g == q}
        if not mine:
            continue
        here = {i: rs[i] for i in rs if any(i in ids for ids in mine.values())}
        each = lambda truth: "".join(f"\n    {i}{' HARD' if hard else ''}: {IP._reaction(table[i])} -> {table[i]['to']}, not {t['wrong']}"
                                     for i, (right, hard, t) in here.items() if right == truth)
        lines.append(f"{q}: {means(kind, value)}\n  right:{each(True)}\n  not right, but for a student who falls for the trap:{each(False)}"
                     + "\n  sets: " + "; ".join(f"{o} {' '.join(ids)}" for o, ids in mine.items()))
    return "\n".join(lines)


def candidate(adapter, pick, tried=(), bad=()) -> tuple:
    """(candidate, None) of a picked option question, or (None, why not)."""
    table, ids = _reactions(adapter), pick.get("reactions")
    if pick.get("group") not in ready(adapter):
        return None, f"group {pick.get('group')!r} is not an id of the list"
    kind, value, rs = groups(adapter)[pick["group"]]
    if not isinstance(ids, list) or len(set(ids)) != N or any(i not in rs for i in ids):
        return None, f"{pick['group']} needs {N} different reactions of its own line, not {ids!r}"
    edges = [table[i] for i in ids]
    if any(e["id"] in bad for e in edges):
        return None, f"{ids} holds a reaction whose product was not confirmed"
    if len({(e["from"], e["to"]) for e in edges}) < N:
        return None, f"two of {ids} are the same change"
    n_true, total = sum(rs[i][0] for i in ids), sum(1 if rs[i][1] else IQ.EASY_WEIGHT for i in ids)
    if not 1 <= n_true <= N - 1:
        return None, f"{pick['group']}: one to three of the reactions must be right, not {n_true}"
    if total < IQ.MIN_TOTAL or sum(rs[i][1] for i in ids) < MIN_HARD:
        return None, f"{pick['group']}: {sum(rs[i][1] for i in ids)} of {ids} are HARD, at least {MIN_HARD} are needed"
    real = [x for e in edges for x in _real(adapter, e)]
    if twice := {x for x in real if real.count(x) > 1}:
        return None, f"two of {ids} come from the real question {min(twice)}"
    if before := next((t for t in tried if len({e["id"] for e in edges} & set(t)) > SHARED), None):
        return None, f"{sorted(i for i, e in zip(ids, edges) if e['id'] in before)} stood together in an earlier question: at most {SHARED} may come again"
    cand = IQ.candidate(adapter, [([e], [e["from"], e["to"]], [rs[i][2]]) for i, e in zip(ids, edges)])
    cand.update(_condition=(kind, value), _truth=[rs[i][0] for i in ids], _weight=total, _total=total, _exceptions=[],
                description=f"{means(kind, value)}: " + " | ".join(f"{e['from']} → {e['to']}" for e in edges))
    return cand, None


def earlier(adapter, tried) -> str:
    """The option questions made before, as Gemini's ids, for the picker."""
    ids = {e["id"]: i for i, e in _reactions(adapter).items()}
    sets = [[ids[x] for x in t if x in ids] for t in dict.fromkeys(map(tuple, tried)) if len(t) == N]
    sets = [", ".join(s) for s in sets if len(s) == N]
    return (f"  Reactions of earlier questions, set by set: {'; '.join(sets[-40:])}. A new one shares at most {SHARED} with each, and asks for another thing if it can.\n"
            if sets else "")


def design(cand) -> dict:
    """The design is made when Gemini picks the group and its reactions; here only its form for the steps after it."""
    asked = means(*cand["_condition"])
    return {"system": f"four separate reactions; asked: {asked}", "hidden": {}, "format": "msq", "situation": asked, "insight": cand.get("_why_hard", ""),
            "links": "each option is a reaction to work out", "route": "find the product of each reaction, then judge it", "trap": IQ.traps_text(cand),
            "student_must_notice": cand.get("_why_hard", ""), "given": "the reactants and conditions", "asked": asked, "why_hard": cand.get("_why_hard", "")}


def write(subject_name, cand, previous=None, found=()) -> dict:
    kind, _value = cand["_condition"]
    lines = "\n".join(f"{n}. {IP._reaction(e)}" + ("" if kind == "forms" else f" (the product that holds {IQ._elements(e['to'])} is meant)")
                      for n, e in enumerate(cand["_path"], 1))
    redo = ("\nYOUR PREVIOUS DRAFT, rejected:\n" + str({k: previous.get(k) for k in ("stem", "options")})
            + "\nFix every one of these and change nothing that was right:\n" + "\n".join(f"- {p}" for p in found) + "\n") if previous else ""
    examples = style_examples.stems("inorganic", "msq", random.Random())
    prompt = f"""You are a senior JEE Advanced {subject_name} paper setter. Word ONE question whose four options are four separate reactions. The student
has to work out the product of each by himself; one mistake spoils the answer. Plain text, Unicode subscripts, no LaTeX.

WHAT IS ASKED of every option, exactly: {means(*cand["_condition"])}

THE FOUR REACTIONS, as far as the student may know them:
{lines}

What students wrongly expect (never hint at it):
{IQ.traps_text(cand)}
{redo}
Rules:
- "stem": one or two sentences that ask in which reaction(s) this holds, worded as a real paper does, with the formula, number or word that is asked
  about in it. It must be clear which product is meant.
- "options": one for each reaction, "n" its number, "text" what is done: every reactant and reagent by its formula, and every condition given above, none
  left out and none added. Each in the same style and of about the same length, so that none stands out.
- Never name the product of a reaction or the tempting wrong one, nor say what is seen (a colour, a gas, a precipitate) beyond the lines above.
- Do not write option letters or the answer.
{style_examples.block(examples)}
Return JSON: {{"stem": "...", "options": [{{"n": 1, "text": "..."}}, ... four of them]}}"""
    out = models.ask_json("options", models.DESIGNER, "You set hard chemistry exam papers. Output JSON only.", prompt, temperature=0.7,
                          max_tokens=models.GEMINI3_DESIGN_CAP,
                          **({"reasoning_effort": models.GEMINI3_DESIGN_LEVEL} if models.GEMINI3_DESIGN_LEVEL else {}))
    if not out.get("stem") or not isinstance(out.get("options"), list):
        raise ValueError("the writer returned no stem or no options")
    rows = [o for o in out["options"] if isinstance(o, dict)]
    random.shuffle(rows)
    return {"stem": str(out["stem"]).strip(), "format": "msq", "labels": {}, "options": rows, "_style_examples": examples}


def _named(text, bare) -> bool:
    """The text gives this formula, with or without a charge (S2O3 in S2O32-)."""
    return bool(re.search(r"(?<![A-Za-z0-9(\[])" + re.escape(bare) + r"(?:\d?[+-])?(?![A-Za-z0-9(\[])", IP._flat(text)))


def _formulas(text) -> set:
    """The formulas a reaction names, without their charge: compounds, molecules and ions of several atoms, not a bare element."""
    out = set()
    for x in re.findall(r"[A-Z\[(][A-Za-z0-9\[\]()]*[+-]?", IP._flat(text)):
        x = x.strip("(") if x.count("(") > x.count(")") else x
        if not x.strip("()[]+-"):                                  # a bracket of the sentence
            continue
        x = IP.S.to_formula_charge(x)[0]
        try:
            if re.search(r"\d|[A-Z].*[A-Z]", x) and parse_formula(x)[0]:
                out.add(x)
        except (EngineError, ValueError, KeyError, IndexError):
            pass
    return out


def evaluate(cand, q) -> tuple:
    """(result, problems): the key from the stored products; what the writer has to fix."""
    kind, value = cand["_condition"]
    rows, problems = q["options"], []
    if sorted(r.get("n") for r in rows if isinstance(r.get("n"), int)) != list(range(1, N + 1)) or len(rows) != N:
        return None, [f"give exactly one option for each reaction 1 to {N}, with its number in \"n\""]
    stem = str(q["stem"])
    if kind == "forms" and not _named(stem, IP.S.to_formula_charge(value)[0]):
        problems.append(f"the stem must name {IP.pretty(value)}")
    if kind in WORDS and not re.search(rf"(?<!\w){re.escape(str(value))}(?!\w)", IP._flat(stem)) and not (kind == "unpaired" and re.search(r"unpaired", stem)):
        problems.append(f"the stem must say {value!r}")
    truth, trace = [], []
    for k, r in enumerate(rows):
        e, t, text = cand["_path"][r["n"] - 1], cand["_traps"][r["n"] - 1], str(r.get("text") or "")
        known = _formulas(IP._reaction(e))
        for sid in {e["to"], t["wrong"]}:
            bare = IP.S.to_formula_charge(sid)[0]
            one = re.fullmatch(r"[A-Z][a-z]?", bare)              # Fe2+ is not named by Fe3+, nor Cu by Cu2+
            told = re.search(rf"(?<![A-Za-z0-9(\[]){re.escape(sid)}(?![A-Za-z0-9(\[+-])", IP._flat(text)) if one else _named(text, bare)
            if bare not in known and not (one and re.search(rf"(?<![A-Za-z0-9(\[]){re.escape(sid)}(?![A-Za-z0-9(\[+-])", IP._flat(IP._reaction(e)))) and told:
                problems.append(f"option {r['n']} names {IP.pretty(sid)}: the student has to work it out")
        missing = [x for x in sorted(known) if not _named(text, x) and not re.search(_IN_WORDS.get(x, "$^"), text, re.I)]
        missing += [x for x in re.findall(r"(?<![A-Za-z₀-₉\d])\d{2,}", IP.printed_condition(e)) if x not in text]
        if missing:
            problems.append(f"option {r['n']} leaves out {', '.join(missing)}")
        truth.append(cand["_truth"][r["n"] - 1])
        trace.append({"tx": [], "src": e["from"], "dst": e["to"], "formula": f"{IP._reaction(e)} gives {IP.pretty(e['to'])}, not {IP.pretty(t['wrong'])} ({t['why']})",
                      "inputs": {"option": LETTERS[k], "asked": means(kind, value)}, "outputs": {"claim true": truth[-1]}})
    whole = " ".join([stem, *(str(r.get("text")) for r in rows)])
    if hit := style_examples.copied(whole, q.get("_style_examples")):
        problems.append(f'the draft copies the wording of a real JEE question ("{hit}")')
    if real := question_review.nearest_real(whole):
        problems.append(f"this is too close to the real question {real[0][0]}: word it in another way")
    if problems:
        return None, problems
    traps = [{"id": f"option{LETTERS[k]}", "desc": f"takes {t['wrong']} for {t['right']}", "wrong_answer": LETTERS[k]}
             for k, r in enumerate(rows) if not truth[k] for t in [cand["_traps"][r["n"] - 1]]]
    res = ChainResult(answer="".join(LETTERS[k] for k, x in enumerate(truth) if x), unit="", kind="letters", asks=stem, trace=trace, traps=traps, constants=[])
    res.options = [str(r["text"]).strip() for r in rows]
    res.form = f"inorganic_options:{kind}"
    return res, []
