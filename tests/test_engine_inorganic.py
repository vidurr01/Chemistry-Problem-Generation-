"""The inorganic property functions (core/engine/inorganic/properties.py) against the concept book's own facts
(knowledge/graph_unmapped_inorg.json) and standard JEE results. Run: python -m unittest tests.test_engine_inorganic"""

import json
import os
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.engine.base import EngineError                       # noqa: E402
from core.engine.inorganic import properties as P              # noqa: E402


class Vsepr(unittest.TestCase):
    CASES = [  # species, shape, hybridisation, polar (None: depends on the arrangement)
        ("BeCl2", "linear", "sp", False), ("BF3", "trigonal planar", "sp2", False),
        ("CH4", "tetrahedral", "sp3", False), ("NH3", "trigonal pyramidal", "sp3", True),
        ("H2O", "bent", "sp3", True), ("PCl5", "trigonal bipyramidal", "sp3d", False),
        ("SF6", "octahedral", "sp3d2", False), ("SF4", "see-saw", "sp3d", True), ("ClF3", "T-shaped", "sp3d", True),
        ("XeF2", "linear", "sp3d", False), ("XeF4", "square planar", "sp3d2", False),
        ("XeF6", "distorted octahedral", "sp3d3", True), ("IF7", "pentagonal bipyramidal", "sp3d3", False),
        ("BrF5", "square pyramidal", "sp3d2", True), ("I3-", "linear", "sp3d", False),
        ("ICl4-", "square planar", "sp3d2", False), ("NH4+", "tetrahedral", "sp3", False),
        ("H3O+", "trigonal pyramidal", "sp3", True), ("CO2", "linear", "sp", False), ("SO2", "bent", "sp2", True),
        ("SO3", "trigonal planar", "sp2", False), ("SO4^2-", "tetrahedral", "sp3", False),
        ("NO3-", "trigonal planar", "sp2", False), ("NO2+", "linear", "sp", False), ("NO2-", "bent", "sp2", True),
        ("O3", "bent", "sp2", True), ("ClO4-", "tetrahedral", "sp3", False), ("XeO3", "trigonal pyramidal", "sp3", True),
        ("XeOF4", "square pyramidal", "sp3d2", True), ("N3-", "linear", "sp", False), ("SnCl2", "bent", "sp2", True),
    ]

    def test_shapes(self):
        for sp, shape, hyb, polar in self.CASES:
            v = P.vsepr(sp)
            self.assertEqual((v["shape"], v["hybridisation"], v["polar"]), (shape, hyb, polar), sp)

    def test_odd_electron_and_mixed_ligands(self):
        self.assertEqual(P.vsepr("NO2")["shape"], "bent")              # one unpaired electron on N
        self.assertEqual(P.vsepr("ClO2")["shape"], "bent")
        self.assertIsNone(P.vsepr("PCl3F2", central="P")["polar"])     # depends on axial or equatorial F
        self.assertTrue(P.vsepr("SOCl2", central="S")["polar"])         # pyramidal: polar whatever the ligands

    def test_ionic_solids_are_refused(self):
        for sp in ("CaF2", "TiO2", "NaCl"):                              # fluorite, rutile: not molecules
            with self.assertRaises(EngineError):
                P.vsepr(sp)


class MO(unittest.TestCase):
    def test_book_diatomics(self):
        cases = [("H2", 1, 0), ("Li2", 1, 0), ("B2", 1, 2), ("C2", 2, 0), ("N2", 3, 0), ("O2", 2, 2), ("F2", 1, 0),
                 ("He2", 0, 0), ("Be2", 0, 0), ("Ne2", 0, 0)]
        for sp, bo, unp in cases:
            m = P.mo_diatomic(sp)
            self.assertEqual((m["bond_order"], m["unpaired"]), (bo, unp), sp)
        self.assertFalse(P.mo_diatomic("He2")["exists"])
        self.assertEqual(P.mo_diatomic("O2")["magnetism"], "paramagnetic")

    def test_ions_and_heteronuclear(self):
        cases = [("O2+", 2.5, 1), ("O2-", 1.5, 1), ("O2^2-", 1.0, 0), ("N2+", 2.5, 1), ("N2-", 2.5, 1),
                 ("H2+", 0.5, 1), ("He2+", 0.5, 1), ("CO", 3.0, 0), ("NO", 2.5, 1), ("NO+", 3.0, 0), ("CN-", 3.0, 0),
                 ("C2^2-", 3.0, 0)]
        for sp, bo, unp in cases:
            m = P.mo_diatomic(sp)
            self.assertEqual((m["bond_order"], m["unpaired"]), (bo, unp), sp)


