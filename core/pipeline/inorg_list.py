"""
inorg_list.py: the JEE Advanced "how many species in this list" question for INORGANIC chemistry, built by code.

    "Among [Co(CO)₃(NO)], XeF₄, [PCl₄]⁺, [PdCl₄]²⁻, [Cu(CN)₄]³⁻ …, the total number of species with tetrahedral
     geometry is"

About nine in ten real Advanced inorganic questions make the student judge every item of a list of mixed species
(complexes, molecules, ions, diatomics), and the lists are chosen so that the usual rule fails on some of them
(d⁸ Pd is square planar while d¹⁰ Cu(I) is tetrahedral; XeF₄ has four F but is square planar). Main asks one fact.

Code builds the whole question: since 2026-11-25 it picks TWO conditions ("paramagnetic and tetrahedral",
"polar and sp³d") and a list in which
    - some species meet both (the answer is never 0, 1 or all but one),
    - at least one meets only the first and one only the second (half right), and
    - the rest meet neither.
One condition was too easy at medium-hard (Granite solved 6 of 8 judged lists).
Since 2027-01-01 every list is built on the trap rules of real papers (docs/inorg_trap_rules.md): code also works out
what the usual rule says about each species ("usual"), two or three species break it (TRAP_COUNTS), and a student who trusts
it gets a wrong total. With that, one condition is asked too, over complexes and molecules together (JEE Advanced 2024).
Every value is computed by core/engine/inorganic/properties.py; no model writes or judges any part of the key.
"""

from __future__ import annotations

import re

from core.engine.base import ChainResult, EngineError
from core.engine.inorganic import properties as P
from core.engine.inorganic import species as S
from core.engine.inorganic import tables as T

N_MIN, N_MAX = 7, 10           # species in the list (real papers: 6 to 11)
MIN_LOOKALIKES = 2             # two conditions: species that meet only one of them
TRAP_COUNTS = {2: 0.5, 3: 0.5}             # chance of 2 or 3 species that the usual rule counts wrongly: more are preferred (the author)

# Species added to the fact tables' lists for these questions (each value checked by hand on 2026-11-24).
# Left out on purpose: [Co(NH3)6]2+ (books differ on its hybridisation), P4 and metal nitrosyls (outside the
# property functions). The second line of each was confirmed for the trap rules on 2027-01-01, with sources.
EXTRA_COMPLEXES = ("[PdCl4]2-", "[Cu(CN)4]3-", "[Ni(H2O)6]2+", "[Cr(CN)6]3-", "[Zn(CN)4]2-", "[Co(CN)6]3-",
                   "[Cu(NH3)4]2+", "[Mn(CN)6]3-", "[NiBr4]2-", "[AuCl4]-", "[RhCl6]3-", "[OsCl6]2-", "[V(CO)6]-",
                   "[Co(CO)4]-", "[Fe(CO)4]2-", "[AgF4]-", "[CuF6]3-", "[Co(C2O4)3]3-")
EXTRA_MOLECULES = ("SiO4^4-", "PO4^3-", "XeO2F2", "I3+", "BrF3", "SCl2", "SiCl4", "ClO2-", "BrO3-", "IO4-",
                   "NCl3", "CCl4", "ICl2-", "IF4+", "BrF4-", "ClF2+", "PH3", "H2S",
                   "SeF4", "TeCl4", "KrF2", "IBr2-", "SbF5^2-", "AlCl4-", "BF4-", "SiF4", "PCl4+", "CS2", "N3-")
CENTRAL = {"SO2Cl2": "S", "SOCl2": "S", "XeOF2": "Xe"}            # species whose central atom must be named
EXTRA_MOLECULES += tuple(CENTRAL)

CHAPTER = {"complex": "coordination_compounds", "molecule": "chemical_bonding", "diatomic": "chemical_bonding"}


