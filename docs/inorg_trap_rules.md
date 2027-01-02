# Trap rules taken from real JEE Advanced papers (2027-01-01)

Step 5 of `docs/inorg_scaling_plan.md`: the **rule** behind each trap, not the question. Written by Claude from the 167 stored inorganic
questions of 2012-25; 125 rules from 144 questions, plus 46 more from JEE Main papers: **171 rules**.

- **Real question:** the stored question and key show this case. It does not prove the rule for any other species.
- **Try also** is only an idea and is **not checked**. Each one must be confirmed in a trusted source before use (JEE and NCERT first).
- **Our code:** can the engine mark a statement on this rule today? yes 28, partly 51, no 46.
- **Used by the pipeline since 2027-01-01:** as statement questions (`knowledge/inorg_statements.json`), and the shape, spin and polarity rules
  also in the species lists (`core/pipeline/inorg_list.py`).

## Look-alike species, the usual rule fails (26)

| Rule | Tempting mistake | Real question | Try also (not checked) | Our code |
|---|---|---|---|---|
| Ni²⁺ with four ligands is square planar with CN⁻ and tetrahedral with Cl⁻ | same metal, so same shape | 2014P2_Q35, 2018P2_Q13 | [NiBr₄]²⁻ | yes |
| Four-coordinate Pd²⁺ and Pt²⁺ are square planar even with Cl⁻ | [PtCl₄]²⁻ is tetrahedral like [NiCl₄]²⁻ | 2014P1_Q34, 2023P2_Q9 | [PdCl₄]²⁻, [AuCl₄]⁻ | yes |
| Four-coordinate d¹⁰ is tetrahedral even with strong ligands | strong ligand, so square planar | 2016P2_Q20, 2023P2_Q9, 2018P2_Q13 | [Cu(CN)₄]³⁻, [Zn(CN)₄]²⁻, [Cd(CN)₄]²⁻ | yes |
| With the same ligand NH₃ the shape depends on the metal: Ni²⁺ octahedral, Pt²⁺ square planar, Zn²⁺ tetrahedral | same ligand, so same shape | 2016P2_Q20 | Cu²⁺, Co³⁺, Ag⁺ with NH₃ | yes |
| The ligand sets the spin of Fe³⁺: 5 unpaired electrons with F⁻ or SCN⁻, 1 with CN⁻ | Fe³⁺ is d⁵, so always 5 unpaired | 2015P1_Q25, 2013P1_Q22 | Fe²⁺ and Mn²⁺ with CN⁻ and with H₂O | yes |
| Low spin does not mean diamagnetic: octahedral low-spin d⁴ and d⁵ keep 2 and 1 unpaired electrons; d⁶ has none | low spin, so diamagnetic | 2024P1_Q13 | [Mn(CN)₆]³⁻, [Fe(CN)₆]³⁻ beside [Fe(CN)₆]⁴⁻ | yes |
| 4d and 5d metals are low spin even with Cl⁻ | Cl⁻ is weak, so high spin | 2022P1_Q17 | [OsCl₆]²⁻, [RhCl₆]³⁻ | yes |
| Co³⁺ is diamagnetic with NH₃ or en and paramagnetic with F⁻ | Co³⁺ is always diamagnetic | 2016P1_Q22, 2018P1_Q17, 2024P1_Q13 | [Co(C₂O₄)₃]³⁻, [Co(H₂O)₆]³⁺ | yes |
| A four-coordinate Ni²⁺ complex is tetrahedral when paramagnetic and square planar when diamagnetic | the formula alone fixes the shape | 2012P2_Q21 | other NiX₂(PR₃)₂ | yes |
| The same formula type AX₄ has different shapes: XeF₄ and BrF₄⁻ square planar, SF₄ see-saw, SiF₄ and BF₄⁻ tetrahedral | four bonds, so tetrahedral | 2014P1_Q34 | ICl₄⁻, TeCl₄, SeF₄, AlCl₄⁻ | yes |
| A linear ion may be sp (N₃⁻, NO₂⁺, N₂O) or sp³d (I₃⁻, ICl₂⁻, XeF₂) | linear, so sp | 2015P1_Q26 | CO₂, CS₂, IBr₂⁻, KrF₂ | yes |
| The charge changes the lone pairs on the central atom: [XeF₃]⁻ 3, [TeBr₆]²⁻ 1 | counted from the neutral molecule | 2017P1_Q28 | [XeF₅]⁻, [ICl₂]⁻, [SbF₅]²⁻ | yes |
| Superoxides (KO₂, CsO₂) are paramagnetic, peroxides (Na₂O₂) are not | all peroxide-like oxides behave alike | 2016P1_Q22, 2014P1_Q29 | RbO₂, BaO₂, Li₂O₂ | partly |
| KO₂ gives O₂ with water; Na₂O₂ and Li₂O₂ give H₂O₂ in the cold | all give O₂ | 2020P1_Q2 | RbO₂, CsO₂, BaO₂ | no |
| K₂CrO₄ is d⁰ and diamagnetic, K₂MnO₄ is d¹ and paramagnetic | coloured, so paramagnetic | 2018P1_Q5, 2019P1_Q9 | KMnO₄, K₂Cr₂O₇, CrO₂Cl₂, VO₄³⁻ | yes |
| f⁰ and f¹⁴ ions are diamagnetic (La³⁺, Ce⁴⁺, Yb²⁺, Lu³⁺) | all lanthanoid ions are paramagnetic | 2025P1_Q6 | Th⁴⁺, Lr³⁺ | no |
| One member of a set is non-polar by symmetry although its bonds are polar | polar bonds, so polar molecule | 2019P1_Q7 | PCl₅, XeF₄, SF₆ among polar molecules | yes |
| Electron count of a carbonyl includes its charge: compare with Ni(CO)₄ (36) | same number of CO, so same count | 2024P1_Q11 | [Fe(CO)₄]²⁻, [Co(CO)₄]⁻, [V(CO)₆]⁻ | partly |
| Same family, different lone pairs on the centre: ClF₃ and XeF₄ have 2, SF₄ and BrF₅ have 1 | more F, so more lone pairs | 2016P1_Q27 | BrF₃, IF₅, ICl₄⁻, XeOF₄ | yes |
| A doubly bonded O takes one position like F: XeO₂F₂ is see-saw | four atoms, so tetrahedral | 2012P2_Q26 | XeOF₄, XeOF₂, IO₂F₂⁻ | yes |
| Of ClO⁻, ClO₃⁻ and ClO₄⁻ only ClO₃⁻ has its shape changed by a lone pair | the lone pairs decide the shape in all three | 2020P1_Q11 | BrO₃⁻, IO₃⁻; SO₃²⁻ beside SO₄²⁻ | partly |
| NO and NO₂ have an odd electron and BCl₃ only 6; O₃, CO₂ and C₂H₄ have full octets | O₃ breaks the octet rule | 2024P1_Q7 | N₂O, ClO₂, BeCl₂, AlCl₃, PCl₅ | no |
| [Co(CO)₃(NO)], [PCl₄]⁺, P₄ and [Cu(CN)₄]³⁻ are tetrahedral; XeF₄, [PdCl₄]²⁻ and [ICl₄]⁻ are square planar. **Leave out [Co(CN)₄]⁴⁻**, the keys disagree on this question | four atoms around, so one shape | 2024P2_Q12 | Ni(CO)₄, [AlCl₄]⁻, BrF₄⁻ | yes |
| Sn in SnCl₂ and SnCl₃⁻ has a lone pair (SnCl₃⁻ is pyramidal), in SnCl₄ it has none | SnCl₃⁻ is planar like BCl₃ | 2019P1_Q11 | GeCl₂, PbCl₃⁻, SbCl₃ | partly |
| The dimers of BH₃ and Al(CH₃)₃ have 3-centre 2-electron bonds, Al₂Cl₆ does not | every bridge is electron-poor | 2017P2_Q29 | Be(CH₃)₂ against BeCl₂ | no |
| O₃ is diamagnetic, bent, with two equal bonds | paramagnetic like O₂, one single and one double bond | 2013P2_Q25 | SO₂, NO₂⁻, NO₂ | partly |

