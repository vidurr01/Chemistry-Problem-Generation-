# Concept-book exceptions waiting for your yes or no (2027-01-01)

The inorganic concept book has 134 exception notes; 16 were marked "not an exception" in November. These are the other 118,
sorted by Claude by hand. **Claude wrote the two statements of each row, and nothing here is used by the pipeline.** Group A was then checked against
sources (below); B to E were not. The number is the note's place in `knowledge/concept_book_inorg.json` (`number_of_exceptions`).

| Group | Notes |
|---|---|
| A. Good for Advanced options | 43 |
| B. True but basic (use at most one per question) | 22 |
| C. Needs rewriting first | 8 |
| D. Repeats another note | 11 |
| E. Not usable: vague, arguable or too simple | 34 |

## A. Good for Advanced options: checked against sources

**Checked by Claude at the author's request. The author told Claude to use trusted sources, with JEE Main and JEE Advanced papers
as the best ones.** These are Claude's verdicts, not the author's own. "Stored" means the question and key are in `data/`; "copy"
means an exam question found on another site, not on the official NTA page. Most web pages were read through search results only.

| Verdict | Notes |
|---|---|
| A1. YES: a JEE question or the NCERT book confirms it | 20 |
| A2. True by another reference, but no JEE question or NCERT text found | 22 |
| A3. UNDECIDED | 1 |

Checked twice: the second time each open note had its own search, and the NCERT chapters were read in a browser (on SATHEE, IIT
Kanpur). Wikipedia was read through search results. **Approved for use: A1, and A2 except note 105** (only coaching sites, which disagree). The author: JEE and NCERT are the best
sources, but other trusted ones count too (2027-01-01). In use since 2027-01-02 (`core/pipeline/inorg_exceptions.py`); the same day the author asked for all the others too, easy ones with half the weight.

### A1. YES