def subject(s: str) -> str:
    """A list species as the approved-facts file names it: 'SO4^2-' as is, 'I3-' -> 'I3^1-' (here one charge, where the
    graph reads 'S2-' as S 2-), '[Fe(CN)6]4-' as is."""
    m = re.fullmatch(r"([^\[\]^]+)([+-])", s)
    return f"{m.group(1)}^1{m.group(2)}" if m else s


def _if_approved(s, kind, value, shown=None):
    """The value, or None (never asked) while the fact is not approved."""
    return (value if shown is None else shown) if S.approved(subject(s), kind, value) else None


_BY_ATOMS = {2: ("linear", "sp"), 3: ("trigonal planar", "sp2"), 4: ("tetrahedral", "sp3"),
             5: ("trigonal bipyramidal", "sp3d"), 6: ("octahedral", "sp3d2"), 7: ("pentagonal bipyramidal", "sp3d3")}


def _usual_complex(d) -> dict:
    """The short-cut: a strong ligand (CN-, CO, en, NH3) pairs every electron, a weak one pairs none; with four ligands
    strong means square planar and weak tetrahedral. It forgets the metal, its row, its d count and an odd electron."""
    strong = any(P.LIGANDS[l][2] in ("strong", "nh3") for l in d["ligands"])
    shape, hyb = ((("square planar", "dsp2") if strong else ("tetrahedral", "sp3")) if d["coordination_number"] == 4
                  else (d["geometry"], "d2sp3" if strong else "sp3d2"))
    return {"shape": shape, "hybridisation": hyb, "magnetism": "diamagnetic" if strong else "paramagnetic"}


def _usual_molecule(d, attached) -> dict:
    """The short-cut for an expanded octet: count the atoms and forget the lone pairs; lone pairs make it polar. Nobody
    calls H2O linear, so for other molecules the usual rule is the right answer."""
    if "d" not in d["hybridisation"]:
        return {"shape": d["shape"], "hybridisation": d["hybridisation"], "polarity": "polar" if d["polar"] else "non-polar"}
    shape, hyb = _BY_ATOMS[attached]
    return {"shape": "linear" if d["shape"] == "linear" else shape, "hybridisation": hyb,
            "polarity": "non-polar" if d["shape"] == shape else "polar"}


def _rows():
    """species -> {"class", "attached", "shape", "hybridisation", "magnetism", "polarity"} (only what code decides), and
    "usual": what the usual rule says about each of these, right or wrong."""
    rows = {}
    for e in dict.fromkeys(T.COMPLEXES + EXTRA_COMPLEXES):
        try:
            d = P.complex_info(e)
        except EngineError:
            continue
        spin = S.spin_text(d["d_electrons"], d["unpaired"])
        rows[e] = {"class": "complex", "attached": d["coordination_number"],
                   "shape": _if_approved(e, "shape", d["geometry"]),
                   "hybridisation": _if_approved(e, "hybridisation", d["hybridisation"]),
                   "magnetism": _if_approved(e, "spin", spin, d["magnetism"]), "usual": _usual_complex(d)}
    for s in dict.fromkeys(T.MOLECULES + EXTRA_MOLECULES):
        try:
            d = P.vsepr(s, CENTRAL.get(s))
        except EngineError:
            continue
        n = sum(d["ligands"].values())
        r = {"class": "molecule", "attached": n, "shape": _if_approved(s, "shape", d["shape"]),
             "hybridisation": _if_approved(s, "hybridisation", d["hybridisation"]), "usual": _usual_molecule(d, n)}
        if d["polar"] is not None and not re.search(r"[+-]$", s):  # molecules only
            r["polarity"] = _if_approved(s, "polarity", "polar" if d["polar"] else "non-polar")
        rows[s] = r
    for s in T.DIATOMICS:
        try:
            d = P.mo_diatomic(s)
        except EngineError:
            continue
        if d.get("bond_order", 0) > 0:             # He2, Be2, Ne2 do not exist
            mo = S.mo_text(d["bond_order"], d["unpaired"])
            odd = d["unpaired"] % 2                # the usual rule: an even number of electrons is diamagnetic
            rows[s] = {"class": "diatomic", "attached": 1, "magnetism": _if_approved(s, "mo", mo, d["magnetism"]),
                       "usual": {"magnetism": "paramagnetic" if odd else "diamagnetic"}}
    return rows


