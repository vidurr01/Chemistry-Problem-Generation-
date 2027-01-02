"""
inorg_asks.py: the things a linked question (inorg_linked.py) may ask at the end, and how code works each one out.

A road is one way through the steps: [(step, reaction, moles of the step's start per mole of the first start)]. The right road
gives the key; a trap's road, with its wrong reaction, gives the answer of a student who falls for it. A ref names a substance:
"start", "product_2" (the product of step 2, whatever it is on that road) or "KOH@1" (another substance of step 1).

ASKS: {kind: (group, refs wanted, text, function)}. Every function returns a number, or None when it does not apply on that road.
Only stored equations, molar masses and approved facts are used (the author, 2027-01-02: the key comes from stored chemistry only).
"""

from __future__ import annotations

import math
import functools
import re

from core.engine import chem
from core.engine.base import EngineError
from core.engine.inorganic import properties as P
from core.engine.inorganic import species as S

# HCl, HBr and HI are left out: in most of the steps they stay in the water
_molar_mass = functools.lru_cache(maxsize=None)(chem.molar_mass)        # asked for the same substances again and again (inorg_linked.workable)

GASES = {"H2", "O2", "N2", "NO", "NO2", "N2O", "CO", "CO2", "SO2", "Cl2", "NH3", "PH3", "H2S", "O3", "COCl2", "Xe",
         "CH4", "C2H2", "B2H6", "SiF4", "BF3"}
IN_SOLUTION_ONLY = {"H2SO3", "HNO2", "HClO", "HIO", "H2O"}       # not weighed
VM = 22.4                 # L/mol at 273 K and 1 atm, stated in the question
R_GAS = 0.082             # L atm/(K mol), stated in the question


class Road:
    """A road with the scale that the given amount fixes."""

    def __init__(self, steps, scale=1.0):
        self.steps, self.scale = steps, scale

    def find(self, ref):
        """(formula, moles for one mole of the first start) or (None, None)."""
        if ref == "start":
            return self.steps[0][0]["from"], 1.0
        if ref.startswith("product_"):
            i = int(ref[8:]) - 1
            if i >= len(self.steps):
                return None, None
            _, r, m = self.steps[i]
            return r["product"], m * r["out"][r["product"]]
        name, i = ref.rsplit("@", 1)
        if int(i) > len(self.steps):
            return None, None
        _, r, m = self.steps[int(i) - 1]
        n = r["in"].get(name, r["out"].get(name))
        return (name, m * n) if n else (None, None)

    def mol(self, ref):
        sid, n = self.find(ref)
        return n * self.scale if sid else None

    def mass(self, ref):
        sid, n = self.find(ref)
        return n * self.scale * _molar_mass(sid) if sid else None

    def fact(self, ref, key, right):
        sid, _ = self.find(ref)
        if not sid:
            return None
        return (S.askable if right else S.known)(sid).get(key)       # what is asked: approved facts only


_STATES = {"H2O2": {"O": -1}, "Na2O2": {"O": -1}, "BaO2": {"O": -1}, "O2F2": {"O": 1}, "OF2": {"O": 2}, "S2Cl2": {"S": 1},
           "NaH": {"H": -1}, "CaH2": {"H": -1}, "LiAlH4": {"H": -1}, "NaBH4": {"H": -1}, "B2H6": {"H": -1}, "K2S2O8": {"S": 6, "O": -1.75}, "H2S2O8": {"S": 6, "O": -1.75}}


_ANIONS = {"SO4": -2, "NO3": -1, "CO3": -2, "PO4": -3, "SO3": -2, "NO2": -1, "ClO3": -1, "C2O4": -2, "SCN": -1, "CrO4": -2}


