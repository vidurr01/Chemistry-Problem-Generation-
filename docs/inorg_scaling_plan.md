# Scaling inorganic to thousands and more (written 2027-01-01, NOT approved yet)

**Goal (the author):** thousands to lakhs of questions at JEE Advanced level.
**Checked against:** the 75 inorganic questions of JEE Advanced 2019-25, sorted by hand by Claude (approximate).

## What the counts say

**1. We use one kind of trap; the real papers use eleven** (the author's idea: look at how JEE Advanced does it). All 167 stored
inorganic questions of 2012-25, sorted by hand by Claude (`outputs/jee_adv_inorganic_traps_2012_2025.json`, approximate):

| Kind of trap | Questions | Example from a real paper | Do we make it? |
|---|---|---|---|
| A tempting wrong product | 30 | Galena + HNO3 gives NO, not NO2 (2022) | **Yes, this is all we make** |
| Look-alike species where the usual rule fails | 21 | Ni(CO)4 is tetrahedral, [PtCl4]2- is square planar (2023) | No, but the engine computes it |
| Near-true statement, one detail changed | 21 | H3PO3 "is monobasic" (2021) | No. The 41 exceptions fit here |
| Conditions decide the product | 12 | KMnO4 + I- in neutral medium gives IO3-, not I2 (2025) | A few |
| Similar precipitates, colours, solubilities | 12 | PbCl2 dissolves in hot water, AgCl in NH3 (2020) | No |
| Hidden structure: bonds, lone pairs, atoms per molecule | 11 | 1 mole of sulphur is S8 (2019) | No |
| Isomers or angles missed when counting | 11 | [Pt(NH3)4Cl2]Br2: ionisation isomers too (2021) | No, but the engine counts isomers |
| Solids: wrong contact, void or atom count | 11 | Atoms touch along the body diagonal (2022) | No |
| Amounts: wrong n-factor or mole ratio | 7 | PbS self-reduction, kg of Pb per kg of O2 (2018) | No |
| Exception to a trend | 6 | Ga is smaller than Al (2016) | No. Some exceptions fit here |
| Unusual oxidation state | 4 | Cu is +3 in [CuF6]3- (2021) | No, but the engine computes it |
| No clear trap | 21 | | |

Reaction traps of our present kind stay limited: the last review gave 10 approved from 104 reactions, so perhaps 50 to 60 in all.
**The growth is in the other ten kinds.** One checked rule ("d8 Pt is square planar") makes many traps, one checked reaction only
one. How many, is measured in step 2, not guessed here.

**2. The largest part of the real paper needs no reaction, and we do not make it.**

| Real questions (75) | Count | Can our code mark it today? |
|---|---|---|
| Complexes: geometry, magnetism, isomers, electron count, colour | 13 | Mostly: the engine computes geometry, spin, moment, isomers |
| Molecules: shape, bonds, octet, MO | 11 | Partly |
| Solids: unit cell, packing, formula | 5 | Packing is in the physical engine, not in inorganic |
| Periodic trends | 1 | No |
| One reaction, or separate ones | 20 | Product and properties: yes. Amounts: not yet |
| Linked reactions | 12 | Same |
| Facts about processes and tests | 13 | No. The 41 approved exceptions could do part of it |

**3. What we have to build on**

| Source | Size |
|---|---|
| Usable reactions | 316, of which the source equation of 243 can be balanced by code |
| Species with approved facts | 217, with 658 facts |
| Simple one-ligand complexes of 14 common 3d ions | 168 of 168 computed by the engine; mixed ligands and isomers give many more |
| Approved exceptions | 41, used nowhere yet |

**4. A warning from our own past.** "How many species in this list" questions were tried in November: Granite solved 8 of 8, so they
were switched off as plain recall. Real papers ask the same thing but with unusual species, and students do badly (2023 P2 Q9: 6.8 %
full marks). So this type must prove itself on the ladder before we make many.

**5. Cost.** One question now costs about 4 cents up to the writing, almost all of it Gemini. With the review, the ladder, the
solution and the rejected drafts, 10 to 25 cents per accepted question is a fair guess. That is Rs 9,000 to 22,000 for 1,000
questions and **Rs 9 to 22 lakh for one lakh**. So one Gemini design has to serve many questions.

**6. What counts as a different question.** Changing numbers, letters or the order of options is not a new question. We count
**ideas**: the trap or rule, what is asked, and the setting. A lakh of questions will need many versions of each idea. I do not
know yet how many good ideas there are; step 5 measures it.

## The plan

| Step | What | Why in this order | Done when |
|---|---|---|---|
| 1 | Run one question of today's build through **all** stages, ladder included | Nothing since the changes has been through the whole pipeline | We know where it fails. **Needs the new OpenRouter key** (Granite) |
| 2 | **Complexes and molecules without a reaction**. Built 2027-01-01 as lists where the usual rule fails; not yet tried | The largest missing part (24 of 75), and the engine already computes most of it | 10 questions tried: Granite fails at least half, and all keys are right |
| 3 | **Amounts from the balanced equation**, where the wrong product gives a wrong number | 20 of the 75 have a number as answer, and two of the four hardest are of this kind | The same test |
| 4 | **Exceptions as statements** (the 41), mixed with computed ones | Ends the "shape of NH3" options; covers part of the facts group | The same test |
| 4b | **Salt analysis tests**: which precipitate, colour or solubility. Needs a small table of tests, each confirmed in a source | 12 of the 167 real questions, and 5 rules are waiting for it | The same test |
| 4c | **Solids**: voids, packing, formula. The physical engine already has the packing formulas; to be reused, not rewritten | 11 of the 167 real questions | The same test |
| 5 | **More traps, taken from the real papers** (see below) | Goes on beside steps 2 to 4 | Counted per kind |
| 6 | Grow in stages: 10, then 100, then 1,000, then more | A mistake is cheap at 10 and very dear at a lakh | Each stage passes the check below |

**How step 5 finds more traps (the author's method).** Done for the stored papers 2027-01-01: 171 rules in `docs/inorg_trap_rules.md`
(125 from 144 JEE Advanced questions, 46 from JEE Main). Next: confirm more species for each rule.
1. Take each of the 146 real questions with a trap, and the inorganic JEE Main ones we have stored, and write down the **rule** behind the
   trap in one line, not the question.
2. Look for other species or reactions where the same rule holds: "NO, not NO2" becomes "which oxide of nitrogen forms with this
   metal and this acid".
3. Confirm each rule in a trusted source (JEE and NCERT first, other trusted ones too), and check that the wrong answer is really wrong.
4. Use it with other species and another setting. The question review already refuses an old JEE question in disguise.
5. Start with the kinds that are common and that our engine can compute: look-alike species, near-true statements, isomers,
   hidden structure. Keep the mix of kinds close to the table above.

**How step 2 is kept correct without checking thousands of complexes one by one:** we check the **rules** in trusted sources (for
example: Co3+ with NH3 is low spin; d8 Pt is square planar), each once. Code then applies a confirmed rule to many complexes.
Cases where books disagree, such as Mn3+ with NH3, stay out.

## The check before each bigger stage

1. **Right:** a random sample is checked against sources. 50 checked with no mistake still allows up to about 6 % wrong; 300 with no
   mistake allows about 1 %. One lakh at 1 % would still be 1,000 wrong questions, so the sample grows with the stage.
2. **Hard:** Granite fails, as today, and the share of hard ones is compared with real papers.
3. **Like the real paper:** the mix of types is compared with the table above.
4. **Different:** new ideas per 100 questions. When this falls, we stop and add ideas instead of making more versions.

## What the author decides

- Is the order right, or should amounts (step 3) come before complexes (step 2)?
- May one idea be used for several questions with different species and numbers, and how many at most?
- Who checks the samples? Claude alone was wrong about 5 traps in the last review, so a chemist (Gauransh) should see part of them.
