"""
inorg_exceptions.py: all exceptions and student mistakes of the concept book and all trap rules of real JEE papers as ONE pool for every inorganic question type (the author,
2027-01-02: "Keep all exceptions for all question types, no need to sort"; "Add all the exceptions rn", easy ones with less weight).

Each is a rule of knowledge/inorg_statements.json with a true statement and a tempting false one. A question may take some
from offer(): the models choose which, but code prints the stored words and knows which are true.

    reactions            one option or item is an exception (inorg_qfirst.py)
    linked, lists, products   the number asked becomes m + n, n being how many of three exceptions are correct: add_count()
    statements           one of the four may be any exception (inorg_statements.py)
"""

from __future__ import annotations

import re

from core.engine.base import EngineError
from core.engine.inorganic import species as S
from core.pipeline.inorg_products import pretty
from core.pipeline.inorg_products import level, student_answers
from core.pipeline.inorg_statements import RULES, formulas, weight

SHARE = 0.5              # reaction and statement questions that hold one
COUNT_SHARE = 0.5        # number questions that become m + n (0.25 until the author asked for more traps, 2027-01-02)
OFFERED = 10
NEAR = 12                # one that shares an element with the question is this much more likely: it looks at home there
POOL = {r["id"]: r for r in RULES}
LETTERS = "PQR"


def _names(rule) -> set:
    return formulas(rule["true"]) | formulas(rule["false"])


def _elements(names) -> set:
    """Of the species, without common ions and ligands: CuSO4 is about Cu, not about S."""
    plain = (re.sub(r"SO[4₄]|NO[3₃]|CO[3₃]|NH[3₃]|NH[4₄]|CN", "", x) for x in names)
    return {el for x in plain for el in re.findall(r"[A-Z][a-z]?", x)} - {"O", "H"}


_WORDS = {"xenon": "Xe", "krypton": "Kr", "copper": "Cu", "zinc": "Zn", "mercury": "Hg", "palladium": "Pd", "sodium": "Na", "lithium": "Li", "boron": "B",
          "aluminium": "Al", "silver": "Ag", "chlorine": "Cl", "silicon": "Si", "carbon": "C", "nitrate": "N", "nitrite": "N", "arsenate": "As",
          "phosphorus": "P", "iodides": "I", "sulphides": "S", "cobalt": "Co", "iron": "Fe", "nickel": "Ni", "manganese": "Mn", "chromium": "Cr",
          "gold": "Au", "tin": "Sn", "magnesium": "Mg", "calcium": "Ca", "barium": "Ba", "potassium": "K", "platinum": "Pt", "titanium": "Ti"}
_SYMBOLS = "Tl Pd Zn Cd Hg Cu Cr Mn Fe Ni Co Na Li Be Pb Sn Ti Zr Xe Ca Ba Mg Ga Al Ag Au Bi Sb Si Br Cl".split()


def _about(rule) -> set:
    """The elements a pair of statements is about, also where it names them in words (xenon) or as a bare symbol (Tl)."""
    text = rule["true"] + " " + rule["false"]
    return (_elements(_names(rule)) | {el for w, el in _WORDS.items() if re.search(rf"\b{w}\b", text, re.I)}
            | {el for el in _SYMBOLS if re.search(rf"\b{el}(?![a-z])", text)})


_ABOUT = {i: _about(r) for i, r in POOL.items()}


def offer(rng, species=(), used=None, k=OFFERED) -> list:
    """Ids of k exceptions, drawn at random by weight: easy ones half as often, used ones less, those near the question more. None names a species of the question, and no two name the same one: a statement
    must not give another one, or a hidden product, away."""
    used, seen, out = used or {}, {pretty(s) for s in species} | set(species), []
    near = _elements(seen)
    weights = {i: weight(r, used) * (NEAR if _ABOUT[i] & near else 1) for i, r in POOL.items()}
    for i in sorted(POOL, key=lambda i: -rng.random() ** (1 / weights[i])):        # a weighted draw without putting back
        if not _names(POOL[i]) & seen:
            out.append(i)
            seen |= _names(POOL[i])
        if len(out) == k:
            break
    return out


def worth(ids) -> float:
    """An exception is a trap too (the author, 2027-01-02): 0.5 for an easy one, 1 for any other."""
    return sum(0.5 if POOL[i].get("easy") else 1 for i in ids)


_DIGITS = str.maketrans("₀₁₂₃₄₅₆₇₈₉⁺⁻⁰¹²³⁴⁵⁶⁷⁸⁹", "0123456789+-0123456789")


def _core(name) -> str:
    """The part that gives a species away in any salt or charge: [Co(NH3)6] of [Co(NH3)6]Cl3, IO3 of KIO3, HIO3 and IO3-."""
    s = name.translate(_DIGITS)
    if m := re.search(r"\[[^\]]+\]", s):
        return m[0]
    try:
        s = S.to_formula_charge(s)[0]
    except (EngineError, ValueError, IndexError):
        pass
    return re.sub(r"^(?:\(NH4\)2|NH4|(?:Na|K|Li|H)\d?)(?=[A-Z])", "", s)


