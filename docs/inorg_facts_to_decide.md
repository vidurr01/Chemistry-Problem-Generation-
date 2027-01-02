# Inorganic facts waiting for a decision (2027-01-01)

**Decided 2027-01-02:** see problem 1 in `handoff.md` and the `why` of each fact in `knowledge/inorg_approved_facts.json`. The list below is the old state.

The engine asks only approved facts (`knowledge/inorg_approved_facts.json`): 583 approved, 100 waiting, 51 rejected.
Vidur approved 12 of them from JEE answers; the rest are standard textbook cases sorted by Claude, and **no expert has
confirmed those yet**. Everything below stays blocked until the author or Gauransh says yes.

To record a decision: `python tools/inorg_facts.py set approved "CuO" spin --by "Vidur" --why "..."`

## 1. No JEE answer found yet, or disputed; past questions used these

| Species | Code says | Evidence or reason for waiting | OK to ask? |
|---|---|---|---|
| CuO | spin: d9, 1 unpaired | solid oxide or sulphide: free-ion rule may not hold | |
| Fe2O3 | spin: d5, 5 unpaired | solid oxide or sulphide: free-ion rule may not hold | |
| FeO | spin: d6, 4 unpaired | solid oxide or sulphide: free-ion rule may not hold | |
| H3AsO3 | basicity: 3; hybridisation: sp3; shape: trigonal pyramidal | books may call it monobasic; books may write As(OH)3 | |
| NiS | spin: d8, 2 unpaired | solid oxide or sulphide: free-ion rule may not hold | |
| PCl5 | polarity: non-polar | ions as a solid | |
| SnCl2 | hybridisation: sp2; polarity: polar; shape: bent | bent as a gas, chains as a solid; solid chains | |
| SnCl4 | hybridisation: sp3; shape: tetrahedral | tetrahedral molecule in most books; an older rule blocked all tin halides | |
| Te(OH)6 | basicity: 6; hybridisation: sp3d2; shape: octahedral | rare acid | |
| [Co(H2O)6]3+ | hybridisation: d2sp3 | low-spin is approved; d2sp3 follows in JEE books but the NTA key does not state it | |
| [Co(NH3)6]2+ | hybridisation: sp3d2 | books differ on hybridisation | |
| [CuCl4]2- | hybridisation: sp3; shape: tetrahedral; spin: d9, 1 unpaired | tetrahedral or flattened: books differ | |
| [Fe(C2O4)3]3- | hybridisation: sp3d2; spin: d5, 5 unpaired | oxalate: inner or outer orbital differs; disputed: weak ligand gives 5 unpaired, but JEE Main 4 Apr 2025 Shift 2 needs all 5 electrons in t2g (1 unpaired) | |
| [Zn(OH)4]2- | hybridisation: sp3 | the November check had a doubt | |

## 2. The rest

