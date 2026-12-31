# Handoff (2026-12-31)

**Where we are:** understanding the problem first. No paid runs and no new question generation until the three problems
below are dealt with, unless the author asks for one.

## START HERE: first thing to work on (2027-01-01)

**The problems in this file come before anything else**: before new features, ladder changes or generating questions.

1. Read "The three problems" and the Physical, Organic and Inorganic sections below.
2. Agree with the author which problem to fix first ("Suggested order" is only a proposal).
3. Fix and test on data we already have. No paid runs unless the author asks.

## The three problems

1. **Our chemistry facts and rules are not reliable enough, and corrections do not reach every question type.**
2. **Nothing checks the question itself** (is it true, complete, with one reading?). Almost every check asks only whether
   the answer matches our key.
3. **Too few sources of real difficulty**, so the designer falls back on recall or on routine steps.

## How each subject is affected

Numbers are from the 138-question set (`data/generated_questions_138/`). Levels are **AI ratings** (one Claude review),
not expert marks.

| | Physical | Organic | Inorganic |
|---|---|---|---|
| Questions | 41 | 39 | 58 |
| Marked wrong | 5 (12 %) | 2 (5 %) | 3 (5 %) |
| Rated Advanced (of those with a level) | 7 of 36 | 1 of 35 | 14 of 39 |
| 1. Unreliable facts | Minor | **Main problem** | **Serious** |
| 2. Question not checked | **Main problem** | Yes | Yes |
| 3. Little real difficulty | Traps exist, wrong kind | **Severe** | **Severe** |

### All subjects
- The solution check marked **138 of 138** questions "verified", including all 10 wrong ones. It compares the solution with
  our key, not with the truth.
- In 9 of the 10 wrong questions, a ladder model agreed with our key.

### Physical

**Wrong questions (5 of 41). None came from a wrong formula in the engine.**

| Question | What is wrong |
|---|---|
| `GEN_20261124T101359` | Needs the NO gas concentration, but the gas volume is never given |
| `GEN_20261125T025814` | Does not say at which temperature the initial pressure was measured |
| `GEN_20261125T133759` | Assumes the van der Waals critical relation without saying so |
| `GEN_20261125T204811` | Volumes contradict: "remaining 278 mL" should be 414 mL; the buffer step is padding |
| `GEN_20261125T233850` | Rounding the osmotic pressure moves Ka from 3.70e-4 to 4.51e-4 |

Three more, outside this set, were rejected for wrong keys: K_c used as K_p (`022806`), two values of K that disagree
(`031247`), a molar mass no alkali metal has (`041311`).

**Problems found**
1. **Missing or contradictory data is not caught.** Nothing checks that every needed value is stated. There are
   checks for rounding and for some known contradictions, but each covers a narrow case and these questions passed.
2. **The answer key rests on one model.** GPT-6 Luna writes the solving program, and its way of joining the formulas is not
   checked independently. No ladder model solved 3 of the 41.
3. **Wrong kind of trap.** 308 of 311 formulas have a stored trap, but the ones read are mostly slips (unit conversion,
   dividing instead of multiplying), not a step where the obvious route fails.
4. **Hard by joining formulas, not by insight.** 3-5 formulas are drawn and joined; 25 of 41 just run the calculation
   backwards ("inverse"). None of the 5 physical questions in the 27 Nov structure study had an insight step.
5. **The shortcut check can be skipped.** If its test program does not run, the question passes unchecked (3 of 11 in the
   26 Nov batch).
6. **The duplicate check has never fired** in the saved logs: it needs the same formulas and the same values.
7. **Fact questions were all easy:** 8 of 8 rated Mains medium or easier (now switched off).
8. **Wording.** 33 of 41 print powers as `mol^-1`; the prompt asks for Unicode and also forbids superscripts. Numbers are
   not JEE-like (a 46.6 mL aliquot from 358 mL). One sentence breaks off at "is (Given: ..." (`224804`).
   Real JEE examples and a JEE-wording rule were added to the prompt on 2026-12-31; not tested on new questions.

**What works:** the formulas themselves, variety (94 different formulas in 41 questions), and the only ladder labels that
followed the ratings (0.37).

### Organic

**Wrong questions (2 of 39)**