| Note | Topic | True statement | Tempting false statement | Source |
|---|---|---|---|---|
| 5 | bonding | LiCl melts at a lower temperature than NaCl | LiCl melts at a higher temperature than NaCl | AIEEE (JEE Main) 2005, Q105: NaCl has the highest melting point of LiCl, NaCl, KCl, RbCl ([copy](https://cracku.in/105-based-on-lattice-energy-and-other-considerations-w-x-nta-jee-main-2005)) |
| 34 | d-block | FeO is usually non-stoichiometric, with less iron than oxygen | FeO always has Fe and O in exactly 1 : 1 ratio | JEE Main 24 Jan 2023 Morning, Q58 (stored): Fe0.93O is metal deficient |
| 38 | d-block | KMnO₄ cannot be used as a primary standard | KMnO₄ is a primary standard | JEE Main 9 Apr 2024 Shift 1, Q34 ([copy](https://cracku.in/34-identify-the-incorrect-statements-regarding-primar-x-nta-jee-mains-9-apr-2024-shift-1)) |
| 39 | d-block | Cu²⁺ with I⁻ gives CuI and I₂ | Cu²⁺ with I⁻ gives CuI₂ | JEE Main 26 Jul 2022 Evening, Q20 (stored): 2Cu²⁺ + 4I⁻ gives Cu₂I₂ + I₂ |
| 51 | hydrogen | AlH₃ and (BeH₂)ₙ are polymeric; B₂H₆ is a discrete molecule | B₂H₆ is polymeric | JEE Main 11 Jan 2019 Shift 2, Q38 ([copy](https://cracku.in/38-the-hydride-that-is-not-electron-deficient-is-x-nta-jee-main-11-jan-2019-shift-2)): AlH₃; BeH₂ in [NCERT 11, hydrogen](https://sathee.iitk.ac.in/sathee-jee/ncert-books/jee-ncert-books/jee-nb-che-11/chemistry-11-chapter-9-hydrogen/) |
| 60 | p-block | XeF₂ with water is a redox reaction (gives Xe and O₂); XeF₆ with water is not (gives XeO₃) | XeF₆ with water is a redox reaction that gives Xe | [NCERT 12, p-block](https://sathee.iitk.ac.in/sathee-jee/ncert-books/jee-ncert-books/jee-nb-che-12/chem-12-unit-7-the-p-block-elements/): XeF₂ gives Xe, HF and O₂; XeF₆ gives XeO₃. XeF₄ taken out. (2022 P2 Q4, named here before, has a doubtful key) |
| 64 | metallurgy | NaCN keeps ZnS from floating while PbS floats | NaCN keeps PbS from floating while ZnS floats | [NCERT 12, isolation of elements](https://sathee.iitk.ac.in/sathee-jee/ncert-books/jee-ncert-books/jee-nb-che-12/chem-12-unit-6-general-principles-and-processes-of-isolation-of-elements/) |
| 71 | metallurgy | Self-reduction needs only partial roasting of the sulphide | The sulphide must be roasted completely before self-reduction | JEE Advanced 2021 P1 Q15 and 2018 P2 Q6 (stored) |
| 72 | metallurgy | In carbon reduction of ZnO the zinc leaves as vapour | In carbon reduction of ZnO the zinc is tapped as a liquid | [NCERT 12, isolation of elements](https://sathee.iitk.ac.in/sathee-jee/ncert-books/jee-ncert-books/jee-nb-che-12/chem-12-unit-6-general-principles-and-processes-of-isolation-of-elements/): "distilled off" |
| 91 | periodicity | The atomic radius of Ga is slightly smaller than that of Al | The atomic radius of Ga is larger than that of Al | JEE Advanced 2016 P1 Q21 (stored): Ga < Al < In < Tl. Reworded from "nearly equal" |
| 92 | periodicity | The first ionisation energy of Tl is higher than that of In | The first ionisation energy of In is higher than that of Tl | JEE Main 4 Apr 2024 Shift 2, Q32: B > Tl > Ga > Al > In ([copy](https://cracku.in/32-the-correct-order-of-the-first-ionization-enthalpy-x-nta-jee-mains-04-apr-2024-shift-2)) |
| 99 | s-block | NaNO₃ and KNO₃ give the nitrite and O₂ on heating (about 500 °C) | NaNO₃ gives NO₂ on heating, like the heavy-metal nitrates | JEE Main 29 Jul 2022 Shift 1, Q36 ([copy](https://cracku.in/36-lithium-nitrate-and-sodium-nitrate-when-heated-sep-x-nta-jee-main-29-july-2022-shift-1)) |
| 103 | salt analysis | With excess chlorine water the violet colour of I₂ disappears (IO₃⁻) | The violet colour of I₂ stays with excess chlorine water | [NCERT 12, p-block](https://sathee.iitk.ac.in/sathee-jee/ncert-books/jee-ncert-books/jee-nb-che-12/chem-12-unit-7-the-p-block-elements/): I₂ + 5Cl₂ + 6H₂O gives 2HIO₃ + 10HCl |
| 113 | salt analysis | Pb²⁺ can be found in group II as well as in group I | Pb²⁺ is found only in group I | JEE Advanced 2015 P2 Q34 (group II) and 2020 P1 Q3 (PbCl₂) (stored) |
| 114 | salt analysis | AgCl also dissolves in Na₂S₂O₃ solution | AgCl dissolves only in aqueous NH₃ | JEE Advanced 2012 P1 Q35 and 2020 P1 Q3 (stored). KCN taken out: not covered |
| 118 | s-block | On burning in excess air Na gives mainly Na₂O₂ and K gives KO₂ | All alkali metals burn to the normal oxide M₂O | JEE Main 4 Sep 2020 Shift 1: Li₂O, Na₂O₂, KO₂ ([copy](https://cracku.in/31-on-combustion-of-li-na-and-k-in-excess-of-air-the--x-nta-jee-main-4-sep-2020-shift-1)) |
| 119 | s-block | Of the alkali metals only Li forms the nitride directly with N₂ | Na reacts with N₂ to give Na₃N, as Li does | JEE Main 9 Jan 2019 Shift 2, Q37 ([copy](https://cracku.in/37-the-metal-that-forms-nitride-by-reacting-directly--x-nta-jee-main-9-jan-2019-shift-2)); [NCERT 11, s-block](https://sathee.iitk.ac.in/sathee-jee/ncert-books/jee-ncert-books/jee-nb-che-11/chemistry-11-chapter-10-the-s-block-elements/) |
| 120 | s-block | LiHCO₃ is known only in solution, not as a solid | LiHCO₃ can be isolated as a solid, as NaHCO₃ can | [NCERT 11, s-block](https://sathee.iitk.ac.in/sathee-jee/ncert-books/jee-ncert-books/jee-nb-che-11/chemistry-11-chapter-10-the-s-block-elements/); asked in JEE Main 2 Sep 2020 Evening |
| 125 | s-block | LiF is sparingly soluble in water | LiF is the most soluble lithium halide | JEE Main 26 Jul 2022 Evening, Q9 (stored) |
| 128 | d-block | The ground-state configuration of Pd is [Kr]4d¹⁰ | The ground-state configuration of Pd is [Kr]4d⁸5s² | [NCERT 12, d-block](https://sathee.iitk.ac.in/sathee-jee/ncert-books/jee-ncert-books/jee-nb-che-12/chem-12-unit-8-the-d-and-f-block-elements/) |

### A2. True by another reference

| Note | Topic | True statement | Tempting false statement | Source |
|---|---|---|---|---|
| 3 | bonding | The bond angle in PF₃ is larger than in PH₃ | The bond angle in PH₃ is larger than in PF₃ | [Wikipedia](https://en.wikipedia.org/wiki/Phosphorus_trifluoride): 96.3° for PF₃; PH₃ is about 93.5° |
| 7 | p-block | Acid strength: H₃PO₂ > H₃PO₃ > H₃PO₄ | Acid strength: H₃PO₄ > H₃PO₃ > H₃PO₂ | [Wikipedia](https://en.wikipedia.org/wiki/Hypophosphorous_acid): pKa 0.89; H₃PO₃ 1.3, H₃PO₄ about 2 |
| 13 | bonding | CCl₄ boils at a higher temperature than CHCl₃ | CHCl₃ boils at a higher temperature than CCl₄ | 61.2 and 76.7 °C ([UNSW](https://www.chem.unsw.edu.au/coursenotes/CHEM1/nonunipass/hainesIMF/Answer5.html)) |
| 35 | salt analysis | AgBr is only sparingly soluble in aqueous NH₃ and AgI is insoluble | AgCl, AgBr and AgI all dissolve readily in aqueous NH₃ | [Wikipedia](https://en.wikipedia.org/wiki/Silver_bromide): sparingly soluble in ammonia; AgI from coaching sites |
| 40 | d-block | AgO is diamagnetic | AgO is paramagnetic | [NIST solubility series](https://srdata.nist.gov/solubility/IUPAC/SDS-23/SDS-23-pages_144.pdf) |
| 41 | d-block | ZnO turns yellow on heating | ZnO stays white on heating | [Wikipedia](https://en.wikipedia.org/wiki/Zinc_compounds): loses some oxygen |
| 45 | hydrogen | K_w of D₂O is lower than that of H₂O | K_w of D₂O is higher than that of H₂O | [Wikipedia](https://en.wikipedia.org/wiki/Self-ionization_of_water): K_w of D₂O is 1.35 × 10⁻¹⁵ |
| 47 | hydrogen | Metallic hydrides are less dense than the parent metal | Metallic hydrides are denser than the parent metal | [Wikipedia](https://en.wikipedia.org/wiki/Hydride): lower density than the metal |
| 56 | hydrolysis | NCl₃ with water gives NH₃ and HOCl | NCl₃ with water gives HNO₂ and HCl | [Wikipedia](https://en.wikipedia.org/wiki/Nitrogen_trichloride): hot water gives NH₃ and HOCl |
| 57 | hydrolysis | BF₃ and SiF₄ are only partly hydrolysed by water | SiF₄ is completely hydrolysed, as SiCl₄ is | [Wikipedia](https://en.wikipedia.org/wiki/Boron_trifluoride): gives HBF₄ and B(OH)₃; SiF₄ gives H₂SiF₆ |
| 58 | hydrolysis | BiCl₃ gives the oxychloride BiOCl with water | BiCl₃ gives Bi(OH)₃ with water | [Wikipedia](https://en.wikipedia.org/wiki/Bismuth_chloride): BiOCl. SbCl₃ taken out: coaching sites only |
| 65 | metallurgy | Careful roasting of a sulphide ore at a lower temperature can give the sulphate (ZnSO₄) | Roasting ZnS always gives only ZnO | [Wikipedia](https://en.wikipedia.org/wiki/Roasting_(metallurgy)): sulphating roasting. The 850 °C was taken out: a study gives 720 °C for ZnSO₄ breaking down |
| 70 | metallurgy | A basic lining is used in the converter when the pig iron contains phosphorus | An acidic lining removes phosphorus from pig iron | [Wikipedia](https://en.wikipedia.org/wiki/Gilchrist%E2%80%93Thomas_process): basic lining removes phosphorus |
| 93 | periodicity | C has a more favourable electron gain enthalpy than N | N has a more favourable electron gain enthalpy than C | [Wikipedia](https://en.wikipedia.org/wiki/Electron_affinity_(data_page)): C 121.8, N about −7 kJ/mol |
| 97 | bonding | The measured lattice energy of AgCl is larger than the purely ionic value | The measured lattice energy of AgCl equals the purely ionic value | [LibreTexts](https://chem.libretexts.org/Bookshelves/Inorganic_Chemistry/Introduction_to_Inorganic_Chemistry_(Wikibook)/09:_Ionic_and_Covalent_Solids_-_Energetics/9.04:_Born-Haber_Cycles_for_NaCl_and_Silver_Halides): 908 against 833 kJ/mol |
| 104 | salt analysis | As₂S₃ and SnS₂ dissolve in yellow ammonium sulphide | No group II sulphide dissolves in yellow ammonium sulphide | [Wikipedia](https://en.wikipedia.org/wiki/Qualitative_inorganic_analysis): sulphides of As, Sb and Sn dissolve |
| 105 | salt analysis | CdS does not dissolve in yellow ammonium sulphide | CdS dissolves in yellow ammonium sulphide, as As₂S₃ does | BHU 1987 entrance question; one coaching site contradicts it |
| 108 | salt analysis | Nitrite gives the brown ring even with dilute H₂SO₄ | The brown ring is given only by nitrate | [Wikipedia](https://en.wikipedia.org/wiki/Nitrate_test): nitrite interferes |
| 116 | salt analysis | Cu and Ba salts can also give a green flame in the test for borate | A green flame proves borate | [Wikipedia](https://en.wikipedia.org/wiki/Flame_test): Cu and Ba flames are green |
| 117 | salt analysis | Arsenate also gives a yellow precipitate with ammonium molybdate, on boiling | Only phosphate gives a yellow precipitate with ammonium molybdate | [Wikipedia](https://en.wikipedia.org/wiki/Phosphate_test): also used for arsenic |
| 124 | s-block | Be₂C gives CH₄ with water | Be₂C gives C₂H₂ with water, as CaC₂ does | [Wikipedia](https://en.wikipedia.org/wiki/Beryllium_carbide): gives methane. Mg₂C₃ taken out: it gives propyne and propadiene |
| 126 | s-block | Anhydrous Be(NO₃)₂ gives basic beryllium nitrate, [Be₄O(NO₃)₆], at about 125 °C | Anhydrous Be(NO₃)₂ gives BeO directly at 125 °C | [Wikipedia](https://en.wikipedia.org/wiki/Beryllium_nitrate). "Anhydrous" added: the hydrate gives the hydroxide |

### A3. Undecided

| Note | Topic | True statement | Tempting false statement | Source |
|---|---|---|---|---|
| 102 | salt analysis | With excess chlorine water the red colour of Br₂ turns pale yellow (BrCl) | The red colour of Br₂ stays with excess chlorine water | searched three times, nothing found |

## B. True but basic

| Note | True statement | Your yes / no |
|---|---|---|
| 1 | NO, BF₃ and PF₅ do not obey the octet rule | |
| 18 | CrO₃ and Mn₂O₇ are acidic oxides | |
| 19 | CO and NO are neutral oxides | |
| 31 | Zn, Cd and Hg are not transition elements | |
| 36 | Anhydrous CuSO₄ is white | |
| 37 | FeCl₂ cannot be used as a primary standard | |
| 50 | Ortho- and para-hydrogen have different thermal conductivities | |
| 59 | SF₆ is inert to water although SF₄ is hydrolysed | |
| 61 | SiH₄ is hydrolysed (trace of alkali) but CH₄ is not | |
| 63 | Al₂O₃ is not reduced by carbon in practice | |
| 67 | In the electrorefining of Al the impure Al + Cu melt is the anode | |
| 75 | Zr, Ti and B are refined by the van Arkel (iodide) method | |
| 77 | Tl is stable as Tl⁺ | |
| 79 | N₂O is neutral; N₂O₃ and N₂O₅ are acidic | |
| 80 | H₃PO₃ is dibasic | |
| 81 | H₃PO₂ is monobasic | |
| 83 | Cl has a more favourable electron gain enthalpy than F | |
| 84 | HF is a weak acid in water | |
| 86 | SiO₂ is a giant network, CO₂ is molecular | |
| 88 | O₂ is paramagnetic | |
| 98 | Na₂CO₃ and K₂CO₃ do not decompose on ordinary heating | |
| 122 | Be is amphoteric | |

## C. Needs rewriting first

| Note | It says now | Problem | Your yes / no |
|---|---|---|---|
| 2 | For SN=7, lone pairs axial; for SN=6 with 2 LP, square planar. | true only for some shapes; name the molecule (XeF₄: lone pairs opposite each other) | |
| 48 | For Group 15: NH₃ has anomalously high b.p.; for Group 16: H₂O; for Group 17: HF. | "anomalously high" is vague: SbH₃ boils higher than NH₃. Write the order SbH₃ > NH₃ > AsH₃ > PH₃ | |
| 69 | In Cu electrorefining, some less noble metals (Ni, Fe, Zn) dissolve; anode mud has Au, Ag, Pt, and sometimes PbSO₄, etc. | "sometimes" cannot be marked. Write: Ni, Fe and Zn dissolve and do not collect in the anode mud | |
| 82 | AgCl, HgCl₂, Hg₂Cl₂, PbCl₄, SnCl₄ do not respond. | PbCl₄ and SnCl₄ are doubtful examples; keep AgCl, HgCl₂, Hg₂Cl₂ only | |
| 107 | Fe³⁺ + S²⁻ (or H₂S) gives FeS (black) and colloidal sulphur (milky, pale yellow) by redox: 2Fe³⁺ + 3S²⁻ → 2FeS + S. | books disagree (Fe₂S₃ in alkaline medium, FeS + S in acid): state the medium | |
| 121 | BeCO₃ decomposes below 100°C; MgCO₃ decomposes at ~540°C. | the exact temperatures differ between books. Write: BeCO₃ is stable only under CO₂ | |
| 123 | BeO₂ is not known; MgO₂ can be made but not stable; CaO₂ can be made as hydrate; SrO₂ and BaO₂ are stable. | keep only "Be forms no peroxide"; the rest is argued over | |
| 132 | dz² has zero nodal planes (two conical nodal surfaces). | correct, but atomic structure: belongs to physical chemistry | |

## D. Repeats another note

28 (same as 3), 29 (same as 1), 33 (same as 128), 32 (same as 128), 44 (same as 9), 78 (same as 19), 85 (same as 10), 90 (same as 59), 95 (same as 7), 100 (same as 35), 101 (same as 82)

## E. Not usable

Notes 4, 6, 8, 9, 10, 12, 14, 15, 16, 17, 20, 21, 22, 23, 24, 26, 27, 30, 46, 52, 53, 54, 55, 62, 68, 76, 87, 89, 94, 109, 110, 127, 129, 134. Most say "in some cases" or "sometimes", so no option built on them could be marked true or
false for certain; the others are too simple or not exceptions (a barium meal, diamond does not conduct).