| Species | Code says | Evidence or reason for waiting | OK to ask? |
|---|---|---|---|
| AlCl3 | polarity: non-polar | dimer / solid | |
| AsCl3 | hybridisation: sp3; shape: trigonal pyramidal | heavy atom; hybridisation is debatable | |
| B2Cl4 | oxidation state of B: 2 | B-B bond | |
| B2H6 | oxidation state of B: 3 | H as -1: books differ | |
| B4H10 | oxidation state of B: 2.5 | average | |
| BN | mo: bond order 2, 0 unpaired | not a usual MO question | |
| BO2^1- | hybridisation: sp; shape: linear | polymeric in solids; books rarely ask | |
| BeO | mo: bond order 2, 0 unpaired | not a usual MO question | |
| BiCl3 | polarity: polar | solid | |
| C2H4 | oxidation state of C: -2 | organic | |
| C8K | oxidation state of C: -0.12 | average | |
| CH3OH | oxidation state of C: -2 | organic | |
| CH3^1- | hybridisation: sp3; shape: trigonal pyramidal | carbanion, not usual inorganic | |
| CN2^2- | hybridisation: sp; shape: linear | rarely asked | |
| CS3^2- | hybridisation: sp2; shape: trigonal planar | rare ion | |
| Ca(OCl)2 | oxidation state of Cl: 1 | bleaching powder is also CaOCl2 | |
| ClO2 | hybridisation: sp3; shape: bent | odd electron; books differ on hybridisation | |
| CoCl3 | spin: d6, 4 unpaired | does not exist as a simple salt | |
| Cr(OH)3 | spin: d3, 3 unpaired | ligand or solid may change the spin | |
| Cr2O3 | spin: d3, 3 unpaired | solid oxide or sulphide: free-ion rule may not hold | |
| Cu(OH)2 | spin: d9, 1 unpaired | ligand or solid may change the spin | |
| CuCO3 | spin: d9, 1 unpaired | ligand or solid may change the spin | |
| CuI2 | oxidation state of Cu: 2; spin: d9, 1 unpaired | does not exist; used as a wrong answer; does not exist as a simple salt | |
| Fe(CN)2 | spin: d6, 4 unpaired | ligand or solid may change the spin | |
| Fe(SCN)3 | spin: d5, 5 unpaired | ligand or solid may change the spin | |
| Fe3O4 | oxidation state of Fe: 2.67 | average of +2 and +3 | |
| FeC2O4 | spin: d6, 4 unpaired | ligand or solid may change the spin | |
| FeS | spin: d6, 4 unpaired | solid oxide or sulphide: free-ion rule may not hold | |
| Ge2H6 | oxidation state of Ge: 3 | Ge-Ge bond | |
| H2NCN (anion) | hybridisation: sp; shape: linear | odd subject | |
| HCO2^1- | oxidation state of C: 2 | organic | |
| HCOOH | oxidation state of C: 2 | organic | |
| HCOOH (anion) | hybridisation: sp2; shape: trigonal planar | odd subject | |
| HCOONa | oxidation state of C: 2 | organic | |
| HIO4 | basicity: 1; hybridisation: sp3; shape: tetrahedral | periodic acid is often H5IO6 | |
| IF4^1+ | hybridisation: sp3d | rare ion | |
| KI3 | oxidation state of I: -0.33 | average | |
| Mg2C3 | oxidation state of C: -1.33 | average | |
| Mg3B2 | oxidation state of B: -3 | unusual | |
| MnO2 | spin: d3, 3 unpaired | solid oxide or sulphide: free-ion rule may not hold | |
| N2O | oxidation state of N: 1 | average: the two N differ | |
| NH4OH | oxidation state of N: -3 | not a real compound | |
| NO2 | hybridisation: sp2 | odd electron; books differ on hybridisation | |
| Na2S2O3 | oxidation state of S: 2 | average: the two S differ | |
| Na2S4O6 | oxidation state of S: 2.5 | average | |
| Pb3O4 | oxidation state of Pb: 2.67 | average of +2 and +4 | |
| SbCl3 | hybridisation: sp3; polarity: polar; shape: trigonal pyramidal | heavy atom; hybridisation is debatable; solid at room temperature | |
| Si(OH)4 | basicity: 4; hybridisation: sp3; shape: tetrahedral | rare acid | |
| XeF6 | hybridisation: sp3d3; shape: distorted octahedral | distorted octahedral: books differ | |
| XeO6^4- | hybridisation: sp3d2; shape: octahedral | rare ion | |
| [Co(NO2)6]4- | hybridisation: d2sp3; shape: octahedral; spin: d7, 1 unpaired | d7 with a strong ligand: books differ | |
| [Cr(OH)6]3- | hybridisation: d2sp3; shape: octahedral; spin: d3, 3 unpaired | also written [Cr(OH)4]- | |
| [Cu(CN)4]2- | hybridisation: sp3; shape: tetrahedral; spin: d9, 1 unpaired | not stable; used as a wrong answer | |

## 3. Rejected