| Question | What is wrong |
|---|---|
| `GEN_20261125T185937` | T is an amino ester that should close to a six-membered lactam |
| `GEN_20261125T202925` | HBr may cleave the allyl aryl ether; AgNO2 used on a secondary bromide |

**Kept, but the review notes doubt the chemistry (10 more)**

| Doubt | Questions |
|---|---|
| "Immediate" Lucas turbidity next to a deactivating or competing group | `213928`, `220110`, `223146`, `011310`, `062053` |
| Acetylating a tertiary alcohol with acetic anhydride / pyridine | `191239`, `201723`, `205156` |
| AgNO2 giving a nitro compound from a secondary benzylic bromide | `183645` |
| Option A doubtful (no reason noted) | `180021` |

**Problems found**
1. **Rules ignore the rest of the molecule.** `core/engine/organic/props.py:137` calls every allylic or benzylic alcohol
   "immediate turbidity" whatever else is on the ring. 11 of 39 questions use an "immediate" Lucas result. Side
   reactions such as ring closing are not seen (`185937`).
2. **Known doubts are not fed back.** The notes name the same few rules again and again. The Lucas rule is still
   unchanged; whether the acetylation and AgNO2 rules were tightened has not been checked.
3. **Same reactions again and again.** Alkyl halide + AgNO2 is in 17 of 39 questions, and 17 questions carry a statement
   that a product has a nitro group. Only 55 different reactions were used, and 56 pairs of questions share 3 or more of them.
4. **Checklist statements.** The writer may only claim what code can compute: functional group (30 times), stereocentres
   (25), iodoform (18), Lucas (18), 2,4-DNP (10). Most can be judged one by one without a hard decision.
5. **Long, not hard.** 33 of 39 have 5-6 reactions, all standard. Only 1 of 35 is rated Advanced. Models usually fail at
   the start, from not knowing a reaction, not from losing track.
6. **All-or-nothing format.** 32 of 39 need all four statements right, so small gaps in knowledge look like difficulty.
7. **No question in the set asks for an amount,** as real hard organic questions often do. An "amount" format was added
   to the code on 26 Nov; its output has not been judged here.

**What works:** structures, formulas and stereocentre counts computed by RDKit, and the blind step check by GPT-6 Luna
(it caught 11 of 12 bad steps in its test).

### Inorganic

**Wrong questions (3 of 58)**

| Question | What is wrong |
|---|---|
| `GEN_20261125T224551` | Calls Al(OH)3 a monobasic acid |
| `GEN_20261125T130818` | Counts CuS as paramagnetic, which is doubtful for the real solid |
| `GEN_20261125T201945` | P4 + NaOH gives two P-containing products, so "the P-containing product" is ambiguous |

Two more were rejected earlier for the same kind of ambiguity: Cr3+ with excess NaOH, which books write in two ways
(`125739`), and HNO2, which gives two N-containing products (`131857`).

**Results by question type** (AI ratings; repeats and wrong ones counted separately)

| Type | Mains medium or easier | Mains medium-hard | Advanced | Repeats | Wrong |
|---|---|---|---|---|---|
| Species list ("how many of these are ...") | 6 | 2 | 6 | 14 | 0 |
| Hidden products (count over reactions) | 0 | 7 | 8 | 2 | 1 |
| Reaction system (products as letters) | 9 | 0 | 0 | 0 | 2 |
| Designer and writer (the new default) | 1 | 0 | 0 | 0 | 0 |

**Problems found**
1. **The engine uses simple textbook rules on real solids.** Al(OH)3 is treated as a small molecule (trigonal planar, sp2,
   monobasic). CuS, CuO, NiS and FeS get the magnetism of a free metal ion.
2. **Known mistakes are not fed back.** Al(OH)3 was flagged in the 138 review, never fixed, and came back on 2026-12-31.
3. **Do-not-ask lists are not shared.** `inorg_list.NO_HYBRID` (H2S, PH3, AsH3, SbH3, H2Se, H2Te) and
   `inorg_products.NO_SHAPE` are read only by some question types. The new default path reads neither, so it asked for the
   hybridisation of H2S and the shape of Al(OH)3.
4. **Reactions with two products containing the same element** make "the product containing X" ambiguous. This has caused
   at least 2 bad questions. A list of such reactions exists, but it is also read by only one question type.