## A tempting wrong product (25)

| Rule | Tempting mistake | Real question | Try also (not checked) | Our code |
|---|---|---|---|---|
| Galena with HNO₃ gives NO | NO₂ | 2022P1_Q12 | other metal sulphides with dilute HNO₃ | partly |
| Cu²⁺ with I⁻ gives CuI and I₂ | CuI₂ | 2022P1_Q4 | Fe³⁺ with I⁻ | partly |
| H₂S passed into an I₂ solution gives sulphur | a metal sulphide | 2022P1_Q4 | H₂S with Br₂, Cl₂, FeCl₃ | partly |
| P₄ with NaOH gives PH₃ (P −3) and NaH₂PO₂ (P +1) | phosphite or phosphate | 2012P2_Q22, 2022P1_Q5 | S₈ and Cl₂ with NaOH | partly |
| PH₃ with CuSO₄ gives Cu₃P₂ | metallic Cu, or a complex | 2022P1_Q5 | PH₃ with HgCl₂ | no |
| P₄ gives PCl₃ with SOCl₂ but PCl₅ with SO₂Cl₂ | the same chloride with both | 2014P2_Q28, 2013P2_Q36 | none yet | partly |
| P₄O₁₀ dehydrates HNO₃ to N₂O₅ | NO₂ | 2016P2_Q31, 2017P2_Q33 | P₄O₁₀ with H₂SO₄, HClO₄ | partly |
| ClO₂ with O₃ gives Cl₂O₆ | Cl₂O₇ | 2021P2_Q19, 2022P2_Q16 | none yet | partly |
| HNO₂ disproportionates to HNO₃ and NO | NO₂, or N₂O₃ | 2024P1_Q2 | H₃PO₃ on heating, HOCl | partly |
| XeF₄ with O₂F₂ gives XeF₆: O₂F₂ is a fluorinating agent | an oxyfluoride | 2019P1_Q18 | O₂F₂ with other fluorides | partly |
| PbCl₂ dissolves in more HCl as [PbCl₄]²⁻ | [PbCl₆]²⁻, or PbCl₄ | 2022P2_Q17 | AgCl, HgI₂ with more halide | partly |
| Pink Co²⁺ with NH₃ and air becomes [Co(NH₃)₆]³⁺, diamagnetic | Co stays +2 | 2017P1_Q21 | Cr²⁺ in air | yes |
| Concentrated HNO₃ turns yellow on standing because of NO₂ | NO, or N₂O | 2013P1_Q24 | none yet | no |
| Ag⁺ with thiosulphate gives a clear complex, then Ag₂S₂O₃, then black Ag₂S | silver oxide or metal | 2016P2_Q23 | none yet | no |
| XeO₃ in alkali gives HXeO₄⁻, which slowly gives XeO₆⁴⁻, Xe and O₂ | only Xe; or counting water as a gas | 2014P2_Q27 | none yet | partly |
| B₂H₆ and B₂O₃ give BN with hot NH₃, HBF₄ gives only NH₄BF₄. **Never offer boron itself**: the official key accepts both answers | HBF₄ gives BN | 2022P2_Q11 | BCl₃ with NH₃ | partly |
| P₄ gives P₄O₁₀ in excess O₂ | P₄O₆ | 2017P2_Q32 | P₄ in little O₂, S₈ in excess O₂ | partly |
| Cu₂S gives Cu with CuO, Cu₂O or CuSO₄ | only with Cu₂O | 2014P1_Q28 | PbS with PbO and PbSO₄ | partly |
| Gold in aqua regia gives [AuCl₄]⁻ (Au +3) and NO | NO₂, or Au +1 | 2019P2_Q7 | Pt gives [PtCl₆]²⁻ | partly |
| Ca(OH)₂ takes Mg(HCO₃)₂ to Mg(OH)₂, but Ca(HCO₃)₂ to CaCO₃ | MgCO₃ | 2022P1_Q16 | boiling the two hydrogencarbonates | partly |
| Zn gives SO₂ with hot concentrated H₂SO₄, H₂ with NaOH | H₂ from both | 2019P2_Q2 | Cu, C and S with hot H₂SO₄ | partly |
| PbO₂ in acid takes Mn(OH)₂ all the way to MnO₄⁻ | MnO₂ or MnO₄²⁻ | 2023P1_Q4 | NaBiO₃, S₂O₈²⁻ with Mn²⁺ | partly |
| Fe²⁺ with [Fe(CN)₆]⁴⁻ and no air gives white K₂Fe[Fe(CN)₆], blue only in air | Prussian blue at once | 2021P2_Q15 | Fe²⁺ with NaOH, white then brown | no |
| In the nitroprusside test for S²⁻ the NO ligand becomes NOS⁻ | S²⁻ replaces a cyanide | 2025P2_Q1 | none yet | no |
| [Fe(CN)₆]³⁻ with I⁻ is reduced to [Fe(CN)₆]⁴⁻; Zn²⁺ then gives K₂Zn₃[Fe(CN)₆]₂, 3 Zn | I⁻ enters the complex; 1 or 2 Zn | 2024P2_Q16, 2024P2_Q17 | [Fe(CN)₆]³⁻ with H₂O₂ in alkali, with S₂O₃²⁻ | partly |