def _gives_away(rule, cores) -> bool:
    said = {_core(x) for x in _names(rule)}
    lone = lambda x: m[1] if (m := re.fullmatch(r"([A-Z][a-z]?)\d*", x)) else None       # I3- tells of I2
    if {lone(x) for x in said} & {lone(c) for c in cores} - {None}:
        return True
    return bool(said & cores) or any(len(x) > 2 and x not in ("CN", "NH3", "H2O", "SCN") and f"({x})" in c for x in said for c in cores if c[0] == "[")


def naming(ids, species) -> list:
    """Those of the picked ids that name no species of the question and not the same one as an earlier id: none gives another away."""
    seen, out, cores = {pretty(s) for s in species} | set(species), [], {_core(s) for s in species}
    for i in dict.fromkeys(ids):
        if not _names(POOL[i]) & seen and not _gives_away(POOL[i], cores):
            out.append(i)
            seen |= _names(POOL[i])
    return out


def label(i) -> str:
    """easy, hard, or proven with the results of its real question: low marks may come from skipping, so the wrong answers are told too."""
    if level(POOL[i]["source"]) != "proven":
        return "easy" if POOL[i].get("easy") else "hard"
    full, wrong = student_answers(POOL[i]["source"])
    return f"PROVEN: {full:.0f} % right" + (f", {wrong:.0f} % wrong" if wrong is not None else "")


def fitting(ids, species) -> list:
    """Those of the ids that are about an element of the question; the rest would look out of place."""
    near = _elements(set(species)) | {el for s in species for el in re.findall(r"\[([A-Z][a-z]?)", s)}
    return [i for i in ids if _ABOUT[i] & near]


def belonging(ids, main, species) -> list:
    """Those of the ids about what the question turns on (main: its start and products), that speak of no element beyond its species, reagents too (the author, 2027-01-02, of CrO3 and Mn2O7 in a
    question on chromium: "like unrelated to question"). The pool keeps them all."""
    here = {el for s in species for el in re.findall(r"[A-Z][a-z]?", s)}
    return [i for i in fitting(ids, main) if _ABOUT[i] <= here]


def listing(ids) -> str:
    return "\n".join(f'- {i} ({label(i)}): true: "{POOL[i]["true"]}"; false: "{POOL[i]["false"]}"' for i in ids)


def text(i, version) -> str:
    return POOL[i]["true" if version == "true" else "false"]


def row(i, version, option) -> dict:
    """The line of the trace: what the key rests on."""
    return {"tx": [], "src": i, "dst": "approved exception", "formula": f"{POOL[i]['true']} (source: {', '.join(POOL[i]['source'])})",
            "inputs": {"option": option, "statement": text(i, version)}, "outputs": {"claim true": version == "true"}}


def choice_problem(picked, offered) -> str | None:
    """Why three chosen statements [{"id", "version"}] cannot be used, or None."""
    if not isinstance(picked, list) or len(picked) != 3 or any(not isinstance(p, dict) for p in picked):
        return "choose exactly three statements"
    if len({p.get("id") for p in picked}) != 3 or any(p.get("id") not in offered or p.get("version") not in ("true", "false") for p in picked):
        return "a statement is not one of the list, or its version is not true or false"
    return None if len({p["version"] for p in picked}) == 2 else "the three statements must not be all true or all false"


def choose(rng, species=(), used=None) -> list:
    """Three statements picked by code, for the kinds that no model designs."""
    ids, n_true = offer(rng, species, used, 3), rng.choice((1, 2))
    return [{"id": i, "version": "true" if k < n_true else "false"} for k, i in enumerate(ids)] if len(ids) == 3 else []


def block(picked) -> str:
    return "\n".join(f"({a}) {text(p['id'], p['version'])}." for a, p in zip(LETTERS, picked))


def add_count(result, picked) -> None:
    """Turn the key m of a number question into m + n, with the traps of both parts."""
    n = sum(p["version"] == "true" for p in picked)
    m = result.answer
    add = lambda v: v + n if isinstance(v, int) else round(v + n, 2)
    result.answer = add(m)
    result.traps = [{**t, "wrong_answer": add(t["wrong_answer"])} for t in result.traps] + [
        {"id": f"statement{a}", "desc": f"misjudges: {text(p['id'], p['version'])}",
         "wrong_answer": add(m) + (-1 if p["version"] == "true" else 1)} for a, p in zip(LETTERS, picked)]
    result.trace = result.trace + [row(p["id"], p["version"], a) for a, p in zip(LETTERS, picked)]
    result.asks = f"m + n, with m = {result.asks} and n = the number of correct statements among P, Q and R"


def used_in(engines) -> dict:
    """{exception id: accepted questions that hold it}."""
    import collections
    return dict(collections.Counter(t.get("src") for e in engines for t in e.get("trace") or [] if t.get("src") in POOL))