ROWS = _rows()

_SUB = str.maketrans("0123456789", "₀₁₂₃₄₅₆₇₈₉")
_SUP = str.maketrans("0123456789+-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁺⁻")
_SUP_DIGITS = str.maketrans("0123456789", "⁰¹²³⁴⁵⁶⁷⁸⁹")          # sp3d2 -> sp³d²


def pretty(sid: str) -> str:
    """'SO4^2-' -> 'SO₄²⁻', '[Fe(CN)6]4-' -> '[Fe(CN)₆]⁴⁻', 'I3-' -> 'I₃⁻', 'NO2+' -> 'NO₂⁺'."""
    m = re.fullmatch(r"(.*?)(?:\^(\d*[+-])|(?<=\])(\d*[+-])|([+-]))?", sid)
    body, charge = m.group(1), m.group(2) or m.group(3) or m.group(4) or ""
    body = re.sub(r"(?<=[A-Za-z\)\]])(\d+)", lambda x: x.group(1).translate(_SUB), body)
    return body + charge.translate(_SUP)


def tried_keys(tried) -> set:
    """The draw keys already used, as strings. The pipeline passes Blackboard.tried_edges(), a set of TUPLES of
    edge keys (("list:...",)); tests pass a plain list. Comparing a string against the tuples never matched, so a
    question could be drawn twice in one run (review of 2026-11-25)."""
    return {k for t in tried or () for k in (t if isinstance(t, (tuple, list)) else (t,))}


# Two conditions per list (the author, 2026-11-25): one condition was solved by Granite in 6 of 8 judged lists, so
# every item now needs two judgements. Pairs where one value does not fix the other: shape x hybridisation left
# out (a molecule's shape fixes its hybridisation), polarity x shape too (in our table every shape is all polar or
# all non-polar, so no draw passed the "half right both ways" rule).
PAIRS = (("magnetism", "shape"), ("magnetism", "hybridisation"),       # complexes
         ("polarity", "hybridisation"),                                 # molecules
         ("shape",), ("magnetism",))                                    # one condition, all classes together
# "the total number of species that ... and ..."
THAT = {"magnetism": "are {value}", "polarity": "are {value}", "shape": "have {value} geometry",
        "hybridisation": "have {value} hybridisation of the central atom"}


def _shown(prop, value):
    return value.translate(_SUP_DIGITS) if prop == "hybridisation" else value


def _cond(props, values) -> str:
    return "&".join(f"{p}={v}" for p, v in zip(props, values))