## Conditions decide the product (7)

| Rule | Tempting mistake | Real question | Try also (not checked) | Our code |
|---|---|---|---|---|
| MnO₄⁻ goes to MnO₂ in neutral or weakly alkaline medium (3 electrons), to Mn²⁺ in acid (5) | Mn²⁺ always | 2016P1_Q34, 2020P2_Q3, 2025P1_Q3 | with SO₃²⁻, C₂O₄²⁻, NO₂⁻ | partly |
| MnO₄⁻ in neutral medium takes I⁻ to IO₃⁻. **Say "neutral":** the 2020 paper (P2 Q3) takes weakly basic KMnO₄ + KI to I₂, against 2014 and 2025 | I₂, as in acid | 2014P1_Q33, 2025P1_Q3 | with Br⁻ | partly |
| Cl₂ gives ClO⁻ with cold dilute NaOH and ClO₃⁻ with hot concentrated NaOH | the same product | 2013P2_Q35 | Br₂ and I₂ with NaOH | partly |
| NH₄NO₂ gives N₂ on heating, NH₄NO₃ gives N₂O | N₂ from both | 2018P1_Q1, 2025P1_Q1 | (NH₄)₂Cr₂O₇, NH₄Cl | partly |
| H₂O₂ oxidises Fe²⁺ in acid and reduces Fe³⁺ in alkali | always an oxidant | 2015P1_Q37 | with Cr³⁺/Cr₂O₇²⁻, Mn²⁺ | no |
| H₂O₂ is a reducing agent with KIO₄ and an oxidising agent with NH₂OH | one role with both | 2014P2_Q29 | with O₃, Cl₂, PbS | no |
| Zn gives H₂ with NaOH; Cu and Fe do not give H₂ with concentrated HNO₃ | any metal with any acid gives H₂ | 2017P2_Q21 | Al, Sn, Pb with NaOH | partly |

## Hidden structure (9)

| Rule | Tempting mistake | Real question | Try also (not checked) | Our code |
|---|---|---|---|---|
| Only P–OH hydrogens are acidic: H₃PO₃ is dibasic, H₃PO₂ monobasic | count all the hydrogens | 2021P2_Q6, 2025P2_Q6 | H₄P₂O₅, H₄P₂O₇ | yes |
| One mole of sulphur is S₈ and of white phosphorus P₄ | one atom | 2019P2_Q12, 2022P1_Q5 | S₈ and P₄ in other redox reactions | partly |
| H₂S₂O₈ and H₂SO₅ have a peroxide bond; H₂S₂O₇ and H₂S₂O₃ do not | more oxygen, so peroxide | 2024P2_Q7, 2019P1_Q13 | HNO₄, CrO₅ | no |
| The blue CrO₅ has four peroxo oxygens and Cr stays +6 | Cr is +10 | 2020P2_Q4 | K₃CrO₈ | no |
| In borax two B are sp² and two are sp³, with one OH on each | all B alike | 2016P1_Q26 | other borates | no |
| The oxidation states of S in a chain differ: the middle atoms are 0 | use the average | 2023P2_Q10 | S₂O₃²⁻, S₄O₆²⁻, S₅O₆²⁻ | partly |
| N₂O₃ has 8 lone pairs in O=N–NO₂ | count with one oxygen bridge | 2015P1_Q24 | N₂O, N₂O₄, N₂O₅ | no |
| Cl has 2 lone pairs in HClO₂ and 1 in HClO₃; Cl is sp³ in all four acids | same number in all | 2015P2_Q33, 2017P1_Q24 | HBrO₃, HIO₃, H₂SO₃ | partly |
| Acetyl is bonded to the metal through carbon, so it adds a metal–carbon bond to those of CO | count only the CO | 2015P2_Q24 | CH₃, CN⁻, C₆H₅ against NCS⁻ | no |

## Near-true statement, one detail changed (13)

| Rule | Tempting mistake | Real question | Try also (not checked) | Our code |
|---|---|---|---|---|
| Pb₃O₄ with HNO₃ gives Pb(NO₃)₂ and PbO₂ without redox | PbO₂ forms, so redox | 2020P2_Q10 | Fe₃O₄ with acid | partly |
| SnCl₂ is a reducing agent | an oxidising agent | 2020P2_Q10 | Pb⁴⁺ as an oxidant | partly |
| Silica removes iron as FeSiO₃ in copper extraction | as copper silicate | 2021P1_Q15, 2023P1_Q1 | limestone and CaSiO₃ in the blast furnace | no |
| Roasting malachite gives CuO | Cu₂O (cuprite) | 2023P1_Q1 | calamine, siderite | partly |
| Al₂O₃ is not reduced by carbon; Fe₂O₃ and SnO₂ are | carbon reduces every oxide | 2013P2_Q27, 2022P1_Q11 | MgO, ZnO, TiO₂ | no |
| Boric acid is a weak Lewis acid, stronger with glycol added | it gives its own H⁺ | 2014P1_Q27 | B(OH)₃ with glycerol, mannitol | no |
| Cr²⁺ is a reducing agent and Mn³⁺ an oxidising agent, both d⁴ | same d count, so same behaviour | 2015P1_Q35 | Fe²⁺ and Co³⁺ (both d⁶) | partly |
| In copper refining the impure copper is the anode | it is the cathode | 2015P1_Q36 | Ag, Au, Pb refining | no |
| Diamond conducts heat better than graphite, graphite conducts electricity | graphite is better at both | 2012P2_Q35 | none yet | no |
| ClO⁻ goes to Cl⁻ and ClO₃⁻, ClO₃⁻ goes to Cl⁻ and ClO₄⁻ | both give the same ions | 2020P1_Q11 | BrO⁻, IO⁻ | partly |
| In aluminium extraction CO₂ bubbled in precipitates hydrated Al₂O₃, cryolite lowers the melting point, and the carbon anode gives CO and CO₂ | the anode gas is only O₂ | 2020P2_Q9 | Mg, Na from molten salts | no |
| Blister copper is purified by electrolysis, not by reduction with carbon | carbon reduction is the last step | 2016P2_Q27 | Sn (poling), Zn (distillation), Ni (Mond) | no |
| In the blast furnace limestone removes silica, coke turns CO₂ into CO, pig iron has about 4 % C, and the exhaust has no NO₂ | one false gas or percentage | 2022P2_Q12 | cast iron, wrought iron, steel | no |

