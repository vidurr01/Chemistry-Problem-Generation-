# New hard traps (2027-01-02): sections 1 and 2 added on the author's word ("Add all 20"), section 3 not added

Made by Claude from the 2026 paper (questions in `data/raw_papers`, results from the official report on jeeadv.ac.in) and from the older inorganic
questions that few students solved. The reactions are `jee_…` in `knowledge/inorg_condition_variants.json`. All equations were balanced by code, atoms and charges. The chemistry was checked by Claude from
memory and against the official answers where the question asks for it; Luna has not seen it. The "may take" products are Claude's reading of the
question, not recorded student answers. The results are for the whole question, not for this trap alone.

## 1. New reactions, suggested (16)

| Right product | Students may take | Balanced equation | Real question | Fully right | Wrong | Why it is missed |
|---|---|---|---|---|---|---|
| O2[PtF6] | PtF4 | PtF6 + O2 → O2[PtF6] | 2026P1_Q7 | 4.68 % | 33 % | PtF6 takes an electron from O2, it does not fluorinate |
| NCl3 | NH4Cl | NH3 + 3Cl2 → NCl3 + 3HCl | 2026P1_Q6 | 9.86 % | 30 % | with excess Cl2 ammonia is chlorinated; NH4Cl and N2 form with excess NH3 |
| ClF3 | ClF | Cl2 + 3F2 → 2ClF3 | 2026P1_Q6 | 9.86 % | 30 % | excess F2 at 573 K goes to ClF3 |
| XeF4 | XeF6 | Xe + 2F2 → XeF4 | 2026P2_Q6 | 7.17 % | 20 % | 1 : 5 at 873 K and 7 bar gives XeF4; XeF6 needs 1 : 20 and 60-70 bar |
| [Ni(NH3)6]Cl2 | [Ni(NH3)4]Cl2 | NiCl2 + 6NH3 → [Ni(NH3)6]Cl2 | 2018P1_Q6 | 0.94 % | 67 % | nickel takes six ammonia, not four as copper |
| [CoCl4]2- | [CoCl6]4- | Co2+ + 4Cl- → [CoCl4]2- | 2017P1_Q21 | 0.99 % | 13 % | excess HCl turns pink Co2+ into the blue tetrahedral complex |
| BN | B3N3H6 | B2O3 + 2NH3 → 2BN + 3H2O | 2022P2_Q11 | 1.64 % | not known | the oxide too gives boron nitride at high temperature |
| Cu3P2 | Cu | 2PH3 + 3CuSO4 → Cu3P2 + 3H2SO4 | 2022P1_Q5 | 1.78 % | 54 % | phosphine gives the phosphide, not copper |
| K2[Sn(OH)6] | K2[Sn(OH)4] | SnO2 + 2KOH + 2H2O → K2[Sn(OH)6] | 2020P2_Q10 | 4.08 % | 55 % | tin stays +4 |
| H2SO4 | SO2 | S8 + 48HNO3 → 8H2SO4 + 48NO2 + 16H2O | 2019P2_Q12 | 5.1 % | 74 % | concentrated HNO3 takes sulphur to +6 |
| Cu | CuO | 2Cu2O + Cu2S → 6Cu + SO2 | 2014P1_Q28 | 6.75 % | 88 % | self-reduction of the oxide by the sulphide |
| Cu | Cu2O | 2CuO + Cu2S → 4Cu + SO2 | 2014P1_Q28 | 6.75 % | 88 % | copper(II) oxide also gives the metal |
| Pb | PbSO4 | PbS + 2PbO → 3Pb + SO2 | 2018P2_Q6 | 8.91 % | 72 % | self-reduction without air |
| NO | NO2 | 3Cu + 8HNO3 → 3Cu(NO3)2 + 2NO + 4H2O | 2014P1_Q29 | 10.53 % | 80 % | dilute acid gives NO, concentrated NO2 |
| SnCl4 | SnCl2 | SnCl2 + 2CuCl2 → SnCl4 + 2CuCl | 2019P1_Q11 | 11.67 % | 33 % | tin(II) reduces Cu2+ only to CuCl and becomes +4 |
| H3PO4 | P4O6 | 4H3PO3 → 3H3PO4 + PH3 | 2021P2_Q6 | 14.29 % | 28 % | heating disproportionates it, it does not lose water |

## 2. Already stored, marked easy, should be hard (4)

| Right product | Students may take | Balanced equation | Real question | Fully right | Wrong | Why it is missed |
|---|---|---|---|---|---|---|
| XeO3 | XeOF4 | XeF6 + 3H2O → XeO3 + 6HF | 2026P2_Q6 | 7.17 % | 20 % | complete hydrolysis goes to XeO3 (our R335) |
| MnO4- | MnO2 | 2Mn2+ + 5S2O8^2- + 8H2O → 2MnO4- + 10SO4^2- + 16H+ | 2018P2_Q7 | 9.52 % | 62 % | peroxodisulphate takes manganese to +7 (our R218) |
| KO2 | K2O2 | K + O2 → KO2 | 2014P1_Q29 | 10.53 % | 80 % | potassium gives the superoxide, sodium the peroxide (our R185) |
| [Au(CN)2]- | [Au(CN)4]- | 4Au + 8CN- + 2H2O + O2 → 4[Au(CN)2]- + 4OH- | 2019P2_Q6 | 11.22 % | 58 % | air takes gold only to +1 (our R31) |

## 3. Left out unless the author wants them (10)

| Right product | Students may take | Real question | Fully right | Why I would leave it out |
|---|---|---|---|---|
| CaSO4·2H2O | CaSO4 | 2018P1_Q6 | 0.94 % | the trap is only the water of crystallisation |
| S | CuS | 2022P1_Q4 | 0.25 % | students fail the question for CuI2 or the amounts; "CuS" is a guess |
| [PbCl4]2- | Pb2+ | 2020P2_Q10 | 4.08 % | our stored step has another wrong product; "Pb2+" is no product |
| NO2 | NaNO2 | 2016P2_Q31 | 7.39 % | one statement of four; the question turns on N2O5 |
| [Zn(CN)4]2- | Zn(CN)2 | 2019P2_Q6 | 11.22 % | same question as gold; nothing stored tells it from Zn(CN)2 |
| SnCl3- | [SnCl6]2- | 2019P1_Q11 | 11.67 % | the wrong product is a guess |
| CrO5 | Cr3+ | 2020P2_Q4 | 14.04 % | students fail the structure (single bonds), not the product |
| KIO3 | I2 | 2014P1_Q33 | 14.81 % | asked directly in 2025 (P1 Q3), 45 % were right: not hard |
| FeSiO3 | CuSiO3 | 2021P1_Q15 | 13.03 % | one statement of four |
| S | SO42- | 2023P2_Q8 | 18.63 % | only 5 % answered wrongly, most skipped it |

## Notes

- Hard questions without a reaction (isomers, hybridisation, solids, orbital energies) are not here: they are true/false pairs or counts.
- 2026P2_Q6 goes Xe → XeF4 → XeF6 → XeO3. Our long sequence XeF4 → XeF6 → XeO3 → Na[HXeO4] joined two of its steps, so it is no longer offered.
- Traps of one real question never stand together in one of ours.