def _metal_salt(counts, body):
    """(metal, anion, charge) of CuSO4 or Cu(NO3)2: a metal of variable charge with one common anion."""
    for anion, charge in _ANIONS.items():
        if re.fullmatch(r"[A-Z][a-z]?\d?\(?" + anion + r"(?:\)\d)?", body) and P.is_transition(re.match(r"[A-Z][a-z]?", body)[0]) \
                or body in (f"Pb{anion}", f"Pb({anion})2", f"Sn{anion}"):
            return re.match(r"[A-Z][a-z]?", body)[0], anion, charge
    return None


@functools.lru_cache(maxsize=None)
def _ox(sid, el) -> float:
    """The oxidation state of an element in a species by the usual rules; EngineError when they do not settle it."""
    sid = {"SCl2O": "SOCl2"}.get(sid, sid)
    body, q = S.to_formula_charge(sid)
    counts = dict(chem.parse_formula(body)[0])
    if len(counts) == 1:
        return q / counts[el]
    if "[" in body:
        raise EngineError(f"{sid}: a complex, not settled by these rules")
    known = dict(_STATES.get(sid, {}))
    for x in counts:
        if x not in known and x in ("F", "H", "O") or P.group_of(x) in (1, 2) and x != "H" or x == "Al":
            known.setdefault(x, {"F": -1, "H": 1, "O": -2, "Al": 3}.get(x, P.group_of(x)))
    halogens = [x for x in ("Cl", "Br", "I") if x in counts and x not in known]
    others = [x for x in counts if x not in known and x not in halogens]
    if halogens and (others or len(halogens) > 1):       # a halide: the most electronegative halogen is -1 (oxo salts below)
        if "O" not in counts or others:
            known.update({x: -1 for x in (halogens if others else halogens[:1])})
    left = [x for x in counts if x not in known]
    if len(left) == 1:
        known[left[0]] = (q - sum(known[x] * counts[x] for x in known)) / counts[left[0]]
    elif left:                                           # CuSO4, NH4NO3: the anion keeps its own states
        parts = (S._salt_parts(body) or _metal_salt(counts, body)) if q == 0 else None
        if not parts:
            raise EngineError(f"{sid}: {' and '.join(left)} are not settled by these rules")
        cat, anion, charge = parts
        inside = chem.parse_formula(anion)[0]
        ion = f"{anion}{abs(charge) if abs(charge) > 1 else ''}-"
        if el in inside and el in chem.parse_formula(cat)[0]:
            raise EngineError(f"{sid}: {el} has two states")
        if el in inside:
            return _ox(ion, el)
        rest = {x: _ox(ion, x) for x in inside}
        units = min(counts[x] // inside[x] for x in inside)
        return (q - units * sum(rest[x] * inside[x] for x in inside)) / counts[el] if cat != "NH4" else {"N": -3, "H": 1}[el]
    if known[el] > P.group_of(el) % 10 + (10 if P.group_of(el) in (10, 20) else 0) and P.group_of(el) not in (8, 9, 11, 18):
        raise EngineError(f"{sid}: {el} cannot be {known[el]:+g}: a peroxide the rules do not settle")      # CrO5
    return known[el]


def electrons(reaction) -> float | None:
    """Moles of electrons that pass for one mole of the step's start: each element's atoms, sorted by oxidation state before and
    after, so that disproportionation counts once. None when the rules give no state, or when the electrons lost are not the
    electrons gained: then a state is wrong."""
    if reaction.get("partial"):
        return None
    lost = gained = 0.0
    try:
        sides = []
        for side in ("in", "out"):
            atoms = {}
            for sid, n in reaction[side].items():
                for el, k in chem.parse_formula(S.to_formula_charge(sid)[0])[0].items():
                    atoms.setdefault(el, []).append([_ox(sid, el), n * k])
            sides.append({el: sorted(v) for el, v in atoms.items()})
    except (EngineError, ValueError, KeyError, ZeroDivisionError):
        return None
    for el, a in sides[0].items():
        b = sides[1].get(el, [])
        while a and b:
            n, change = min(a[0][1], b[0][1]), b[0][0] - a[0][0]
            lost, gained = lost + max(0.0, change) * n, gained + max(0.0, -change) * n
            for side in (a, b):
                side[0][1] -= n
                if side[0][1] < 1e-9:
                    side.pop(0)
    return lost if abs(lost - gained) < 1e-6 else None


def _el(road, ref):
    """The element a product is named for: the one that comes from the step's start, O and H last."""
    sid, _ = road.find(ref)
    i = int(ref[8:]) - 1 if ref.startswith("product_") else 0
    a = chem.parse_formula(S.to_formula_charge(road.steps[i][0]["from"])[0])[0]
    b = chem.parse_formula(S.to_formula_charge(sid)[0])[0]
    both = [x for x in b if x in a and x not in ("O", "H", "K", "Na")] or [x for x in b if x not in ("O", "H")]
    return both[0] if both else None


def _step(road, ref):
    return road.steps[int(ref[8:]) - 1][1] if int(ref[8:]) <= len(road.steps) else None


def _pair(get, combine):
    def g(road, refs, p, right):
        a, b = get(road, refs[0]), get(road, refs[1])
        return None if a is None or b is None or (combine == "/" and not b) else a / b if combine == "/" else a + b if combine == "+" else abs(a - b)
    return g


def _scaled(get, factor):
    def g(road, refs, p, right):
        v = get(road, refs[0])
        return None if v is None else v * factor(p)
    return g


def _fact(key):
    return lambda road, refs, p, right: road.fact(refs[0], key, right)


def _first_fact(*keys):
    return lambda road, refs, p, right: next((v for k in keys if (v := road.fact(refs[0], k, right)) is not None), None)


def _oxidation(road, refs, p, right):
    el = _el(Road(road.steps), refs[0])
    return road.fact(refs[0], f"oxidation_state:{el}", right) if el else None


def _gas(road):
    total = 0.0
    for i, (_, r, m) in enumerate(road.steps):
        if r.get("partial"):
            return None
        nxt = road.steps[i + 1][0]["from"] if i + 1 < len(road.steps) else None
        total += sum(m * n for sid, n in r["out"].items() if sid in GASES and sid != nxt)
    return total * road.scale or None


def _per_formula(f):
    def g(road, refs, p, right):
        sid, _ = road.find(refs[0])
        return None if not sid else f(road, sid, refs[0])
    return g


def _percent(road, sid, ref):
    el = _el(Road(road.steps), ref)
    return 100 * chem.parse_formula(S.to_formula_charge(sid)[0])[0][el] * chem.ATOMIC_MASS[el] / _molar_mass(sid) if el else None


def _electron_moles(road, refs, p, right):
    i = int(refs[0][8:]) - 1
    e = electrons(road.steps[i][1])
    return e * road.steps[i][2] * road.scale if e else None


def _same_element(road) -> bool:
    """The first start and the last product share an element other than O and H: only then does a loss in mass mean anything."""
    a, b = (chem.parse_formula(S.to_formula_charge(x)[0])[0] for x in (road.find("start")[0], road.find(f"product_{len(road.steps)}")[0]))
    return bool(set(a) & set(b) - {"O", "H"})


def _vsepr(key):
    def f(road, sid, ref):
        if not {"shape", "central_shape"} & set(S.askable(sid)):
            return None
        try:
            oxo = S._oxo_text(*S.to_formula_charge(sid))           # H2SO3: the H stands on O, not on S
            return (P.vsepr(oxo[0], central=oxo[1]) if oxo else P.vsepr(sid)).get(key)
        except (EngineError, ValueError):
            return None
    return f


mol, mass = Road.mol, Road.mass
_atoms = _per_formula(lambda road, sid, ref: float(sum(chem.parse_formula(S.to_formula_charge(sid)[0])[0].values())))
_avogadro = 6.022

# kind: (group, what the refs must be, text, function(road, refs, number, right)). {0}, {1}: the substances; {p}: the number given
ASKS = {
    # amounts of one substance
    "mass": ("basic", ("neutral",), "the mass (in g) of {0}", _scaled(mass, lambda p: 1)),
    "moles": ("basic", ("any",), "the number of moles of {0}", _scaled(mol, lambda p: 1)),
    "millimoles": ("basic", ("any",), "the number of millimoles of {0}", _scaled(mol, lambda p: 1000)),
    "molecules": ("count", ("neutral",), "the value of x, if x × 10²² formula units of {0} are involved", _scaled(mol, lambda p: 10 * _avogadro * 10)),
    "atoms": ("count", ("product",), "the value of x, if {0} formed contains x × 10²² atoms in all",
              lambda road, refs, p, right: (road.mol(refs[0]) or 0) * (_atoms(road, refs, None, right) or 0) * 10 * _avogadro * 10 or None),
    # gases
    "gas_volume": ("gas", ("gas",), "the volume (in L) of {0} at 273 K and 1 atm (molar volume 22.4 L)", _scaled(mol, lambda p: VM)),
    "gas_volume_at": ("gas", ("gas",), "the volume (in L) of {0} at 300 K and {p} atm (R = 0.082 L atm K⁻¹ mol⁻¹)", _scaled(mol, lambda p: R_GAS * 300 / p)),
    "gas_pressure": ("gas", ("gas",), "the pressure (in atm) of {0} collected in a {p} L vessel at 300 K (R = 0.082 L atm K⁻¹ mol⁻¹)", _scaled(mol, lambda p: R_GAS * 300 / p)),
    "gas_total_moles": ("gas", ("step",), "the total number of moles of gas given off in the whole sequence", lambda road, refs, p, right: _gas(road)),
    "gas_total_volume": ("gas", ("step",), "the total volume (in L) of the gases given off in the whole sequence at 273 K and 1 atm (molar volume 22.4 L)",
                         lambda road, refs, p, right: (_gas(road) or 0) * VM or None),
    # solutions
    "solution_volume": ("solution", ("solution",), "the volume (in mL) of {p} M {0} solution that reacts", _scaled(mol, lambda p: 1000 / p)),
    "solution_molarity": ("solution", ("solution",), "the molarity of the {0} solution, if {p} mL of it react", _scaled(mol, lambda p: 1000 / p)),
    "product_molarity": ("solution", ("soluble",), "the molarity of {0} when the final solution is made up to {p} mL", _scaled(mol, lambda p: 1000 / p)),
    "aliquot": ("solution", ("solution",), "the volume (in mL) of {p} M {0} solution that reacts with one tenth of the solution", _scaled(mol, lambda p: 100 / p)),
    # two substances
    "mass_sum": ("two", ("neutral", "neutral"), "the combined mass (in g) of {0} and {1}", _pair(mass, "+")),
    "mass_difference": ("two", ("neutral", "neutral"), "the difference (in g) between the masses of {0} and {1}", _pair(mass, "-")),
    "mass_ratio": ("two", ("neutral", "neutral"), "the mass (in kg) of {0} for each kg of {1}", _pair(mass, "/")),
    "mole_sum": ("two", ("any", "any"), "the value of x + y, if x moles of {0} and y moles of {1} are involved", _pair(mol, "+")),
    "mole_ratio": ("two", ("any", "any"), "the ratio of the number of moles of {0} to that of {1}", _pair(mol, "/")),
    "mole_difference": ("two", ("any", "any"), "the value of |x − y|, if x moles of {0} and y moles of {1} are involved", _pair(mol, "-")),
    # samples and yields
    "purity": ("sample", ("start",), "the percentage purity of a {p} g sample of {0} (the impurity does not react)", lambda road, refs, p, right: 100 * road.mass("start") / p),
    "impurity_mass": ("sample", ("start",), "the mass (in g) of inert impurity in a {p} g sample of {0}", lambda road, refs, p, right: p - road.mass("start")),
    "yield_mass": ("sample", ("last+neutral",), "the mass (in g) of {0}, if every step has a yield of {p} %", lambda road, refs, p, right: road.mass(refs[0]) * (p / 100) ** len(road.steps)),
    "last_step_yield": ("sample", ("last+neutral",), "the percentage yield of the last step, if only {p} g of {0} is isolated and the other steps are complete", lambda road, refs, p, right: 100 * p / road.mass(refs[0])),
    "excess_left": ("sample", ("reagent+neutral",), "the mass (in g) of {0} left over, if {p} g of it is taken", lambda road, refs, p, right: None if road.mass(refs[0]) is None else p - road.mass(refs[0])),
    "percent_excess": ("sample", ("reagent+neutral",), "the percentage of {0} that remains unused, if {p} g of it is taken", lambda road, refs, p, right: None if road.mass(refs[0]) is None else 100 * (1 - road.mass(refs[0]) / p)),
    "total_mass_lost": ("sample", ("start", "last+neutral"), "the decrease in mass (in g) from {0} to {1}",
                        lambda road, refs, p, right: None if (d := road.mass(refs[0]) - road.mass(refs[1])) <= 0 or not _same_element(road) else d),
    "percent_mass_change": ("sample", ("start", "last+neutral"), "the percentage loss in mass from {0} to {1}",
                            lambda road, refs, p, right: None if (d := 1 - road.mass(refs[1]) / road.mass(refs[0])) <= 0 or not _same_element(road) else 100 * d),
    # electrons and equations
    "electrons": ("redox", ("step",), "the number of moles of electrons transferred in step {s}", _electron_moles),
    "electrons_per_mole": ("redox", ("step",), "the number of moles of electrons transferred in step {s} for one mole of its starting substance",
                           lambda road, refs, p, right: electrons(_step(road, refs[0])) or None),
    "electrons_plus_moles": ("redox", ("step", "any"), "the value of x + y, if x moles of electrons are transferred in step {s} and y is the number of moles of {1}",
                             lambda road, refs, p, right: None if (e := _electron_moles(road, refs, p, right)) is None or road.mol(refs[1]) is None else e + road.mol(refs[1])),
    "mole_of_start_ratio": ("redox", ("reagent",), "the number of moles of {0} needed for each mole of {start} taken",
                            lambda road, refs, p, right: road.find(refs[0])[1]),
    # the hidden substance itself
    "oxidation_state": ("basic", ("trapped",), "the oxidation state of {e} in {0}", _oxidation),
    "oxidation_plus_moles": ("property", ("trapped", "any"), "the value of x + y, if x is the oxidation state of {e} in {0} and y the number of moles of {1}",
                             lambda road, refs, p, right: None if (o := _oxidation(road, refs, p, right)) is None or road.mol(refs[1]) is None else o + road.mol(refs[1])),
    "unpaired": ("property", ("trapped",), "the number of unpaired electrons on the metal ion in {0}", _first_fact("complex_unpaired", "metal_ion_unpaired")),
    "moment": ("property", ("trapped",), "the spin-only magnetic moment (in BM) of {0}", _first_fact("complex_spin_only_moment", "metal_ion_spin_only_moment")),
    "d_electrons": ("property", ("trapped",), "the number of d electrons of the metal ion in {0}", _first_fact("complex_d_electrons", "metal_ion_d_electrons")),
    "basicity": ("property", ("trapped",), "the basicity of {0}", _fact("basicity")),
    "lone_pairs": ("property", ("trapped",), "the number of lone pairs on the central atom of {0}", _per_formula(_vsepr("lone_pairs"))),
    "molar_mass": ("basic", ("trapped",), "the molar mass (in g mol⁻¹) of {0}", _per_formula(lambda road, sid, ref: _molar_mass(sid))),
    "mass_percent": ("property", ("trapped",), "the percentage by mass of {e} in {0}", _per_formula(_percent)),
}
# the number a kind needs ({p}), from which code picks one that makes sense
NUMBERS = {"gas_volume_at": (0.5, 0.82, 2, 4), "gas_pressure": (2, 4, 5, 8.2), "solution_volume": (0.05, 0.1, 0.2, 0.25, 0.5), "aliquot": (0.01, 0.02, 0.05, 0.1),
           "solution_molarity": (20, 25, 40, 50, 100), "product_molarity": (100, 250, 500), "yield_mass": (50, 60, 75, 80, 90),
           "purity": (1.1, 1.25, 1.6, 2), "impurity_mass": (1.1, 1.25, 1.6, 2), "last_step_yield": (0.5, 0.6, 0.75, 0.8),
           "excess_left": (1.25, 1.5, 2, 2.5), "percent_excess": (1.25, 1.6, 2, 2.5)}
RELATIVE = {"purity": "start", "impurity_mass": "start", "last_step_yield": 0, "excess_left": 0, "percent_excess": 0}    # {p} = factor x the true mass
WHOLE = {"unpaired", "d_electrons", "basicity", "lone_pairs", "oxidation_state"}
NO_MASS = {"moles", "millimoles", "molecules", "atoms", "mole_sum", "mole_ratio", "mole_difference", "mole_of_start_ratio", "electrons",
           "electrons_per_mole", "electrons_plus_moles", "oxidation_state", "oxidation_plus_moles", "unpaired", "moment", "d_electrons",
           "basicity", "lone_pairs", "gas_volume", "gas_volume_at", "gas_pressure", "gas_total_moles", "gas_total_volume", "solution_volume",
           "solution_molarity", "product_molarity", "aliquot"}
# answers that do not depend on how much is taken: no amount is given
NO_AMOUNT = {"percent_mass_change", "mass_ratio", "mole_ratio", "electrons_per_mole", "mole_of_start_ratio", "oxidation_state", "unpaired", "moment", "d_electrons",
             "basicity", "lone_pairs", "molar_mass", "mass_percent"}
SOLUTE = {"HCl", "HNO3", "H2SO4", "NaOH", "KOH", "H2C2O4", "H2O2", "KI", "KBr", "NaCl", "KCl", "Na2S2O3", "KMnO4", "K2Cr2O7", "FeSO4", "CuSO4",
          "BaCl2", "AgNO3", "Na2CO3", "K2S2O8", "NaClO", "KIO3", "FeCl3", "FeCl2", "NiCl2", "ZnSO4", "Pb(NO3)2", "Cu(NO3)2", "NH4Cl", "K2CrO4",
          "KSCN", "KCN", "NaCN", "Na2SO3", "Na3PO4", "Na2HPO3", "NaH2PO2", "H3PO4", "H3PO3", "KClO3", "NaClO3", "MnSO4", "AlCl3", "Na2SO4",
          "Na2S4O6", "SnCl2", "HgCl2", "MgCl2", "CaCl2", "NaNO2", "Na2S", "K4[Fe(CN)6]", "K3[Fe(CN)6]", "K2SO4", "KNO3", "NaNO3", "HBr", "HI"}


def refs(road: Road) -> dict:
    """{ref: (species, roles, first step used, last step used)} of everything on the right road."""
    steps, out = road.steps, {}

    def roles(sid, *more):
        neutral = not S.to_formula_charge(sid)[1] and sid not in IN_SOLUTION_ONLY
        return {"any", *more, *(["neutral"] if neutral else []), *(["gas"] if sid in GASES else []), *(["soluble"] if sid in SOLUTE else [])}
    out["start"] = (steps[0][0]["from"], roles(steps[0][0]["from"], "start"), 0, 0)
    for i, (s, r, _) in enumerate(steps, 1):
        more = ["product"] + (["last"] if i == len(steps) else []) + (["trapped"] if "wrong" in s and s["wrong"]["to"] != s["to"] else [])
        out[f"product_{i}"] = (r["product"], roles(r["product"], *more), i, i)
        hard = re.search(r"conc|hot|heat|burn|fus|molten|°C|solid|boil", s["op"] + str(s.get("right_text", "")), re.I)
        for side in ("in", "out"):
            for sid in r[side]:
                if sid in (s["from"], r["product"], "H2O") or side == "out" and sid in r["in"]:
                    continue
                more = [] if side == "out" else ["reagent"] + (["solution"] if sid in SOLUTE and not hard else [])
                out.setdefault(f"{sid}@{i}", (sid, roles(sid, *more) - ({"soluble"}), i - 1, i))
    places = [sid for sid, *_ in out.values()]                 # "the mass of HCl" of two steps is unclear: only the product stays
    return {ref: x for ref, x in out.items() if "@" not in ref or places.count(x[0]) == 1}


def label(road, ref, show=lambda sid: sid) -> str:
    """How a text names a substance: with its step when the same one also occurs elsewhere."""
    sid = road.find(ref)[0]
    n = sum(sid in r[side] and not (side == "in" and i and sid == s["from"]) for i, (s, r, _) in enumerate(road.steps) for side in ("in", "out"))
    return show(sid) + (f" formed in step {ref[8:]}" if n > 1 and ref.startswith("product_") else "")


def value(steps, ask: dict, right=True) -> float | None:
    """The answer on a road. ask: {"kind", "refs", "p", "given": {"ref", "form", "amount"} or None}."""
    road, g = Road(steps), ask.get("given")
    try:
        if g:
            one = road.mol(g["ref"])
            if not one:
                return None
            if g["form"] == "mass":
                one = road.mass(g["ref"])
            road.scale = (g["amount"] / VM if g["form"] == "gas" else g["amount"] * g["mL"] / 1000 if g["form"] == "solution" else g["amount"]) / one
        v = ASKS[ask["kind"]][3](road, ask["refs"], ask.get("p"), right)
    except (EngineError, ValueError, KeyError, ZeroDivisionError, TypeError, IndexError):
        return None
    if v is None or not math.isfinite(v):
        return None
    v = float(v)
    if ASKS[ask["kind"]][0] == "sample" and not (0 < v < 100 if ask["kind"] in ("purity", "last_step_yield", "percent_excess") else v > 0):
        return None                                    # a student who gets 120 % sees the mistake
    return v


def _sig(x):
    return float(f"{x:.3g}")


def given_choices(road: Road, table: dict, moles: float, rng) -> list:
    """Amounts the question may tell, each of a substance that can be weighed or measured."""
    out = []
    for ref, (sid, roles, *_r) in table.items():
        if "neutral" not in roles or not ("start" in roles or "product" in roles or "reagent" in roles):
            continue
        n = road.mol(ref) * moles
        out.append({"ref": ref, "form": "mass", "amount": _sig(n * _molar_mass(sid))})
        out.append({"ref": ref, "form": "moles", "amount": _sig(n)})
        if "gas" in roles:
            out.append({"ref": ref, "form": "gas", "amount": _sig(n * VM)})
        if "solution" in roles:
            mL = rng.choice((50, 100, 200, 250))
            out.append({"ref": ref, "form": "solution", "amount": _sig(n * 1000 / mL), "mL": mL})
    return out


def given_text(g, name) -> str:
    a = f"{g['amount']:g}"
    return {"mass": f"{a} g of {name}", "moles": f"{a} mol of {name}", "gas": f"{a} L of {name} at 273 K and 1 atm (molar volume 22.4 L)",
            "solution": f"{g.get('mL')} mL of {a} M {name} solution"}[g["form"]]


def ask_text(ask, steps, show=lambda sid: sid) -> str:
    """What is asked, in words. show() gives the letter of a hidden substance."""
    road, kind = Road(steps), ask["kind"]
    names = [label(road, x, show) for x in ask["refs"]]
    return ASKS[kind][2].format(*names, *[""] * 2, p=f"{ask['p']:g}" if ask.get("p") else "", s=ask["refs"][0][8:],
                                start=show(steps[0][0]["from"]), e=_el(road, ask["refs"][0]) if "{e}" in ASKS[kind][2] else "")