## Unusual oxidation state (3)

| Rule | Tempting mistake | Real question | Try also (not checked) | Our code |
|---|---|---|---|---|
| Metals in carbonylate anions are negative: Fe −2 in [Fe(CO)₄]²⁻, Co −1 in [Co(CO)₄]⁻; both are tetrahedral | the metal cannot be negative | 2021P2_Q5 | [Mn(CO)₅]⁻, [V(CO)₆]⁻ | yes |
| Cu is +3 (d⁸, 2 unpaired) in [CuF₆]³⁻ | Cu²⁺, d⁹ | 2021P1_Q4 | [NiF₆]²⁻ (Ni⁴⁺), [AgF₄]⁻ | yes |
| In hydrolysis of interhalogens the central halogen keeps its oxidation state | it goes to the highest oxoacid | 2025P2_Q2 | BrF₃, IF₅, IF₇, BrCl | partly |

## Isomers or angles missed when counting (8)

| Rule | Tempting mistake | Real question | Try also (not checked) | Our code |
|---|---|---|---|---|
| An octahedral complex can have ionisation isomers with their own cis and trans forms | count only cis and trans | 2021P1_Q19 | [Co(NH₃)₄Cl₂]Br, [Co(en)₂Cl₂]NO₂ | partly |
| Tetrahedral complexes and those with one symmetrical chelate have no cis and trans | MA₂B₂ always has two forms | 2023P2_Q5 | [Zn(NH₃)₂Cl₂], [Pt(en)Cl₂] | yes |
| [Co(en)(NH₃)₂Cl₂]⁺ has 3 geometrical isomers | 2, cis and trans | 2020P1_Q10 | [Cr(en)(NH₃)₂Br₂]⁺, [Co(ox)(NH₃)₂Cl₂]⁻ | yes |
| An unsymmetrical chelate gives more isomers: [CoL₂Cl₂]⁻ has 5 | 3, as for en | 2016P1_Q35 | glycinate, 1,2-diaminopropane | partly |
| Count the cis angles on a drawing, chelate included | 12 angles for every pair of ligands | 2019P2_Q11, 2013P1_Q37 | [Co(ox)₂Cl₂]³⁻, [Fe(EDTA)]⁻ | no |
| MA₄BC and MA₂B₄ octahedral and M(AA)₂BC complexes all have cis and trans | needs two equal ligands | 2015P2_Q25 | [Co(NH₃)₄(NO₂)Cl]⁺, [Cr(H₂O)₄ClBr]⁺ | yes |
| The same kind of isomerism can occur in octahedral and square planar complexes: [Co(NH₃)₄Cl₂]⁺ and [Pt(NH₃)₂(H₂O)Cl]⁺ | different shapes, so different isomerism | 2013P1_Q33 | [Cr(H₂O)₄Cl₂]⁺ with [Pt(NH₃)₂Cl₂] | yes |
| Ionisation isomers swap a ligand with the counter-ion, so the formula must have both; MA₃B₃ has two forms (fac, mer) | any two complexes with the same ions | 2024P1_Q4, 2014P2_Q37 | [Co(NH₃)₅Br]SO₄, [Cr(NH₃)₃Cl₃] | partly |

## Exception to a trend (8)

| Rule | Tempting mistake | Real question | Try also (not checked) | Our code |
|---|---|---|---|---|
| Ga is smaller than Al | size always grows down a group | 2016P1_Q21 | Zr and Hf, Nb and Ta | no |
| In O₂ and F₂ σ2p lies below π2p; up to N₂ it is the other way | one order for all | 2023P2_Q1, 2025P1_Q5 | B₂, C₂, N₂, O₂⁺, NO | yes |
| BeO, SnO, SnO₂, PbO, PbO₂, ZnO and Al₂O₃ are amphoteric; CrO is basic and B₂O₃ acidic | all metal oxides are basic | 2017P2_Q30 | CrO₃, Mn₂O₇, Ga₂O₃, V₂O₅ | no |
| The N–N single bond is weaker than P–P | smaller atom, so stronger bond | 2018P1_Q3 | O–O against S–S, F–F against Cl–Cl | no |
| BCl₃ is a stronger Lewis acid than AlCl₃ | the larger atom accepts better | 2017P2_Q29 | BF₃, BCl₃, BBr₃ | no |
| Lower charge on the metal of a carbonyl makes M–C stronger and C–O weaker | both change the same way | 2018P1_Q2 | [V(CO)₆]⁻, Cr(CO)₆, [Mn(CO)₆]⁺ | no |
| Halogen colour deepens down the group because the π*–σ* gap shrinks | the gap grows, or ionisation energy decides | 2017P1_Q25 | none yet | no |
| ClO₄⁻ is a weaker base than water, ClO⁻ is the strongest base of its family | the most oxygen gives the strongest base | 2017P1_Q24, 2020P1_Q11 | NO₃⁻ against NO₂⁻, SO₄²⁻ against SO₃²⁻ | partly |

## Similar precipitates, colours, solubilities (8)

| Rule | Tempting mistake | Real question | Try also (not checked) | Our code |
|---|---|---|---|---|
| AgCl, AgBr and AgI all dissolve in thiosulphate | as in ammonia, AgI does not | 2012P1_Q35 | with KCN | no |
| PbCl₂ dissolves in hot water, AgCl does not | both white chlorides behave alike | 2020P1_Q3, 2013P2_Q29 | Hg₂Cl₂ | no |
| ZnS precipitates in ammoniacal H₂S, CuS and PbS already in acid | all sulphides precipitate alike | 2013P1_Q30, 2015P2_Q34, 2018P1_Q18 | MnS, NiS, CoS against CdS, Bi₂S₃ | no |
| Green Cr(OH)₃ becomes yellow CrO₄²⁻ with H₂O₂ and NaOH | it stays Cr³⁺ | 2013P2_Q30 | Mn(OH)₂, Fe(OH)₂ | partly |
| Zn²⁺ with K₄[Fe(CN)₆] gives a white precipitate | blue or brown, as with Fe³⁺ or Cu²⁺ | 2014P2_Q36, 2012P2_Q37 | Cu²⁺, Fe³⁺, Ca²⁺ | no |
| PbS, CuS, HgS, Ag₂S, NiS and CoS are black, MnS buff, SnS₂ yellow. **Leave out Bi₂S₃**: 6 and 7 were both accepted | all heavy-metal sulphides are black | 2014P1_Q31 | CdS, As₂S₃, Sb₂S₃, ZnS | no |
| With NaOH, Ag⁺ gives brown Ag₂O and Hg²⁺ yellow HgO; Pb²⁺, Zn²⁺ and Bi³⁺ give white hydroxides | every hydroxide is white | 2021P1_Q16 | Cu²⁺, Fe³⁺, Cd²⁺, Al³⁺ | no |
| Cu²⁺ precipitates S²⁻ but not SO₄²⁻; Pb²⁺ precipitates both, Ba²⁺ only SO₄²⁻ | Pb²⁺ is selective; nitroprusside precipitates | 2016P1_Q28 | Ag⁺, Cd²⁺, Ca²⁺ | no |