class Complexes(unittest.TestCase):
    CASES = [  # entity, oxidation state, d, unpaired, geometry, hybridisation
        ("[Fe(CN)6]4-", 2, 6, 0, "octahedral", "d2sp3"), ("[Fe(CN)6]3-", 3, 5, 1, "octahedral", "d2sp3"),
        ("[FeF6]3-", 3, 5, 5, "octahedral", "sp3d2"), ("[Fe(H2O)6]2+", 2, 6, 4, "octahedral", "sp3d2"),
        ("[CoF6]3-", 3, 6, 4, "octahedral", "sp3d2"), ("[Co(NH3)6]3+", 3, 6, 0, "octahedral", "d2sp3"),
        ("[Co(H2O)6]3+", 3, 6, 0, "octahedral", "d2sp3"), ("[Cr(NH3)6]3+", 3, 3, 3, "octahedral", "d2sp3"),
        ("[Mn(CN)6]4-", 2, 5, 1, "octahedral", "d2sp3"), ("[MnCl4]2-", 2, 5, 5, "tetrahedral", "sp3"),
        ("[Ni(CO)4]", 0, 10, 0, "tetrahedral", "sp3"), ("[NiCl4]2-", 2, 8, 2, "tetrahedral", "sp3"),
        ("[Ni(CN)4]2-", 2, 8, 0, "square planar", "dsp2"), ("[PtCl4]2-", 2, 8, 0, "square planar", "dsp2"),
        ("[CuCl4]2-", 2, 9, 1, "tetrahedral", "sp3"), ("[Ni(NH3)6]2+", 2, 8, 2, "octahedral", "sp3d2"),
        ("[Co(en)3]3+", 3, 6, 0, "octahedral", "d2sp3"), ("[Fe(C2O4)3]3-", 3, 5, 5, "octahedral", "sp3d2"),
        ("[Ti(H2O)6]3+", 3, 1, 1, "octahedral", "d2sp3"), ("[Zn(NH3)4]2+", 2, 10, 0, "tetrahedral", "sp3"),
        ("[NiF6]2-", 4, 6, 0, "octahedral", "d2sp3"),        # low spin though F- is weak: Ni is +4
    ]

    def test_complexes(self):
        for ent, ox, d, unp, geo, hyb in self.CASES:
            c = P.complex_info(ent)
            self.assertEqual((c["oxidation_state"], c["d_electrons"], c["unpaired"], c["geometry"], c["hybridisation"]),
                             (ox, d, unp, geo, hyb), ent)

    def test_no_inner_orbital_for_d8_to_d10(self):
        """Strong field cannot make d8-d10 octahedral inner orbital: no two empty 3d."""
        for ent in ("[Ni(en)3]2+", "[Zn(en)3]2+"):
            self.assertEqual(P.complex_info(ent)["hybridisation"], "sp3d2", ent)
        self.assertEqual(P.complex_info("[Co(CN)6]4-")["hybridisation"], "d2sp3")

    def test_moment_and_cfse(self):
        self.assertEqual(P.complex_info("[FeF6]3-")["spin_only_moment_BM"], 5.92)
        self.assertEqual(P.complex_info("[Fe(CN)6]4-")["cfse"], "-2.4 Δo")
        self.assertEqual(P.complex_info("[Ti(H2O)6]3+")["cfse"], "-0.4 Δo")
        self.assertEqual(P.complex_info("[FeF6]3-")["cfse"], "+0.0 Δo")

    def test_refuses_what_it_cannot_read(self):
        with self.assertRaises(EngineError):
            P.complex_info("[Fe(xyz)6]3-")
        with self.assertRaises(EngineError):
            P.complex_info("[Na(H2O)6]+")


class ReactionGraph(unittest.TestCase):
    def test_no_reaction_starts_from_its_product(self):
        """Fe + H2SO4 was stored as FeSO4·7H2O -> H2SO4: the product must never be one of the reagents."""
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        with open(os.path.join(root, "knowledge", "reaction_graph_inorg.json"), encoding="utf-8") as f:
            edges = json.load(f)["edges"]
        plain = str.maketrans("₀₁₂₃₄₅₆₇₈₉", "0123456789")
        self.assertEqual([e["id"] for e in edges if e["to"] in [r.translate(plain) for r in e["reagents"]]], [])
        pairs = {(e["from"], e["to"]) for e in edges}
        self.assertTrue({("Fe", "FeSO4"), ("Cu", "CuSO4")} <= pairs)