| Species | Code says | Why rejected |
|---|---|---|
| Al(OH)3 | basicity: 1 | ionic or polymeric solid: the single molecule is not what the solid is |
| Al(OH)3 | hybridisation: sp2 | ionic or polymeric solid: the single molecule is not what the solid is |
| Al(OH)3 | shape: trigonal planar | ionic or polymeric solid: the single molecule is not what the solid is |
| AlCl3 | hybridisation: sp2 | ionic or polymeric solid: the single molecule is not what the solid is |
| AlCl3 | shape: trigonal planar | ionic or polymeric solid: the single molecule is not what the solid is |
| AlO2^1- | hybridisation: sp | ionic or polymeric solid: the single molecule is not what the solid is |
| AlO2^1- | shape: linear | ionic or polymeric solid: the single molecule is not what the solid is |
| AsH3 | hybridisation: sp3 | JEE treats PH3, H2S and the heavier hydrides as unhybridised (Drago's rule) |
| BiCl3 | hybridisation: sp3 | ionic or polymeric solid: the single molecule is not what the solid is |
| BiCl3 | shape: trigonal pyramidal | ionic or polymeric solid: the single molecule is not what the solid is |
| BiOCl | polarity: polar | layered solid, no single molecule |
| BiOCl | hybridisation: sp2 | ionic or polymeric solid: the single molecule is not what the solid is |
| BiOCl | shape: bent | ionic or polymeric solid: the single molecule is not what the solid is |
| CO2 | basicity: 0 | an oxide, not an acid |
| ClO2 | basicity: 0 | an oxide, not an acid |
| CuS | spin: d9, 1 unpaired | CuS is not Cu2+ S2-: the free-ion rule does not hold (130818) |
| H2S | hybridisation: sp3 | JEE treats PH3, H2S and the heavier hydrides as unhybridised (Drago's rule) |
| HF | mo: bond order 1, 2 unpaired | HF has no unpaired electrons; the code fills it like B2 |
| LiH | mo: bond order 0, 0 unpaired | bond order 1, not 0; the code is wrong for LiH |
| N2O | polarity: non-polar | N2O is polar; the code is wrong |
| N2O | hybridisation: sp | the code takes O as the central atom |
| N2O | shape: linear | the code takes O as the central atom |
| NH4 | hybridisation: sp3d | there is no neutral NH4 |
| NH4 | polarity: polar | there is no neutral NH4 |
| NH4 | shape: see-saw | there is no neutral NH4 |
| NO2 | basicity: 0 | an oxide, not an acid |
| PH3 | hybridisation: sp3 | JEE treats PH3, H2S and the heavier hydrides as unhybridised (Drago's rule) |
| PH4Br | hybridisation: sp3d | read as one molecule, not PH4+ Br- |
| PH4Br | shape: trigonal bipyramidal | read as one molecule, not PH4+ Br- |
| PbCl2 | polarity: polar | ionic solid, no single molecule |
| PbCl2 | hybridisation: sp2 | ionic or polymeric solid: the single molecule is not what the solid is |
| PbCl2 | shape: bent | ionic or polymeric solid: the single molecule is not what the solid is |
| PbO2 | basicity: 0 | an oxide, not an acid |
| PbO2 | hybridisation: sp | ionic or polymeric solid: the single molecule is not what the solid is |
| PbO2 | shape: linear | ionic or polymeric solid: the single molecule is not what the solid is |
| SO2 | basicity: 0 | an oxide, not an acid |
| SO3 | basicity: 0 | an oxide, not an acid |
| SbOCl | polarity: polar | layered solid, no single molecule |
| SbOCl | hybridisation: sp2 | layered solid |
| SbOCl | shape: bent | layered solid |
| SiO2 | basicity: 0 | an oxide, not an acid |
| SiO2 | hybridisation: sp | network solid, not a linear molecule like CO2 |
| SiO2 | shape: linear | network solid, not a linear molecule like CO2 |
| SiO3^2- | hybridisation: sp2 | silicates: Si is sp3 |
| SiO3^2- | shape: trigonal planar | silicates: Si is tetrahedral, not a flat ion |
| SnO2 | basicity: 0 | an oxide, not an acid |
| SnO2 | hybridisation: sp | ionic or polymeric solid: the single molecule is not what the solid is |
| SnO2 | shape: linear | ionic or polymeric solid: the single molecule is not what the solid is |
| XeF6 | polarity: polar | XeF6: small dipole, books report both ways |
| [Cu(NH3)4]2+ | hybridisation: sp3 | square planar in JEE; the code gives tetrahedral |
| [Cu(NH3)4]2+ | shape: tetrahedral | square planar in JEE; the code gives tetrahedral |