## Amounts: wrong n-factor or mole ratio (10)

| Rule | Tempting mistake | Real question | Try also (not checked) | Our code |
|---|---|---|---|---|
| Self-reduction of PbS: 3 PbS + 3 O₂ give 3 Pb | use only the roasting equation | 2018P2_Q6 | Cu₂S, HgS | partly |
| When MnO₄⁻ attacks an oxalate complex of Fe²⁺, the Fe²⁺ is oxidised too | count only the oxalate | 2015P2_Q21 | FeC₂O₄, Fe²⁺ with NO₂⁻ | partly |
| One B₂H₆ gives two molecules of the boron product | one | 2015P2_Q26 | B₂H₆ with H₂O, NH₃; P₄, Al₂Cl₆ | partly |
| Ni²⁺ takes six NH₃ | four, as Cu²⁺ or Zn²⁺ | 2018P1_Q6 | Co³⁺, Ag⁺ (two) | partly |
| Count bleach by iodine: 1 mole of Cl₂ or ClO⁻ gives 1 mole of I₂, which takes 2 thiosulphate | 1 to 1 | 2012P2_Q31 | Cu²⁺, O₃, H₂O₂ by iodine | partly |
| ClO₃⁻ with 6 I⁻ in H₂SO₄ gives 6 HSO₄⁻; sulphur is not reduced | S changes too | 2014P1_Q25 | BrO₃⁻, IO₃⁻ with I⁻ | yes |
| MnO₄⁻ with H₂S: 5 H₂S give 8 H₂O and pass 10 electrons | count water from H₂S only | 2023P2_Q8 | SO₂, H₂O₂, Fe²⁺ with MnO₄⁻ | yes |
| Mn is counted twice: 1 MnCl₂ becomes 1 KMnO₄, which takes 5 electrons from oxalic acid | use one n-factor for both steps | 2018P2_Q7 | Cr³⁺ to Cr₂O₇²⁻, then Fe²⁺ | partly |
| The freezing point gives the number of ions, and so the Cl⁻ inside the bracket | all Cl⁻ are free | 2015P1_Q21 | CoCl₃·4NH₃, CrCl₃·6H₂O, PtCl₄·4NH₃ | partly |
| Complete hydrolysis of a xenon fluoride gives one HF for each F. **Name the fluoride**: the official key for Xe with O₂F₂ accepts 2, 4 or 6 | half the F stays on Xe | 2022P2_Q4 | XeF₂, XeF₄, XeF₆ | partly |

## Solids: wrong contact, void or atom count (8)

| Rule | Tempting mistake | Real question | Try also (not checked) | Our code |
|---|---|---|---|---|
| A corner atom counts 1/8, an edge atom 1/4, a face atom 1/2, a body atom 1 | count the atoms drawn | 2012P1_Q26, 2018P1_Q7 | remove or swap atoms in NaCl, ZnS, CaF₂ cells | no |
| Radius ratio at contact: 0.414 in an octahedral hole, 0.732 in a cubic one | 0.414 everywhere | 2013P1_Q23, 2020P1_Q12 | 0.225 in a tetrahedral hole | no |
| In CsCl both ions have 8 neighbours, and the bond is √3a/2 | the smaller ion has fewer neighbours; a/2 | 2020P1_Q12 | NaCl (a/2), ZnS (√3a/4) | no |
| Atoms that also fill holes push the lattice apart, so the fcc contact 4r = √2a no longer holds: packing is 34 % | 74 %, or more | 2022P2_Q15 | diamond, Si, Ge | no |
| Packing of an ionic cell counts both ions with their own radii | 0.74 for any close packing | 2021P1_Q3 | NaCl and CsCl at the limiting ratio | no |
| The holes filled follow from charge balance: 1/2 of the octahedral and 1/8 of the tetrahedral in MgAl₂O₄ | fill by formula only | 2015P1_Q29, 2024P2_Q2 | Fe₃O₄, metal-deficient FeO, NiO | no |
| In ccp an atom of the top layer has 9 neighbours, not 12 | 12 for every atom | 2016P2_Q28 | 6 in the layer, 3 below | no |
| Density and edge need the right Z: 4 for fcc, 2 for bcc, 1 for simple cubic, and each cell has its own contact | one contact rule for all | 2017P1_Q29, 2023P2_Q6 | the same atom in fcc and bcc | no |

## From JEE Main papers (46)

All 207 stored inorganic JEE Main questions of 2020-26 were read. Most are plain recall. These 46 rules are not in the lists above. Main is easier
than Advanced, so use them **together with another rule** (as look-alikes or as one statement), not alone. In the question column M, E, 1 and 2 are the
shift. The stored Main keys were not compared with official ones. "Our code": yes 6, partly 20, no 20.