def draw(rng, tried=(), used=None):
    """A candidate for one list question, or None. tried: keys already used in this run.
    used: {condition: accepted questions using it}; a condition is drawn with weight 1/(1 + uses), so accepted
    lists spread over the conditions (batch 2026-11-25: 3 of the first 4 asked paramagnetic and d2sp3).
    Items: some meet every condition (counted); with two conditions at least one meets only the first and one only the
    second (half right); the rest meet none. Two or three of them break the usual rule (TRAP_COUNTS), and its total is wrong."""
    tried = tried_keys(tried)
    used = used or {}
    options = []                                    # every (pair, values) a list can ask, with its weight
    for props in PAIRS:
        pool = {s: r for s, r in ROWS.items() if all(r.get(p) for p in props)}
        for values in sorted({tuple(r[p] for p in props) for r in pool.values()}):
            options.append((props, values, 1.0 / (1 + used.get(_cond(props, values), 0))))
    n_traps = rng.choices(list(TRAP_COUNTS), TRAP_COUNTS.values())[0]
    for _ in range(3000):
        props, values, _w = rng.choices(options, weights=[w for *_, w in options])[0]
        pool = {s: r for s, r in ROWS.items() if all(r.get(p) for p in props)}
        meets = {s: tuple(r[p] == v for p, v in zip(props, values)) for s, r in pool.items()}
        usual = {s: all(r["usual"][p] == v for p, v in zip(props, values)) for s, r in pool.items()}
        both = [s for s, m in meets.items() if all(m)]
        first = [s for s, m in meets.items() if m == (True, False)]
        second = [s for s, m in meets.items() if m == (False, True)]
        neither = [s for s, m in meets.items() if not any(m)]
        two = len(props) == 2
        if two and not (first and second):
            continue                                # one condition would imply the other: not two judgements
        n = rng.randint(N_MIN, N_MAX)
        k = rng.randint(2, n - 2)
        n1 = rng.randint(1, max(1, min(len(first), (n - k) // 2))) if two else 0
        n2 = rng.randint(1, max(1, min(len(second), n - k - n1 - 1))) if two else 0
        n0 = n - k - n1 - n2
        if len(both) < k or n0 < 0 or len(neither) < n0 or n1 > len(first) or n2 > len(second):
            continue
        half = rng.sample(first, n1) + rng.sample(second, n2)
        chosen = rng.sample(both, k) + half + rng.sample(neither, n0)
        rng.shuffle(chosen)
        traps = [s for s in chosen if usual[s] != all(meets[s])]
        if len(traps) != n_traps or sum(usual[s] for s in chosen) == k:
            continue
        cond = _cond(props, values)
        key = f"list:{cond}:" + ",".join(sorted(chosen))
        if key in tried:
            continue
        truth = [all(meets[s]) for s in chosen]
        chapters = list(dict.fromkeys(CHAPTER[pool[s]["class"]] for s in chosen))
        return {"edges": [key], "nodes": chosen, "chapters": chapters, "txs": [], "trap_ids": [],
                "description": f"how many species: {' and '.join(f'{p} = {v}' for p, v in zip(props, values))} "
                               f"({n} species, {sum(truth)} true)",
                "_list": {"properties": list(props), "values": list(values), "species": chosen, "truth": truth,
                          "computed": [[pool[s][p] for p in props] for s in chosen], "lookalikes": half, "traps": traps,
                          "usual_total": sum(usual[s] for s in chosen)},
                "_hint": "Judge every species on each condition: count its electrons (metal d electrons and the "
                         "ligand's field strength, or the central atom's lone pairs) first. The usual rule "
                         "fails on " + ", ".join(pretty(s) for s in traps) + "."}
    return None


def question(cand):
    """(stem, ChainResult) for a candidate from draw()."""
    L = cand["_list"]
    props, values = L["properties"], L["values"]
    phrase = " and ".join(THAT[p].format(value=_shown(p, v)) for p, v in zip(props, values))
    names = ", ".join(pretty(s) for s in L["species"][:-1]) + " and " + pretty(L["species"][-1])
    stem = f"Among {names}, the total number of species that {phrase} is\nGive the answer as an integer."
    answer = sum(L["truth"])
    trace = [{"tx": [], "src": s, "dst": " and ".join(props),
              "formula": f"{' and '.join(props)} computed by code (core/engine/inorganic/properties.py)",
              "inputs": {"species": s, "counted when": dict(zip(props, values))},
              "outputs": {"computed value": dict(zip(props, v)), "counted": t}}
             for s, v, t in zip(L["species"], L["computed"], L["truth"])]
    traps = [{"id": f"item{i + 1}", "desc": f"misjudges {pretty(s)}", "wrong_answer": answer + (-1 if t else 1)}
             for i, (s, t) in enumerate(zip(L["species"], L["truth"]))]
    if "usual_total" in L:
        traps.append({"id": "usual_rule", "wrong_answer": L["usual_total"],
                      "desc": "trusts the usual rule for " + ", ".join(pretty(s) for s in L["traps"])})
    res = ChainResult(answer=answer, unit="", kind="count", asks=stem, trace=trace, traps=traps, constants=[])
    res.tolerance = 0.001
    res.options = [pretty(s) for s in L["species"]]
    res.form = f"inorganic_species_list:{'+'.join(props)}"
    return stem, res