class Isomers(unittest.TestCase):
    def test_octahedral(self):
        cases = [  # ligands, geometric, stereo
            (["a"] * 4 + ["b"] * 2, 2, 2), (["a"] * 3 + ["b"] * 3, 2, 2), (["a", "a", "b", "b", "c", "c"], 5, 6),
            (["AA"] * 3, 1, 2), (["AA", "AA", "b", "b"], 2, 3), (["a", "a", "b", "b", "c", "d"], 6, 8),
            (["a", "b", "c", "d", "e", "f"], 15, 30), (["AA", "b", "b", "c", "c"], 3, 4), (["a"] * 6, 1, 1),
        ]
        for lig, geo, stereo in cases:
            r = P.count_isomers("octahedral", lig)
            self.assertEqual((r["geometric"], r["stereo"]), (geo, stereo), lig)

    def test_square_planar_and_tetrahedral(self):
        self.assertEqual(P.count_isomers("square planar", ["a", "a", "b", "b"])["geometric"], 2)
        self.assertEqual(P.count_isomers("square planar", ["a", "b", "c", "d"])["geometric"], 3)
        self.assertEqual(P.count_isomers("square planar", ["a", "b", "c", "d"])["stereo"], 3)    # planar: no enantiomers
        self.assertEqual(P.count_isomers("tetrahedral", ["a", "b", "c", "d"])["stereo"], 2)


class OxidationState(unittest.TestCase):
    def test_states(self):
        from fractions import Fraction as F
        cases = [("K2Cr2O7", "Cr", {}, 6), ("KMnO4", "Mn", {}, 7), ("Fe3O4", "Fe", {}, F(8, 3)),
                 ("Cr2O7^2-", "Cr", {}, 6), ("S4O6^2-", "S", {}, F(5, 2)), ("Na2O2", "O", {}, -1),
                 ("H2O2", "O", {}, -1), ("NaH", "H", {}, -1), ("XeF6", "Xe", {}, 6), ("H2SO5", "S", {"peroxide": False}, 8)]
        for f, e, kw, want in cases[:-1]:
            self.assertEqual(P.oxidation_state(f, e, **kw), want, f)