| Rule | Tempting mistake | Real question | Try also (not checked) | Our code |
|---|---|---|---|---|
| Low-spin d³, d⁴, d⁵, d⁶ have 3, 2, 1, 0 unpaired: Cr³⁺ > Mn³⁺ > Fe³⁺ > Co³⁺ | more d electrons, more unpaired | 2026 22Jan-M Q51 | Ru, Os, Rh ions | yes |
| In tetrahedral complexes count e and t₂: Co²⁺ in [CoCl₄]²⁻ is e⁴t₂³; a d⁶ ion with 4 unpaired can be octahedral or tetrahedral, with different stabilisation | use the octahedral filling | 2023 24Jan-M Q51, 2020 2Sep-M Q10 | [NiCl₄]²⁻, [FeCl₄]⁻, [MnCl₄]²⁻ | partly |
| For the same metal the splitting is [CoCl₄]²⁻ > [CoBr₄]²⁻ > [CoI₄]²⁻ | the bigger ligand splits more | 2026 23Jan-M Q59 | [NiX₄]²⁻, [FeX₆]³⁻ | partly |
| Ni²⁺ with dimethylglyoxime is square planar and diamagnetic | Ni²⁺ always has 2 unpaired | 2026 23Jan-M Q63 | [Ni(CN)₄]²⁻, [Ni(NH₃)₆]²⁺ | partly |
| K₃[Cu(CN)₄] is diamagnetic, K₂[Cu(CN)₄] is not | both are Cu²⁺ | 2022 26Jul-E Q11 | the counter-ions fix the oxidation state: K₃ or K₄[Fe(CN)₆] | yes |
| Al³⁺ is octahedral [Al(H₂O)₆]³⁺ in acid and tetrahedral [Al(OH)₄]⁻ in alkali | tetrahedral in both | 2024 30Jan-M Q48, 2022 27Jul-E Q24 | Zn²⁺, Be²⁺ | partly |
| Mohr's salt and alum are double salts; K₄[Fe(CN)₆] and [Cu(NH₃)₄]SO₄ are complexes | all are complexes | 2023 1Feb-M Q42 | carnallite | no |
| BF₃ is sp² and a Lewis acid, NF₃ is sp³ and a Lewis base | same type EF₃, so same shape | 2026 22Jan-M Q68 | BCl₃ and PCl₃, AlCl₃ and NCl₃ | yes |
| Only N₂ and O₂²⁻ are diamagnetic among the N₂ and O₂ ions; N₂²⁻ is paramagnetic | an even number of electrons means diamagnetic | 2022 25Jul-M Q20 | B₂, C₂²⁻, F₂, O₂²⁺ | partly |
| Losing an electron strengthens NO and O₂ and weakens N₂, C₂ and B₂ | losing an electron always weakens | 2022 25Jun-M Q31 | CO, F₂, O₂⁻ | partly |
| SF₄ has two bond lengths; BF₄⁻, SiF₄ and XeF₄ have one | XeF₄ differs because of its lone pairs | 2026 28Jan-M Q60 | PCl₅, ClF₃, BrF₅ | partly |
| H₂O₂, SF₄, XeO₃ are not planar; XeF₄, NO₃⁻, SO₃ are | few atoms, so planar | 2022 27Jul-E Q24 | ClF₃, ICl₄⁻, N₂O₄, BrF₅ | yes |
| Co₂(CO)₈ has one Co–Co bond, 2 bridging and 6 terminal CO; Mn₂(CO)₁₀ has no bridging CO | every two-metal carbonyl has bridges | 2022 24Jun-M Q55, 2023 29Jan-M Q57 | Fe₂(CO)₉ | no |
| In Mn₂O₇ each Mn is tetrahedral with an Mn–O–Mn bridge and no Mn–Mn bond | octahedral, or a metal–metal bond | 2023 1Feb-M Q33 | Cr₂O₇²⁻, Cl₂O₇ | no |
| B₂H₆ has two 3-centre bonds and four ordinary ones, and is not planar | four 3-centre bonds | 2022 24Jun-M Q38 | Al₂Cl₆, Al₂(CH₃)₆ | no |
| An oxoacid of P reduces Ag⁺ only with a P–H bond: H₄P₂O₅ does, H₄P₂O₇ and H₄P₂O₆ do not | a lower oxidation state is enough | 2023 24Jan-M Q47 | H₃PO₂, H₃PO₃ | partly |
| cis-[PtCl₂(en)₂]²⁺ is chiral, the trans form is not | trans, or every en complex | 2023 29Jan-M Q45 | [Co(en)₃]³⁺, [Cr(ox)₂Cl₂]³⁻ | yes |
| In fac-MA₃B₃ every B–M–B angle is 90°, in mer there are 90° and 180° | both in each | 2023 30Jan-E Q38 | [Cr(H₂O)₃Cl₃] | partly |
| Square planar M(abcd) has 3 geometrical isomers | 2, cis and trans | 2026 28Jan-M Q73 | [Pt(NH₃)(py)ClBr] | yes |
| Only the ion outside the bracket precipitates: [Co(NH₃)₅SO₄]Br gives AgBr, [Co(NH₃)₅Br]SO₄ gives BaSO₄ | both give both | 2023 30Jan-E Q50 | [Cr(H₂O)₅Cl]Cl₂, [Pt(NH₃)₄Cl₂]Br₂ | partly |
| Cu²⁺ with excess CN⁻ becomes [Cu(CN)₄]³⁻, and H₂S then gives no CuS | CuS always precipitates | 2026 22Jan-M Q58 | Cd²⁺ with CN⁻ does give CdS | partly |
| LiNO₃ gives Li₂O, NO₂ and O₂ on heating | LiNO₂ and O₂, as NaNO₃ | 2023 30Jan-E Q31 | Mg(NO₃)₂, KNO₃ | partly |
| (NH₄)₂Cr₂O₇, NaN₃ and NH₄NO₂ give N₂ on heating, Pb(NO₃)₂ gives NO₂ and O₂ | every nitrogen salt gives N₂ | 2020 2Sep-M Q5 | NH₄NO₃, Ba(N₃)₂, AgNO₃ | partly |
| I₂ with concentrated HNO₃ gives HIO₃ and NO₂ | HIO₄, or HI | 2022 28Jul-E Q7 | S₈, P₄ and C with the same acid | partly |
| BF₃ with NaH gives B₂H₆; with N(CH₃)₃ boron becomes tetrahedral | boron stays planar | 2022 25Jul-M Q10 | BF₃ with NH₃, F⁻ | partly |
| Br₂ with excess F₂ gives BrF₅, which hydrolyses to bromate | BrF, and hypobromite | 2022 25Jul-M Q11 | I₂ and Cl₂ with excess F₂ | partly |
| BeO with NH₃ and HF gives (NH₄)₂BeF₄, which gives BeF₂ on heating | NH₄BeF₃, or BeF₂ directly | 2023 24Jan-M Q32 | none yet | partly |
| The bead in the borax test is a metaborate: Cu(BO₂)₂, Co(BO₂)₂ | the metal oxide | 2023 29Jan-M Q35, 2022 29Jul-E Q9 | Cr, Ni, Fe, Mn beads | no |
| MnO₄⁻ takes S₂O₃²⁻ to SO₄²⁻ in neutral medium; with H₂O₂ in alkali Mn stops at +4 | S and Mn²⁺, as in acid | 2022 27Jul-E Q9, 2022 27Jul-E Q23 | SO₃²⁻, NO₂⁻ | partly |
| Fused chromite gives soluble Na₂CrO₄ and insoluble Fe₂O₃ | Cr₂O₃ is the solid | 2025 29Jan-1 Q20 | MnO₂ with KOH gives K₂MnO₄ first (2025 24Jan-1 Q10) | partly |
| NaBr, KI and NaNO₃ give coloured vapours with hot concentrated H₂SO₄, CaF₂ does not | HF is counted | 2024 31Jan-M Q54 | NaCl, K₂Cr₂O₇ with NaCl | no |
| First ionisation: Al < Mg < S < P | rises evenly along the period | 2022 27Jul-E Q6, 2026 23Jan-M Q53 | Be > B, N > O | no |
| Cl has a more negative electron gain enthalpy than F | F, the most electronegative | 2025 29Jan-1 Q2 | S against O, P against N | no |
| Bond energy Cl₂ > Br₂ > F₂ > I₂ | F₂ is strongest | 2023 29Jan-M Q42 | O–O against S–S | no |
| Density Li < K < Na < Rb < Cs | rises evenly | 2022 25Jul-M Q9 | none yet | no |
| Boiling points in group 15: PH₃ is lowest, not NH₃ | rises evenly from NH₃ | 2026 22Jan-M Q64, 2026 28Jan-M Q61 | H₂S, HCl | no |
| Sr²⁺ moves faster in water than Be²⁺, because small ions are more hydrated | the smallest ion moves fastest | 2022 25Jun-M Q36 | Li⁺ against Cs⁺ | no |
| LiF is sparingly soluble because of its lattice energy, though Li⁺ is hydrated most | Li⁺ is hydrated least | 2022 26Jul-E Q9 | CsI, MgF₂, BeSO₄ | no |
| Mn²⁺ has the least negative hydration enthalpy of Cr²⁺, Mn²⁺, Fe²⁺, Co²⁺ | changes evenly | 2022 29Jul-E Q10 | Ca²⁺, Zn²⁺ | no |
| Ce⁴⁺ is a strong oxidant although it has a noble-gas core; Eu²⁺ is a reductant | noble-gas core, so unreactive | 2022 25Jun-M Q38, 2025 24Jan-1 Q1 | Tb⁴⁺, Yb²⁺, Sm²⁺ | no |
| V²⁺ and Cr²⁺ give H₂ from dilute acid, Mn²⁺ and Co²⁺ do not | all M²⁺ ions alike | 2023 29Jan-M Q39 | Ti³⁺, Fe²⁺ | no |
| Covalent character: CuCl > NaCl, SnCl₄ > SnCl₂, KI > KF | size of the cation alone decides | 2023 24Jan-M Q50 | AgCl against KCl, PbCl₄ against PbCl₂ | no |
| Electronegativity in group 13: B > Tl > In > Ga > Al | falls evenly | 2026 23Jan-M Q69 | Ga against Al | no |
| NO, N₂O and CO are neutral; As₂O₃, SnO₂, PbO₂ and V₂O₅ are amphoteric | every non-metal oxide is acidic | 2021 17Mar-E Q36, 2022 24Jun-M Q34, 2024 31Jan-M Q35, 2025 28Jan-2 Q1 | N₂O₃, GeO₂, Sb₂O₃ | no |
| SO₂ is both an oxidant and a reductant | only one of them | 2025 23Jan-1 Q7 | HNO₂, H₂O₂, H₂SO₃ | partly |
| CdS and PbCrO₄ are yellow, cold ZnS is white, PbS and CuS are black | ZnS is yellow | 2025 28Jan-2 Q3 | ZnO (yellow when hot), PbI₂, AgI | no |