5. **Repeats.** 16 of 58 were repeats, 14 of them species lists.
6. **Too few traps.** The concept book has 909 entries and 389 usable reactions. Only 53 have any tempting wrong product, and
   only 34 have one that changes the answer (24 different starting substances, 22 of the 34 already used). Many are
   near-duplicates (XeF6 + water three ways). About 42 more notes have exception wording; not all can become traps.
7. **One kind of trap only.** "The product is not the usual one" is behind 6 of the 21 hard real questions. We have no
   list for the others: something happens first (5), counting or convention traps (5), rare reasoning (5). See
   `docs/jee_advanced_structure_study_2026-11-27.md`.
8. **Reactions do not build on each other.** In counts, each row is judged alone. Real hard questions often use a product
   that reacts further, then ask for an amount.
9. **The ladder tests memory here.** In the write-up, most of Granite's 20 failures were missing facts or exceptions.
   Labels do not follow the ratings (0.03). GLM solved all 14 questions rated Advanced when run again.
10. **The level check is loose.** It let through all 3 test questions of 2026-12-31, none of them Advanced. In the write-up,
    33 % of real JEE Main inorganic questions pass it.
11. **Wording.** Most questions were worded by code. "The shape around the S atom" could be read two ways (fixed on
    2026-12-31). The hidden-products type still says "the geometry around the indicated element".

**The new designer-and-writer path (default since 2026-12-31): do not use for real questions yet**
- 3 test questions: 1 correct but easy (CaCO3), 1 rejected (Al(OH)3), 1 needing a fix (H2S / SO2).
- The designer gets a plain reaction chain and a list of simple properties, so it writes recall questions. Most chains have
  only 2 reactions; 473 different chains turned up in 1,500 draws.
- The writer copied the engine's internal wording ("oxoacid or oxoanion form of Y") into a question.
- About 2.5 cents a question, before the ladder.

**What works:** the blind product check by GPT-6 Luna stops many doubtful reactions before anything expensive runs, and the
hidden-products type had the best levels (8 Advanced and 7 medium-hard of 15 rated).

**To weigh up:** hidden products had the best levels, but it is one of the code-worded types now switched off. Probably its
built-in traps made the difference, not the code wording (not tested). So API writing can stay, but the designer needs
those traps, plus new kinds so they do not run out. Species lists also gave 6 of the 14 Advanced ratings, but half of them
were repeats; older docs say only hidden products reached Advanced, which came from an earlier hand grading.

**Author's decision:** keep [Co(H2O)6]3+ (low-spin although water is usually a weak ligand). It is a real exception and a good
trap, not a mistake; older docs call it "contested". Just do not overuse it.

## The ladder
- GLM-5.3-Flash and MiniMax M3 are about equally strong (35 and 36 of 49), so step 3 does not separate levels.
- One try is noisy: 27 of 102 GLM verdicts changed on a second run.
- GLM 5 tries on 48 real questions: correlation with student results 0.37, against 0.25 for one try and 0.14 for question
  length. Tells easier from harder, not four levels. The papers are older than the model, so memory may play a part.
- A wrong key makes a question look hard. Fix problems 1 and 2 before trusting any ladder.
- Wanted: Mains easy and Mains medium levels; one model per family, no family with another job in the pipeline.

## Suggested order (not started, not yet agreed)
1. One shared do-not-ask list inside the engines that every question type obeys.
2. A check on the question itself. It must first catch the 10 known wrong questions without rejecting good ones.
3. New sources of insight steps for each subject.

## State of the code (on branch `handoff-2026-12-31`, not merged into main)
- Inorganic now goes designer -> writer -> code key (`SYSTEM_SHARE`, `PRODUCTS_SHARE`, `LIST_SHARE` = 0).
  **Do not use it for real questions yet:** of 3 test questions, 1 was safe to use, 1 rejected, 1 needed fixing.
- Physical and inorganic writers see real JEE questions, for wording only.
- Rejected questions no longer use up physical formulas.
- Test results: `outputs/ladder_test_20261231/`. JEE Advanced 2026 questions: `data/jee_advanced_2026_test.json` (schemes
  written out in words by Claude; worth checking).
- `outputs/unparseable_replies.jsonl` has 129+ lines from tests; left out of the commit.
- The OpenRouter key in `.env` is rejected (401). airouter works but has no Granite, so the ladder cannot run in full.