class SpeciesWider(unittest.TestCase):
    """Oxoacids, salts' ions and 3d metal ions (core/engine/inorganic/species.py), against standard JEE answers."""

    def a(self, sid):
        from core.engine.inorganic import species as S
        return S.known(sid)                            # what code computes; askable() also needs approval

    def test_oxoacids(self):
        for sid, shape, hyb, basic in (("H2SO4", "tetrahedral", "sp3", 2), ("H3PO4", "tetrahedral", "sp3", 3),
                                       ("H3PO3", "tetrahedral", "sp3", 2), ("H3PO2", "tetrahedral", "sp3", 1),
                                       ("HNO3", "trigonal planar", "sp2", 1), ("HNO2", "bent", "sp2", 1),
                                       ("H3BO3", "trigonal planar", "sp2", 1), ("H2SO3", "trigonal pyramidal", "sp3", 2),
                                       ("HClO4", "tetrahedral", "sp3", 1), ("H2CO3", "trigonal planar", "sp2", 2)):
            a = self.a(sid)
            self.assertEqual((a.get("central_shape"), a.get("central_hybridisation"), a.get("basicity")),
                             (shape, hyb, basic), sid)
            self.assertNotIn("shape", a, sid)          # plain VSEPR would put the H on the central atom

    def test_not_oxoacids(self):
        for sid in ("H2SO5", "HCOOH", "H2S2O7"):
            self.assertNotIn("basicity", self.a(sid), sid)

    def test_nothing_is_asked_unless_approved(self):
        """Closed by default (2027-01-01): a fact is askable only if knowledge/inorg_approved_facts.json approves it
        with the value code computes now."""
        from core.engine.inorganic import species as S
        self.assertEqual(S.known("BBr3")["shape"], "trigonal planar")       # computable, in no approved record
        self.assertEqual(S.askable("BBr3"), {})
        self.assertEqual(S.askable("NH3")["shape"], "trigonal pyramidal")   # approved
        self.assertEqual(S.askable("KClO3")["anion_shape"], "trigonal pyramidal")     # approved as ClO3-'s shape
        rec = {"NH3": {"shape": {"value": "bent", "status": "approved"}}}   # approved with another value
        with mock.patch.object(S, "APPROVED", rec):
            self.assertEqual(S.askable("NH3"), {})
        for status in ("pending", "rejected"):
            with mock.patch.object(S, "APPROVED", {"NH3": {"shape": {"value": "trigonal pyramidal", "status": status}}}):
                self.assertEqual(S.askable("NH3"), {})
        with mock.patch.object(S, "APPROVED", {}):                          # no file: nothing, never everything
            self.assertEqual(S.askable("NH3"), {})

    def test_facts_file_is_complete_and_matches_the_code(self):
        """Every fact code computes has a record, and a changed value would be caught (tools/inorg_facts.py sync)."""
        import copy
        from core.engine.inorganic import species as S
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools"))
        import inorg_facts
        facts = copy.deepcopy(S.APPROVED)
        self.assertEqual(inorg_facts.sync(facts), ([], []))
        facts["NH3"]["shape"]["value"] = "bent"
        self.assertEqual(inorg_facts.sync(facts), ([], [("NH3", "shape")]))
        self.assertEqual(facts["NH3"]["shape"]["status"], "pending")

    def test_errors_found_while_sorting_stay_rejected(self):
        from core.engine.inorganic import species as S
        for sid, k in (("N2O", "polarity"), ("HF", "mo_unpaired"), ("SiO32-", "central_shape"), ("NH4", "shape")):
            self.assertNotIn(k, S.askable(sid), sid)

    def test_facts_no_question_may_ask(self):
        """One list for every question type (2027-01-01): most came from audits, live runs or review notes."""
        from core.engine.inorganic import species as S
        never = {"Al(OH)3": ("central_shape", "central_hybridisation", "basicity"),     # a solid, six O around Al
                 "SiO2": ("central_shape", "central_hybridisation"),                    # a network solid, not CO2
                 "H2S": ("hybridisation",), "PH3": ("hybridisation",),                  # Drago's rule
                 "SO2": ("basicity",), "CO2": ("basicity",),                            # oxides, not acids
                 "CuS": ("metal_ion_magnetism", "metal_ion_unpaired", "metal_ion_d_electrons"),
                 "PbCl2": ("shape", "hybridisation"), "XeF6": ("polarity",)}
        for sid, keys in never.items():
            for k in keys:
                self.assertNotIn(k, S.askable(sid), sid)
                self.assertIsNone(S.check_claim(sid, k, "x"))
        # what stays askable about the same species
        self.assertEqual(S.askable("Al(OH)3"), {"oxidation_state:Al": 3})
        self.assertEqual(S.askable("H2S")["shape"], "bent")
        self.assertEqual(S.askable("SO2")["central_shape"], "bent")
        cu = S.askable("[Cu(NH3)4]SO4")                     # JEE Advanced 2014 P1 Q34; the engine said tetrahedral before
        self.assertEqual((cu["complex_magnetism"], cu["complex_geometry"], cu["complex_hybridisation"]),
                         ("paramagnetic", "square planar", "dsp2"))
        self.assertEqual(S.askable("[Co(H2O)6]3+")["complex_magnetism"], "diamagnetic")   # NTA key, JEE Main 2024

    def test_salt_ions(self):
        self.assertEqual(self.a("KClO3")["anion_shape"], "trigonal pyramidal")
        self.assertEqual(self.a("CaSO4·2H2O")["anion_shape"], "tetrahedral")
        self.assertEqual(self.a("Ca(HCO3)2")["anion_shape"], "trigonal planar")
        self.assertEqual(self.a("NaNO2")["anion_shape"], "bent")
        self.assertEqual(self.a("HBF4")["anion_shape"], "tetrahedral")
        self.assertEqual(self.a("NH4NO3")["cation_shape"], "tetrahedral")

    def test_metal_ions(self):
        for sid, d, n in (("Fe2+", 6, 4), ("FeCl3", 5, 5), ("CuCl", 10, 0), ("CuSO4", 9, 1),
                          ("Cr2(SO4)3", 3, 3), ("K2MnO4", 1, 1), ("K2Cr2O7", 0, 0), ("KMnO4", 0, 0)):
            a = self.a(sid)
            self.assertEqual((a["metal_ion_d_electrons"], a["metal_ion_unpaired"]), (d, n), sid)
        self.assertAlmostEqual(self.a("FeCl3")["metal_ion_spin_only_moment"], 5.92)
        self.assertEqual(self.a("Zn2+")["metal_ion_magnetism"], "diamagnetic")
        self.assertNotIn("metal_ion_unpaired", self.a("Fe3O4"))       # averaged state: not computed

    def test_oxidation_states_never_impossible(self):
        # review 2026-11-25: the rules miss peroxides (CrO5 came out +10) and balancing a fixed cation gave KClO3 K +7
        for sid, el in (("CrO5", "Cr"), ("H2SO5", "S"), ("H2S2O8", "S"), ("KClO3", "K"), ("BaO2", "Ba"),
                        ("KO2", "K"), ("Ca(OCl)2", "Ca"), ("NaClO2", "Na"), ("NH4", "N")):
            self.assertNotIn(f"oxidation_state:{el}", self.a(sid), sid)
        for sid, el, ox in (("K2Cr2O7", "Cr", 6), ("KMnO4", "Mn", 7), ("KClO3", "Cl", 5), ("Ca(OCl)2", "Cl", 1)):
            self.assertEqual(self.a(sid)[f"oxidation_state:{el}"], ox, sid)

    def test_claims(self):
        from core.engine.inorganic import species as S
        self.assertTrue(S.check_claim("H3PO3", "basicity", "2"))
        self.assertFalse(S.check_claim("H3PO3", "basicity", "3"))
        self.assertTrue(S.check_claim("FeSO4", "metal_ion_spin_only_moment", "4.9 BM"))


if __name__ == "__main__":
    unittest.main()