## Other species confirmed for these rules (35)

Checked by Claude at the author's request (trusted sources, JEE and NCERT first), 2027-01-01. Most web pages were read through search
results. "Our code" compares the engine's own answer.

| Species | Confirmed | Source | Our code |
|---|---|---|---|
| [Cu(CN)₄]³⁻ | tetrahedral (d¹⁰) | JEE Advanced 2021 P2 Q5 | agrees |
| [Cu(NH₃)₄]²⁺ | square planar | JEE Advanced 2014 P1 Q34 | agrees (fixed 2027-01-01; it said tetrahedral) |
| [Co(NH₃)₆]³⁺ | octahedral, diamagnetic | [NCERT 12, coordination](https://sathee.iitk.ac.in/sathee-jee/ncert-books/jee-ncert-books/jee-nb-che-12/chem-12-unit-9-coordination-compounds/) | agrees |
| [Mn(CN)₆]³⁻ | low spin, 2 unpaired | [NCERT 12, coordination](https://sathee.iitk.ac.in/sathee-jee/ncert-books/jee-ncert-books/jee-nb-che-12/chem-12-unit-9-coordination-compounds/) | agrees |
| [Fe(CN)₆]³⁻ | low spin, 1 unpaired | [NCERT 12, coordination](https://sathee.iitk.ac.in/sathee-jee/ncert-books/jee-ncert-books/jee-nb-che-12/chem-12-unit-9-coordination-compounds/) | agrees |
| [Co(C₂O₄)₃]³⁻ | diamagnetic | [NCERT 12, coordination](https://sathee.iitk.ac.in/sathee-jee/ncert-books/jee-ncert-books/jee-nb-che-12/chem-12-unit-9-coordination-compounds/) | agrees |
| KMnO₄ | diamagnetic | JEE Advanced 2019 P1 Q9 | agrees |
| [Pt(en)Cl₂] | no cis and trans | same type as [Pt(en)(SCN)₂], JEE Advanced 2023 P2 Q5 | not tried |
| [Cr(en)(NH₃)₂Br₂]⁺ | 3 geometrical isomers | same type as JEE Advanced 2020 P1 Q10 (its key needs 3; one coaching site says 2) | agrees |
| [Co(C₂O₄)(NH₃)₂Cl₂]⁻ | 3 geometrical isomers | same type, JEE Advanced 2020 P1 Q10 | agrees |
| H₄P₂O₇ | 4 acidic hydrogens | JEE Advanced 2025 P2 Q6 (no P–H bond) | does not compute it |
| H₄P₂O₅ | 2 acidic hydrogens | JEE Main 26 Jul 2022 Evening Q21 | does not compute it |
| B₂ | paramagnetic | approved before; JEE Main papers on MO | agrees |
| C₂ | diamagnetic | approved before; JEE Main papers on MO | agrees |
| N₂ | diamagnetic, bond order 3 | approved before; JEE Main papers on MO | agrees |
| NO | paramagnetic, bond order 2.5 | JEE Main 9 Jan 2019 Shift 2, Q34 ([copy](https://cracku.in/34-in-which-of-the-following-processes-the-bond-order-x-nta-jee-main-9-jan-2019-shift-2)) | agrees |
| O₂⁺ | paramagnetic, bond order 2.5 | JEE Main papers on MO, read on a solutions site | does not compute it |
| [NiBr₄]²⁻ | tetrahedral | [Wikipedia](https://en.wikipedia.org/wiki/Tetrabromonickelate) | agrees |
| [AuCl₄]⁻ | square planar | [crystal structure](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC2960475/) | agrees |
| [Zn(CN)₄]²⁻ | tetrahedral | [crystal structure](https://www.degruyterbrill.com/document/doi/10.1515/znb-2019-0159/pdf) | agrees |
| [Mn(CN)₆]⁴⁻ | low spin, 1 unpaired | [journal paper](https://par.nsf.gov/servlets/purl/10057206) | agrees |
| [OsCl₆]²⁻ | low spin, paramagnetic. Do not ask the moment: the measured one is unusually small | [Wikipedia](https://en.wikipedia.org/wiki/Sodium_hexachloroosmate) | agrees |
| [RhCl₆]³⁻ | low spin, no unpaired electrons | [Wikipedia](https://en.wikipedia.org/wiki/Transition_metal_chloride_complex) | agrees |
| [Co(H₂O)₆]³⁺ | low spin | [paper](https://arxiv.org/pdf/physics/0212010) | agrees |
| AlCl₄⁻ | tetrahedral | [Wikipedia](https://en.wikipedia.org/wiki/Tetrachloroaluminate) | agrees |
| SeF₄ | see-saw (single molecule) | [paper](https://par.nsf.gov/servlets/purl/10470686) | agrees |
| TeCl₄ | see-saw (single molecule; the solid differs) | [paper](https://par.nsf.gov/servlets/purl/10470686) | agrees |
| KrF₂ | linear | [Wikipedia](https://en.wikipedia.org/wiki/Krypton_difluoride) | agrees |
| IBr₂⁻ | linear (178°) | [crystal structure](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC3435755/) | agrees |
| [XeF₅]⁻ | pentagonal planar, 2 lone pairs | [Wikipedia](https://en.wikipedia.org/wiki/Pentagonal_planar_molecular_geometry) | does not compute it |
| [SbF₅]²⁻ | square pyramidal | [Materials Project](https://www.osti.gov/biblio/1280914) | agrees |
| [V(CO)₆]⁻ | V is −1, octahedral | [Wikipedia](https://en.wikipedia.org/wiki/Vanadium_hexacarbonyl) | agrees |
| [Mn(CO)₅]⁻ | Mn is −1. Shape not confirmed | from the charge: CO is neutral | does not take 5 ligands |
| [AgF₄]⁻ | square planar, diamagnetic (Ag³⁺) | [review](https://pmc.ncbi.nlm.nih.gov/articles/PMC9298700) | agrees |
| Cr²⁺ in air | goes to Cr³⁺ | [Wikipedia](https://en.wikipedia.org/wiki/Chromium_compounds) | not tried |

Approved before, usable for these rules too: [PdCl₄]²⁻, ICl₄⁻, PCl₅, XeF₄, SF₆, CO₂, CS₂, K₂Cr₂O₇, CrO₂Cl₂.

**Undecided:**

| Species | Why |
|---|---|
| [NiF₆]²⁻ | Is it diamagnetic? Only homework sites say so, but they all agree, and **our code says 4 unpaired electrons: probably a mistake in the code** |
| [Cd(CN)₄]²⁻ | no source states its shape directly |
| [Ag(NH₃)₂]⁺ | linear by every teaching site, but some of them also give a wrong hybridisation; no better source found |
| VO₄³⁻ | only inferred from d⁰ |

**Refused:** NiCl₂(PPh₃)₂. It exists in both forms, tetrahedral (paramagnetic) and square planar (diamagnetic), so a question on its shape has
two right answers. Our code gives only the square planar one ([Wikipedia](https://en.wikipedia.org/wiki/Dichlorobis(triphenylphosphine)nickel(II))).

## Doubtful, not to be used yet

| Rule | Real question | Why doubtful |
|---|---|---|
| PCl₅ ionises to [PCl₄]⁺[PCl₆]⁻ in polar solvents, so fluorination gives [PCl₄]⁺[PCl₄F₂]⁻ | 2024P2_Q4 | the stored solution names other fluorinated ions than this rule |
| N₂O₃ has no bridging oxygen in its usual form (O=N–NO₂); N₂O₅ has one | 2018P2_Q5 | the stored key (6) is not explained clearly: its own solution counts N₂O₃ both ways |

## Stored answer keys that were wrong

Found on 2027-01-01 while writing rules from the last 53 questions.

| Question | Stored | Right answer | Checked against |
|---|---|---|---|
| 2021P1_Q16 | A, B, C | A, B (Ag⁺ with NaOH gives brown Ag₂O) | official final key |
| 2022P2_Q15 | D (75 %) | B (35 %); own calculation 34 % | official final key |
| 2022P2_Q4 | 2 | 2, 4 or 6 all accepted | official final key |
| 2018P1_Q3 | A, B, C, D | A, B, C (N–N is weaker than P–P) | several solution sites, NCERT |
| 2015P2_Q25 | 5 | 6; the first ion is [Co(en)₂Cl₂]⁺, one en was missing in our text | several solution sites |
| 2014P2_Q27 | D (3 gases) | C (2: Xe and O₂) | IIT Kanpur's SATHEE and others |
| 2014P1_Q31 | 6 | 6 or 7 | several solution sites |
| 2024P2_Q12 | 3 | 5 (4 also reported); still left out of tests | solution sites only |
| 2024P2_Q17 | 1 | 3; still left out of tests | solution sites; the formula from a [titration note](https://www.metrohm.com/en/applications/ab-application-bulletins/ab-011.html) |
| 2019P2_Q7 | A, C | three are right: 3:1 mixture, Au +3, yellow from NOCl and Cl₂. Our text has no options, so the letters are not corrected | several solution sites |

Official final keys were compared for 2021 (both papers) and 2022 paper 2 only. Organic keys there are wrong too: 2021P1_Q1 (B), Q6 (3.20 or
3.90), Q11 (C, D), 2021P2_Q1 (A, B), 2022P2_Q6 (2). They were corrected on 2027-01-02, with
all other wrong keys of 2012-25: see `docs/jee_key_check_2027-01-02.md`.

## Still to do

- Compare every other stored paper with the official final key.
- Confirm the species under "Try also" in the newer rules.
