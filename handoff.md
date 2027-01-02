# Handoff (updated 2027-01-02)

**The goal:** thousands to lakhs of JEE Advanced level chemistry questions, made by the pipeline itself.
**Where we are:** improving **inorganic** first, one change at a time. Committed on branch `handoff-2026-12-31` on
2027-01-02, not merged into main.

## START HERE

**Levels wanted (the author, 2027-01-02):** Easy Advanced questions are good enough to keep; Medium and Hard Advanced are the goal. Difficulty before variety.

**Stages of inorganic now (2027-01-02, evening; this table is the newest, parts below are older):**

| Stage | State |
|---|---|
| 1 pick, product check | **Done.** Last real run: 8 of 10 picks usable. Later: more hard traps (20 added 2027-01-02, 46 in all) |
| 2 design, 3 write | **Long amount questions: working**, 3 of 3 finished with right keys; one Medium Advanced, two Hard Mains/Easy Advanced (Claude's reading, 3 questions only). **Two-route questions:** 2 of 2 finished with right keys, Hard Mains/Easy Advanced. **Option questions:** old kind Mains level; new kind "options" (every option a reaction): since the memory was added no longer on the same metals (5 questions in all, 1 Mains, 4 Hard Mains/Easy Advanced) |
| 4 review | Built, not good enough: finds 7 of 10 known wrong questions. Not run on the new long questions |
| 5 level check, ladder | **Not done:** calls easy questions hard. Next in line, not started |
| 6 solution | Built, but its check passed all 10 known wrong questions |
| All stages together | No question has gone through since the changes |

**In short (older):** the inorganic pipeline can now make four kinds of question. They are built and pass the tests (full run of 763 before all exceptions were added; only the inorganic tests after that), but **none has gone through the whole pipeline with real models yet, so nobody knows if they are hard enough.**

| Kind of question | Built on | How to make it | State |
|---|---|---|---|
| Reactions ("which product forms", or statements about the products) | 27 traps, 68 chains or single reactions | default | Stages 1 to 3 tried by hand with real models on an older version: medium at best |
| Lists of complexes and molecules ("how many are ...") | 78 traps (a species where the usual rule is wrong for one property), 128 species | `INORG_ONLY=list` | New 2027-01-01. Not tried with real models |
| Statements ("which are correct") | 194 rules, each a true statement and its tempting false version | `INORG_ONLY=statements` | New 2027-01-01. Not tried with real models |
| Linked steps (an amount or a property at the end) | 290 steps, 252 paths, 41 kinds of thing to ask | on: 25 % of draws; `INORG_ONLY=linked` for only these | New 2027-01-02. Only stage 1 tried with real models |

Lists and statements are made wholly by code (no model writes them or their key) and are **off by default** until the ladder shows they are hard.

### Where we stopped (2027-01-02, night) and what is next
1. **The ladder is the next job (the author): it mainly needs better models.** Not started. Start free: compare the saved ladder answers with the results of real students
   (now on about 380 stored questions, 136 before), then suggest models; any test with them is paid, ask first. See "Replacing Granite" and "The ladder".
2. **The two-route question works but is not harder yet** (first test, two questions). Next idea: see "Two routes from one sample". Short trial: `outputs/trial_scripts/quick_two_routes.py`
   from the project folder, about $0.06, ask first.
3. **Is Gemini the right designer? (the author, 2027-01-02: "gemini is just bad at this", never liked its output.)** To think about later. What the runs show: it broke a rule in 9 of
   15 option sets until it chose from ready ones; it takes plain ratios and first products where harder questions are on its list; its own "why hard" is often wrong. Not
   known: whether another model does better, none was tried as designer on the same material. A fair test: the same pairs and sequences to two or three models, paid, ask first.
4. Later: more hard traps from books, then option and long questions in larger numbers; the review (stage 4) and solution check (stage 6).
- Credit: by Claude's tally about $2.2 of the $4.86 left (not checked with OpenRouter). The key expires 9 January 2027.

- Full test suite before the commit of 2027-01-02: all 837 tests pass. Two groups failed first and were corrected: 14 values of the new substances were missing in the approved facts
  (added as pending, so no question may state them until they are approved), and a drawing test needed more draws for 45 hard traps.
- Committed and pushed to `handoff-2026-12-31`, not merged into main.

### Next steps before that (older; Claude's suggestion)
1. **Try the new kinds on the ladder:** about 10 lists and 10 statement questions. Costs a little, so ask first. Target: Granite fails at least
   half. The new OpenRouter key works (2027-01-02, free check only): about **$4.86** left, expires 9 January 2027.
2. Compare the stored JEE papers with the official final answer keys: **done 2027-01-02, wrong keys
   corrected**. See "Wrong answer keys" below. Saved results can be marked again for free; this is not done yet.
3. **One reaction question through all stages**, ladder included.
4. Then the rest of `docs/inorg_scaling_plan.md` (written by Claude, not yet approved as a whole): amounts from equations, the 41 approved
   exceptions as statements, more species per rule.

### Waiting for the author
- May the copied 2025 paper 2 questions be dropped, and the saved results be marked again with the right keys (free)?
- What to do about Granite (see "Replacing Granite").
- Facts: nothing waits any more, see problem 1.
- The three questions at the end of `docs/inorg_scaling_plan.md` (order, versions per idea, who checks samples).
- Claude does not commit unless asked.

### Inorganic: 11 open problems and 7 fixed or improved, by stage (2027-01-02)
Stages: 1 pick reactions and check products, 2 design, 3 write, 4 review, 5 level check and ladder, 6 solution (written only for a question that
passed the ladder). The count joins problems described in different places below; details are there. 1, 7, 8, 13 and 18 are fixed, 11 and 12 are improved: **stage 1 is done as far as it goes without books.**
**How we work now (the author, 2027-01-02):** stage 1 first, one problem at a time. After each fix a free code run, then a real stage 1 run with
the paid key, to see if the fix helps. **No paid run until the author is satisfied that the design matches JEE Advanced** (the author, 2027-01-02).

| No. | Stage | Open problem |
|---|---|---|
| 1 | 1 | **Done 2027-01-02:** 570 of the approved facts were checked by an expert (the author said so; no name or date given). The 126 values that waited were checked by Claude in web search results and JEE papers, not by an expert: 59 approved, 12 rejected, 55 stay unused (solids whose spin is unclear, average oxidation states, organic species, hybridisations on which books differ). Each has its source in `knowledge/inorg_approved_facts.json` |
| 2 | 3 | No chemist has read the false statements of the statement questions (code takes them from `knowledge/inorg_statements.json`) |
| 3 | 4 | List and statement questions skip the review |
| 4 | 4 | Reviewers catch 7 of 10 known wrong questions (target 8); not shown that saved lessons stop a repeat |
| 5 | 6 | The solution check passed all 10 known wrong questions: it compares with our key, not with the truth |
| 6 | 2 | Nothing checks the design: added conditions, clues that give the trap away |
| 7 | 1 | **Fixed 2027-01-02:** the 3 known chemistry mistakes ([NiF6]2-; Cu and Fe with H2SO4 were stored backwards). Luna agreed on all 10 chains of a paid stage 1 run ($0.0015) |
| 8 | 1 | **Fixed 2027-01-02:** 28 -> 45 reaction traps, 18 of them from real JEE Advanced questions ("hard", picked twice as often; no easy one removed). 5 more JEE rules became linked steps; Luna wrote the same equation for 9 of the 10 new steps, and on the tenth (K4[Fe(CN)6] + ZnCl2) fell for the trap itself. Left out: ClO2 + O3 (Luna gives a wrong product, so the check refuses it) and the rules without a balanced equation or a second step |
| 9 | 2, 3 | Reaction questions with options are Mains level (five trial runs of 2027-01-02) |
| 10 | 1, 2, 3 | **The main kind since 2027-01-02, tried with real models (stages 1 to 3), not on the ladder:** the type "linked" asks for an amount or a property after 2 to 4 linked steps |
| 11 | 1 | **Done 2027-01-02:** 301 different traps in use (76 before), 363 of 427 reactions have a wrong product (62 of 390 before), and all 183 trap rules of real JEE papers are in the shared pool. The list: `docs/inorg_new_traps.md`. Most new ones are easy; more hard ones are to come from books, at the end |
| 12 | 1 | **Improved 2027-01-02:** a used trap is drawn less, counted over reaction and linked questions together (`trap_uses`). Questions whose every trap was used before, average of 6 trials: first 20 questions 1.7 -> 0.3, first 40 9 -> 4, first 58 20 -> 17, and 12 after the new traps of problem 11 |
| 13 | 1 | **Fixed 2027-01-02:** all 134 exceptions and all 123 student mistakes of the concept book are one pool for every question type in use, easy ones with half the weight (the author). See "The exceptions". Not tried with the models that design and write |
| 14 | 5 | Granite is a weak judge; its replacement is not decided |
| 15 | 5 | The level check is loose: 33 % of real JEE Main questions pass it |
| 16 | all | No question has gone through all stages since the changes |
| 17 | 5 | List and statement questions have not been tried on the ladder |
| 18 | 5 | **Fixed 2027-01-02:** a wrong key could pass as a very hard question. If no ladder model reaches our key, the question is now held in `outputs/queue_unconfirmed_key_inorganic.json`, not accepted. Someone has to look at the held ones. Tested offline only |

### Traps per real question (2027-01-02, counted by Claude by reading, approximate)
- 42 stored JEE Advanced questions of 2012-25 turn on a reaction's product or its conditions. About 31 hold **one** trap, about 11 hold two, none three.
- The hardest are not the ones with more traps: one or two traps, then linked steps and an amount or a property. Full marks: 2022P1_Q4 0.25 %,
  2022P1_Q5 1.78 %, 2022P1_Q12 4.43 %.
- **Changed the same day (the author): one trap in most questions, two related ones in some, never three, in every question type.** Reactions: 25 %
  have two, joined only by the same element or reagent. Statements: 1 or 2 false ones (58 of 61 real multi-correct questions). Lists: 1 or 2
  species that break the usual rule (it was at least 3).
- **Two easy traps are worth one hard one (the author, 2027-01-02):** easy 0.5, hard 1, and the traps of a question add up to at least 1
  (`MIN_WEIGHT`). Reactions: an easy trap gets a second related reaction, or one of the same chapter; without one, an exception. Linked: a question with
  one easy trap always gets the m + n part. Statements: the false ones add up to 1. Before, 95 of 300 reaction picks held one easy trap only,
  now none. Of 400 picks: 177 one hard, 108 easy + hard, 99 easy + easy, 16 two hard. So about half have two traps, more than real papers
  (11 of 42); still never three. Lists are not weighed (no easy or hard mark there).
- 14 of the 32 reaction rules are not connected: most have two products with the same element, or no fact that tells right from wrong.

### For the end: more traps from JEE Advanced books (the author, 2027-01-02)
- **Not now.** First show that we can make hard questions from the traps we have (45 in the reaction questions). Then take more traps from JEE Advanced
  books, in all three subjects.
- How (Claude's suggestion): write down the **rule** behind a trap in our own words, with book and page, never the book's question text.
  Confirm each rule as now: an official JEE key or NCERT first, and mark it hard or easy.

### Stage 1: Gemini picks (the author, 2027-01-02: "not to use code and let gemini choose")
- `core/pipeline/inorg_pick.py`, on by default (`GEMINI_PICKS`). Gemini Pro sees every stored reaction with its traps, the steps for linked questions and
  the 415 facts, and picks the reactions, traps and exceptions of 10 questions in one call. Code never picks in a normal run (a test holds this); it only
  says why a pick cannot be keyed, and the reason goes back. Gives Gemini nothing usable twice, the run stops. Then Luna, design, writing as before.
- The draws in code (`draw` in `inorg_qfirst.py`, `inorg_linked.py`) are left for free trials and the kinds of `INORG_ONLY`. Everything in this file about
  shares, chances and weights of drawing holds only there; see below for the trap total.
- Where no fact tells a product from its trap, a statement may say what it is ("X is CuCl", property `identity`). The molar mass is gone.
- **Traps of a question (the author, 2027-01-02):** hard 1, easy 0.5, **exceptions count as traps**; together at least 2.5 (`MIN_TOTAL`), with at least
  one hard trap of a reaction and at least one exception. Checked on the pick and again on the written question. Statement and list questions
  (off) ask for 2 and, in statements, one hard.
- **Formats (the author: keep all four):** statements (several or one correct), numbers, "X and Y are, respectively" and, new, matching lists
  (`_match`; List-I four products by how they are made, List-II five entries). Real inorganic questions 2012-25: 96 statements, 43 numbers, 19
  "respectively", 9 matching. The last two hold no exception: their reaction traps alone must be worth 2.5 with a hard one. In both, wrong
  options are built only from right and tempting wrong products, and one product alone never gives the answer (the author: the options
  make it hard). Tested with fake replies only; the author may still remove "respectively".
  The options of "respectively" come from a Gemini Pro call of their own (`write_options`); when only they are wrong, the stem is kept.
- **Facts that give a product away are refused** (`inorg_exceptions.naming`): the same ion or complex in any salt counts. Not caught: a fact that says the
  outcome in words.
- **Three real calls of 10 picks:** usable 3, 4 and, with clearer instructions, 9 (7 after the stricter check of facts; replayed on
  `outputs/gemini_picks_raw3_20270102.json`). Luna agreed with 8 of 9. About $0.07 a call.

### First four questions after all changes (2027-01-02, stages 2 and 3 only, $0.1845, over the cap of $0.15 since four calls ran at once)
- `outputs/stage23_four_20270102.json`. Claude's reading: **not Advanced yet**: statements and matching easy/medium Mains, "respectively" and the number idea hard Mains/easy Advanced. No ladder, no review.
- Statements (nitroprusside, cobalt ammine): easy to medium. No option states a trap's wrong value, two options are unrelated facts.
- "Respectively" (P4 with SOCl2 and SO2Cl2): the best, medium to hard, good options. It is close to the idea of real questions.
- Matching (silver): lost to two wrong checks, now fixed. Formulas only, List-II in the order of List-I, key A: easy.
- Number (Cu(NO3)2, KI, chlorine water: 2.5 mol Cl2): best idea, lost to a wrong check, now fixed; no text written. Two of its three designs put chlorine water on
  the whole mixture, where CuI reacts too: wrong.
- **Fixed the same day (the author), tested with fake replies only:** at least one false option states a hard trap's wrong answer (`_lure`); exceptions share an
  element with the question and take at most half of the options, and Gemini is told to take only those the student needs the same chemistry
  for; matching needs two property entries or more; options and both lists are shuffled by code (`shuffle`); what else is in the vessel is told
  (`steps_text`), and a product is taken out before a reagent that would attack the rest. `models.SPEND.cap` counts calls still running.
- Not settled: code can only see a shared element, not whether an exception really belongs (Hg salt of sulphate with "SCN- can bridge" passes).

### Second four questions, after the five fixes (2027-01-02, stages 2 and 3, $0.172, cap $0.25 held)
- `outputs/stage23_four_b_20270102.json`. All four finished; Claude solved them by hand and all four keys are right. **The level did not go up:** chromium and xenon
  statements and Pb3O4 are easy/medium Mains, Cu(NO3)2 with chlorine water (key 4.5) hard Mains/easy Advanced. No ladder, no review.
- Why (Claude's reading): each statement is one step of recall after the species is found; the required exceptions are easy side facts and make "m + n"
  look stuck on; two texts give the trap away ("dark brown insoluble solid", "the solid formed from CuSO4 and excess KI is white").
- Not tried: Gemini's thinking level for designs is "low" (`GEMINI3_DESIGN_LEVEL`; its comment says "high" if designs are too shallow). Statements that
  join two products or two steps.

### Third run: high thinking, joined options (2027-01-02, same 4 picks, $0.3688 against a cap of $0.35)
- `outputs/stage23_four_c_20270102.json`. **One of four finished.** High thinking costs about 11 cents a design (2 before), so the cap ended the rest: Cr has a design
  without text, Cu(NO3)2 one refused design (its trap changed nothing), Pb3O4 nothing.
- Xenon, key B, C, D, solved by hand: right. Options join X and Y now; hard Mains/easy Advanced at the lower end, easy/medium Mains before.
- All levels so far are Claude's reading. **No question made after the changes has been on the ladder.**

### What went wrong (Claude's finding, 2027-01-02, from the real questions with student results; the author has not decided yet)
- 42 real inorganic questions have student results, 8 of them under 10 % full marks. Median 47 words (20 to 62); ours have 75 to 152. Of the 8, three
  (2022P1_Q4, Q5, Q12) turn on one hidden trap. None adds a side fact.
- **The text does not show that there is a trap, and every answer depends on it.** 2022P1_Q12 (4.43 %): "The treatment of galena with HNO3 produces a gas that is
  (A) paramagnetic (B) bent in geometry (C) an acidic oxide (D) colorless". Each option is one plain property, but three of four flip when NO2 is taken for NO.
- **We built the opposite:** several traps, a required exception, joined options, "m + n". Joined options were Claude's wrong diagnosis.
- **"Hard" was never measured.** It means "a JEE Advanced question used it". Of 56 hard traps in use, student results are known for 19: 6 come from questions under
  10 %, 13 from questions that over 20 % got fully right.
- **The author's answers:** long questions and more traps are fine (some real ones are long to confuse). Checked: length does not go with difficulty
  (42 questions; shorter half median 28 % full marks, longer half 31 %). Single-fact options are fine when they all depend on the trap. The ladder itself
  needs fixing: its models call easy or medium Mains questions hard.
- **Changed the same day (the author):** joined options are allowed, not required; labels by student results (`inorg_products.level`): "proven" under 20 % full marks,
  "unmeasured" (JEE Advanced, no results; still counts 1), "easy" (0.5). Of 316 traps in use 7 were proven, 35 unmeasured, 274 easy (newer numbers below). Every statement
  about a product must turn for a student who fell for a trap (`_falls` in `evaluate`). Kept: total 2.5, a hard trap, at least one exception, long questions.
- **That last check is not enough:** the easy chromium and xenon drafts from before pass it too (replayed). Claude's guess "often only one option changes" was
  wrong for them. What they lack is a trap that real students fall for. The galena question has one.
- **Official student results added (2027-01-02):** jeeadv.ac.in/reports has a table of every question. 250 stored questions of 2014 and 2016-21 (all
  three subjects) now have `performance_data`, each with its official question number and source. Our order differs from the paper in 2014, 2016 P2, 2017,
  2018 and 2019, so every question was matched by its text. Check: the partial marks show how many options are right; 79 of 80 fit our key, and the 80th
  (2016P1_Q28) has two accepted answers. Traps in use now: 27 proven (7 before), 9 unmeasured, 280 easy. None removed.
  - Not there: 2012 and 2015 have no such table, the 2013 report did not answer, 2026 has one (no 2026 questions are stored). Left out: 2019P2_Q15, Q16
    (match not sure), 2017P1_Q27 and 2020P1_Q5 (not in the real papers).
  - "Proven" is about the whole question, not the trap alone. Of the 27, 9 are known to come from questions where at least half the students answered
    wrongly. Many others are low since students skipped the question or got part marks; for NH4BF4, BN and NO the wrong answers are not known.
  - Old mistake, not changed: in 2022P1_Q15-18 the stored percentages are wrong (one says 762 %), the counts look right. The wrong-answer counts of the
    2022 several-right questions (316 each) cannot be right either. The official 2022 report would settle both.
- **True/false pairs labelled the same way (the author, 2027-01-02):** of 415, 64 are proven, 185 count 1 without results, 166 are easy (121 before; 45 more
  since 20 % or more got their question right). Gemini sees the numbers ("PROVEN: 8 % right, 90 % wrong") and is told to prefer pairs many answered wrongly.
  Of the 64, 23 come from questions at least half answered wrongly. Some proven pairs are plain facts of a hard question (pig iron, cryolite).
  Replay of the saved picks: 1, 4 and 7 of 10 usable (1, 5, 7 before). Not yet tried with a real call.
- The ladder was not touched (the author: later).
- **The ladder, from saved results (17 real inorganic questions, 3 tries):** Granite never solved 9 to 10 of them, some with 23 to 30 % full marks, and calls 32 % of easy
  Main questions hard. **GLM-5.3-flash never solved four, all under 23 % full marks** (two under 5 %) in both versions of the test. But it solves some hard ones too,
  2022P1_Q4 (0.25 %) among them, and was not tried on Main questions here. So "GLM fails" points to hard, "GLM solves it" says little.

### Fourth run: new picks with student-result labels (2027-01-02, $0.2748, cap $0.35 held)
- Gemini now picks the proven traps (8 of 10 picks named one), 5 of 10 picks usable. Of 4 questions 2 were finished, both keys right by hand, **both
  Easy/Medium Mains** (Claude's reading): silver (one right option, KEY A) and gold (several right, KEY BCD).
- Not finished: xenon (3 designs sent back), Pb3O4 (2 designs sent back, then the spending limit stopped the writing).
- **Proven traps alone do not make a question hard.** Claude's expectation was wrong. Also, the `_lure` rule asks for an option that states the wrong
  product ("X is AgOH"): that prints the trap, and the silver question has one line to check.
- **What the 122 real inorganic questions with results show** (share fully right; they are not all alike, so this is a pattern, not a proof):

| Type | Questions | Median | Under 20 % | Under 10 % |
|---|---|---|---|---|
| Number | 33 | 15.3 % | 21 | 10 |
| Several right | 48 | 10.7 % | 36 | 23 |
| One right | 35 | 35.2 % | 4 | 0 |
| Matching | 6 | 54.7 % | 1 | 1 |

  The number questions most answered wrongly either carry an amount through the chemistry or count over a list of 6 to 11 species, where one wrong
  judgement spoils the answer and no option warns the student. "Several right" is low partly since part marks do not count as fully right.
- **Changed (the author: "Make the changes"), tested with saved replies only:**
  - Gemini is shown the table above and told to prefer numbers; it still chooses. About half of the picks should be amount ("linked") questions, was a third.
    "How many of these are correct" now has 6 to 8 items (was 4 to 8). All formats stay.
  - No option "X is <formula>" of a trapped product when another property can be asked; the rule that asked for the wrong product (`_lure`) is gone.
  - Amount questions: code works out beforehand which quantities change for a student who falls for the trap (`inorg_linked.workable`) and Gemini chooses among
    them (18 to 28 kinds on the steps looked at closely; at least 3 on each of 40 sampled of 677). Takes up to 6 s on the longest.
  - The pattern holds in organic and physical too; see the carry-over table.
- Evidence: `outputs/stage123_four_d_20270102.json`, `outputs/gemini_picks_raw4_20270102.json`.

### Fifth run: number questions preferred (2027-01-02, $0.2389, cap $0.40 held)
- All 3 questions finished, none needed the limit; all keys right by hand. Levels (Claude's reading): chromium Easy/Medium Mains (ACD), phosphorus Easy/Medium
  Mains (ABC), xenon count of 7 statements Hard Mains/Easy Advanced, lower end (5).
- **No amount question was made.** All 5 amount picks of 10 were refused: two joined step ids that do not fit, three had no
  hard trap or too little worth. Of 677 stored step sequences 137 have a hard trap (127 a proven one, 21 different trapped products); Gemini is not told which. So the change that
  was expected to help most is still untested.
- Over all runs: questions of the kind "find the product, then judge its properties" come out at Mains level, whichever trap they use. The best ones were
  the Cu(NO3)2 amount question and the two counting/"respectively" ones.
- Evidence: `outputs/stage123_three_e_20270102.json`, `outputs/gemini_picks_raw5_20270102.json`.

### After the fifth run: long linked questions, nothing printed, no loose facts (the author: "Make all three", 2027-01-02)
The author on the chromium question: the options tell the answer, some have nothing to do with the question; long questions that feel hard are better.
- **Linked amount questions are the main kind** (8 of 10 picks). Gemini chooses from 135 ready sequences with a hard trap (`inorg_pick._sequences`, 95 of
  three or four steps), each listed with the facts that belong to it. It no longer joins steps by itself.
- **No option of a statement question holds the formula of a hidden product.** A trap whose only sign is the formula counts for nothing there
  (`inorg_qfirst.stated_weight`). "Respectively", "identify" and matching still list formulas: that is what they ask.
- **Facts only where they belong** (`inorg_exceptions.belonging`): about the start or a product, and no element that is not in the question. The rule "at least
  one exception" is gone (the author); 2.5 in total and a hard trap stay. All 415 pairs stay in the pool.
- **Linked questions still need their three statements P, Q, R:** no stored sequence has reaction traps worth more than 2.
- "Belongs" is judged by elements only: for a copper sequence from Cu2S a fact on sulphur acids still passes. Gemini is told to choose by chemistry.
- Saved replies: the chromium and the phosphorus question of the fifth run are now sent back. Not tried with a real call.

### Sixth run: three long linked questions (2027-01-02, $0.2085, cap $0.40 held)
- 8 of 10 picks usable (3 to 7 before), all three questions finished in one draft, all keys right by hand (6.70, 64.44, 8.00).
- Levels (Claude's reading): all three Hard Mains/Easy Advanced, the xenon one at the lower end. None Medium Advanced.
- **Faults:** (1) P, Q, R are still loose: the lead question asks about ClO3- and NCl3, which passed since Cl and N are in its reagents. (2) Gemini took three
  two-step sequences, though 95 of 135 have three or four steps. (3) The text hints: "purple salt X". (4) The xenon question is built like the real
  2022P2_Q4 (moles of HF from the hydrolysis of a xenon fluoride, 42 % right); the check for real questions did not see it.
- The 2.5 total forces the three statements: no sequence has traps worth more than 2. Real amount questions that fewest students solved have no such
  statements (2022P1_Q4, 2018P1_Q6, 2022P1_Q5). Suggested, the author decides: linked questions without P, Q, R, with three or four steps.
- Evidence: `outputs/stage123_three_f_20270102.json`, `outputs/gemini_picks_raw6_20270102.json`.

### After the sixth run: long questions stand alone (the author: "Make all three", 2027-01-02)
- **No statements P, Q, R beside an amount**, and the 2.5 total does not count for linked questions: one hard trap is enough. Every other type keeps 2.5.
- **Three or four steps only** (`inorg_pick.LONG`): 95 sequences, 21 trapped products. Each has at least 13 kinds of thing to ask that the trap changes.
- **Built like a real question** (`inorg_linked.built_like`): refused when everything a real one names is on our road and we ask about one of those
  substances. It finds the xenon question (2022P2_Q4) that the comparison of texts did not see. Only for linked questions so far.
- **A colour that tells the product** (purple, violet, pink, green, blue, orange, red, golden beside a letter) is sent back; white, brown and yellow stay.
- Free tests only; not tried with a real call.

### Seventh run: long questions without statements (2027-01-02, $0.1710, cap $0.35 held)
- 8 of 10 picks usable, Luna differed on 2 of them, three questions finished in one draft each, all keys right by hand (1600 mL, 5.08 g, 0.75).
- Levels (Claude's reading only): phosphorus Hard Mains/Easy Advanced; lead Hard Mains/Easy Advanced, upper end; manganese Medium Advanced, lower end:
  the first one of the day above Easy Advanced. It said "purple salt A", which tells KMnO4: the colour check knew only the letters X to R. Fixed.
- Two equations marked "standard reaction, source not checked yet" stand in these questions (KIO3 with KI in acid, heating Pb(NO3)2); both are right
  by hand, but the mark is still open in the data.
- No measured level yet: the ladder has not been repaired.
- Evidence: `outputs/stage123_three_g_20270102.json`, `outputs/gemini_picks_raw7_20270102.json`.

### Option questions whose options are reactions (the author: "We now work on fixing option questions", 2027-01-02)
- **What the real ones show.** 48 real inorganic questions with several right options have student results; 23 were solved by under 10 %. Many of those give
  each option a reaction or substance of its own (Cu2S to copper 7 %, BN from NH3 2 %). Ours hid one product and asked four things about it: whoever
  finds it has nearly everything. A pattern read by Claude, not a proof: real questions with hidden products are hard too (2017P1_Q21, 1 %), with several products.
- **New kind "options"** (`core/pipeline/inorg_options.py`, `tests/test_inorg_options.py`): "in which of these is the metal in the product paramagnetic", "which give NO2".
  Code lists 24 groups, 23 of which make a question: four reactions whose traps all turn the answer, worth 2.5 with a hard one, one to three right.
  Gemini chooses the group and the reactions (stage 1) and words them (one Gemini Pro call); code keys them from the stored products.
- So: no product printed, no loose fact, nothing else in the question than four reactions. Two reactions of the same real question cannot stand together.
- Stage 2 has no call of its own here: the choice is the design. Picks: six linked, three options, one reaction of the old kind, of ten.
- Limits: 24 groups are few, many on the same reactions (magnetism, unpaired electrons). More hard traps would give more groups: 358 of 376 reactions have a trap,
  but few are hard. Free tests only so far.

### Eighth run: two option questions of the new kind (2027-01-02, $0.1124, cap $0.25 held)
- Both finished in one draft, both keys right by hand. "Which give Al(OH)3" (CD): Easy/Medium Mains, one hard trap and three easy ones of one familiar
  family. "No unpaired electron on the metal" over Cr, Cu, Co, Cu (ABC): Hard Mains/Easy Advanced, three hard traps and a property to work out after each product.
- **Fault:** the chromium option says "H2O2, NaBO3 and NaOBr": the stored reaction lists alternative oxidants, the writer took them for a mixture.
- The first try stopped before any question: the trial script held $0.03 for every Luna check. Not a fault of the pipeline; set `models.SPEND._dearest["step_checker"]`.
- Evidence: `outputs/stage123_two_h2_20270102.json`, `outputs/gemini_picks_raw8_20270102.json`; `stage123_two_h_...` is the stopped try.

### Option questions: two hard traps, checked against real results first (the author: "be certain that it'll work", 2027-01-02)
- **Analysis before the change** (48 real questions with several right options, sorted by Claude by what the student has to do): a reaction to work out and
  then a property of the product: 8 questions, median 7 % fully right, all under 12 %. A reaction only: 6, median 7 %, 5 under 12 %. A property of a printed
  species: 12, median 25 %. So "which gives this product" is as good a kind; the easy aluminium question was easy for its weak traps.
- **At least two hard traps** (`inorg_options.MIN_HARD`). That part rests on our two questions only, not on real results. Groups short of them are kept and wait
  (`ready`); nothing was removed: 24 groups, 385 traps, 415 pairs, 95 long sequences, compared before and after.
- **Hard traps that had been missed:** Sn with HCl (real question under 1 %, its source was written "2021 P2 Q9" and not read), MnO2 fused with KOH (7 %), and the
  second entry of thiosulphate with iodine (not measured).
- **Alternatives printed as a mixture:** 6 of 376 reactions. The right set was already stored for two (`print_reagents_for_graph_edges`), but the newer question
  kinds did not read it. Now `inorg_qfirst._graph` does, for every kind; four more sets added.
- **2025 results:** our 2025P2_Q8 to Q16 are copies of paper 1 with the results of the real paper 2 questions. They are no longer read as results
  (`_NOT_THEIRS`); no trap used them. The table "what the 122 real questions show" above counted 2 of them (both matching).
- Free tests only.

### Ninth run: option questions with two hard traps (2027-01-02, $0.0893, cap $0.25 held)
- **One question of two.** "No unpaired electron on the metal" over Cr, Mn, Co, Cu (ACD): four hard traps, key right by hand, Hard Mains/Easy Advanced, upper end
  (Claude's reading).
- The second was stopped before writing, rightly: ClO- on heating gives ClO3- and Cl-, two products with chlorine, so "the product" is not clear. Luna saw it.
- **Repeats:** three of its four reactions stood in the question of the eighth run too. Few hard traps change a property, and Gemini always takes the same ones. Only
  the exact same set of reactions is refused today.
- Evidence: `outputs/stage123_two_i_20270102.json`, `outputs/gemini_picks_raw9_20270102.json`.

### More hard traps: a list for the author (2027-01-02, free, nothing added yet)
- `docs/inorg_hard_traps_to_decide.md`: 16 new reactions, 4 stored ones to label hard, 10 doubtful. From the 2026 paper with its official results and from older
  questions few solved. Today 26 of 376 reactions have a hard trap, only 12 serve the option questions.
- **Added (the author: "Add all 20"):** hard traps 26 -> 46, those serving option questions 12 -> 25, groups ready for them 10 -> 21, long sequences 95 -> 135. No rule changed.
- Compared before and after: every old reaction, group and pair is there. Gone on purpose: two "wrong" products that really form (NaOH beside H2O2, Cr2O3 beside N2;
  `inorg_products.made_too`), and the long sequence XeF4 -> XeF6 -> XeO3 -> Na[HXeO4], which joins two steps of the real 2026P2_Q6.
- 2026 is not stored as questions; its results and substances are in `real_questions_not_stored` (`inorg_condition_variants.json`).
- **Luna's blind check of the 16 (2027-01-02, $0.0023, `outputs/luna_check_16_new_20270102.json`): 12 the same, no product of ours found wrong.** The other four:
  - Xe : F2 = 1 : 5: she says XeF6 and falls for the trap; the official 2026 key (P has two lone pairs) needs XeF4. The pipeline already allows for this.
  - PtF6 + O2: she names the ion [PtF6]-, we the salt O2[PtF6]: the same compound, but the code reads it as a difference.
  - Cu with dilute HNO3 (also Cu(NO3)2) and heating H3PO3 (also PH3): our product is right, but a second product holds the same element. "Which give NO" is fine,
    "the product that holds N" is not clear. The same holds for the older PbS with HNO3.
  - **Both settled (the author: "Make both changes"):** the ion counts for the salt (`also_named`, this reaction only). Where two products hold the same element
    (`inorg_products.unclear`: 4 reactions: HNO3 with PbS and with Cu, warming ClO-, heating H3PO3) only what forms or how much is asked, never a property of "the product".
    Groups ready 21 -> 18 (oxidation state of N +2, P +3, P +5 went); reactions, traps and long sequences unchanged. With Luna's saved answers all 16 pass now.
  - Works only where the equation is stored; for the others Luna's answer still decides.

### Tenth run: option questions after 20 more hard traps (2027-01-02, $0.1238, cap $0.25 held)
- **One question of two**, the same group for the third time: "no unpaired electron on the metal" over Cr, Mn, Cu, Mn (ABC). Key right by hand, Hard Mains/Easy Advanced,
  upper end (Claude's reading). It shares three reactions with the question of the ninth run. More hard traps alone did not bring variety.
- Gemini picked three option questions; two were refused: one took a reaction that is not in its group, one joined reactions of the same real question.
- **Gap found:** Gemini also picked the old kind "reaction" Xe -> XeF4 -> XeF6 -> XeO3, the real 2026P2_Q6, and the code accepted it. Linked and option questions are checked
  for that, this kind is not. Nothing was written from it.
- Trial runs start without any memory of earlier questions, so Gemini cannot know what it took before. The pipeline tells it the trapped products of accepted questions only.
- Evidence: `outputs/stage123_two_j_20270102.json`, `outputs/gemini_picks_raw10_20270102.json`.

### Option questions stop repeating themselves (the author: "Make all three", 2027-01-02)
- **The list shows everything needed:** each group has its reactions written out with product and trap (it had only ids), and the pairs that may never stand together.
- **Memory:** an option question shares at most one reaction (`inorg_options.SHARED`) with any earlier question, and with the others of the same reply. Gemini is told
  the earlier sets. By a rough count about 21 clearly different ones are possible today (88 if two may be shared); more need more hard traps.
- **The old kind "reaction" is checked for real questions too** (`inorg_pick.reaction_cand`), as linked and option questions are.
- Saved picks of the tenth run with memory: the repeated metals question and the xenon copy are refused. Its other two option picks are still refused; whether Gemini
  avoids such picks with the new list only a real run can show. Trial runs now read the earlier trial questions.
- No chemistry, trap or group changed (compared before and after).

### Eleventh run: option questions with memory (2027-01-02, $0.1052, cap $0.25 held)
- **New chemistry for the first time:** "trigonal pyramidal product" over As, P, P, Xe (ACD), none of it in an earlier question. Hard Mains/Easy Advanced (Claude's reading).
- **Wording fault:** "Hydrolysis of XeF6 with H2O" leaves open how much water; limited water gives XeOF4. The key holds for complete hydrolysis only. The stored condition
  says just "Hydrolysis." Checked all 392 reactions for the same start and reagents with another product: this is the only one in use that leaves it open.
- One question of two again. Refused: four right options in one (the rule was told); and the group "Sn is +4", which can never make a valid question but was on the list:
  `inorg_options.ready` looks only for two hard traps, not for a whole set of four. Claude's mistake.
- **Both fixed (the author: "Make both fixes"):** the stored reaction says "Complete hydrolysis." now (`reaction_graph_inorg.json`), for every question type; `ready` offers a
  group only when four of its reactions make a valid question: 17 groups, the tin one waits. Nothing else changed (compared before and after). Free tests only.
- Evidence: `outputs/stage123_two_k_20270102.json`, `outputs/gemini_picks_raw11_20270102.json`.

### Twelfth run: no option question (2027-01-02, $0.0897, cap $0.25 held)
- All three option picks were refused for the same reason: fewer than two HARD traps (1, 0 and 1). The rule stood in the prompt and the HARD marks in the list. So showing more
  is not enough: Gemini on low thinking does not keep all rules at once (two hard, right and not right mixed, never together, one shared at most).
- Of its 15 option picks in five runs the code could use 6. With the long questions it was the same until it chose among ready sequences.
- **Counted for free:** with the five earlier questions remembered, 347 sets of four keep every rule, in 15 of 17 groups; a sample of them all passed the code. See next.
- **Done (the author: "Use the ready sets"):** `inorg_options.sets` lists every set of four that keeps all rules, and Gemini chooses one by its id. Tested both ways: every
  listed set is accepted, none that keeps the rules is missing. 40 made-up replies with random sets: the first pick usable 40 times, 97 of 120 picks in all; the other 23
  were too like another pick of the same reply. No rule, trap or group changed. With no earlier question there are 2055 sets, a longer list (about 67,000 characters
  against 19,000), so the first picks of a fresh run cost a little more.
- Evidence: `outputs/stage123_two_l_20270102.json`, `outputs/gemini_picks_raw12_20270102.json`.

### What the hardest real questions have and ours lack (2027-01-02, free; the author: "I need hard questions", variety later)
- Real questions that ask for an amount through reactions the student has to find: 10, median 9 % fully right and 59 % wrong (they try and fail). The best kind to build on.
  Options with a reaction and then a property: 8, median 7 % right, 30 % wrong. Counting over a list: 10, median 23 % right.
- **Two hard traps in one question:** the three hardest amounts (0.25, 0.94 and 1.78 %: 2022P1_Q4, 2018P1_Q6, 2022P1_Q5) each hold two separate traps that change the number. Of the
  other seven (5 to 42 %) nearly all hold one (Claude's reading; 2016P1_Q34 with 16 % can be read as two). Three against seven, so a pattern, not a proof.
- **Ours:** of 135 long sequences 132 have one hard trap, 3 have two.
- Clearly different questions possible today: about 31 long, 23 with options.

### Two routes from one sample (the author: "Build it", 2027-01-02)
- **New kind "two_routes"** (`core/pipeline/inorg_two.py`, `tests/test_inorg_two.py`), beside the others: a sample is divided into two equal halves, each half goes its own way with its
  own hard trap, one number joins both. Meant for Medium Advanced and above; whether it gets there is not known.
- 53 pairs from 8 starts (HNO3 12, P4 11, Cu 8, Cu(NO3)2 7, Cl2 6, CuO 6, SnO2 2, I2 1). First count was 80; dropped are pairs where one trap alone would not change any answer, or
  that share a product. Many pairs are close to each other (copper and iodine), so few are clearly different.
- Asked: a mass in one half from a mass in the other, the two masses together, a ratio of masses or of moles. Only what both traps change, each by itself.
- Keys checked a second way (printed equations and a separate table of atomic masses), one question of every pair: all agree.
- Runs as a linked question (`inorg_linked.check`, `make`), so review, ladder and solution need nothing new. Gemini picks the pair and what is asked. Picks of ten: three long, three
  two-route, three with options, one of the old kind.
- Nothing old changed (compared before and after). The full test suite was not run.
- **First real test (stages 2 and 3, two questions, $0.0587, `outputs/two_routes_quick_20270102.json`): it works, but the level is not higher.** Both finished in one draft, both keys
  right by hand (2.75 and 0.19). Cu(NO3)2 (HIO3 against SO2): Hard Mains/Easy Advanced, upper end. Cl2 (NaClO3 against ClF3): Hard Mains/Easy Advanced, lower end (Claude's reading).
- **What held them back:** both ask a plain ratio, where the amounts cancel. In the chlorine question Gemini asked about the first product, so the rest of that half was not
  needed: one step in each half. Nothing makes it use the whole route.
- Suggested, not decided: ask only about what comes at the end of both halves, and prefer "a mass in one half from a mass in the other", which goes back through one
  half and forward through the other. Two hard traps alone have not been shown to lift the level.

### The linked question type (2027-01-02, **on**: 25 % of inorganic draws, `LINKED_SHARE`)
- `core/pipeline/inorg_linked.py`, `core/pipeline/inorg_asks.py`, `knowledge/inorg_linked.json`. Two to four linked steps with hidden products, then
  an amount or a property. `INORG_ONLY=linked` makes only these.
- **Who does what (the author, 2027-01-02: "let the question generator (gemini) choose"):** code draws the steps. **Gemini Pro chooses** what is
  asked (41 kinds), about which substance and what is given, and designs the question. Code puts in the numbers and makes the key from the stored
  equations ("code can only key the chemistry we have stored"). A choice that cannot be keyed, or that no trap changes, goes back to Gemini with the
  reason, 3 tries at most. Gemini Flash writes. Then the review, the level check and the ladder, as for reaction questions.
- **Steps:** 290: concept-book reactions whose equation code can read and balance, and 70 of our own. The other concept-book reactions have no
  readable balanced equation, or not the stored product in it. 252 paths, 6 of them with two traps, 17 with a trap from an approved exception.
- **Read by hand, 40 picks (2027-01-02):** Luna agreed with 39, yet some steps give no amount: equilibria (N2 + H2), BaSO3 in HCl, H2CO3, P4O10 + HNO3.
  They are in `not_in_a_question` and never drawn. HCl in water is no gas; a substance that occurs twice is not asked by name alone.
- **The 41 kinds:** mass, moles, atoms, gas volume and pressure, solution volume and molarity, mass and mole ratios, sums and differences, purity,
  impurity, yield, excess left, mass lost, electrons, oxidation state, unpaired electrons, moment, lone pairs, basicity and so on. Gemini is told which kinds
  were asked often and that a plain mass or number of moles is rarely the best.
- **Checks of the key:** the official answers of 2022P1_Q4, 2022P1_Q5, 2018P2_Q7 and 2023P2_Q8 (electrons) come out right. An electron count is only
  used when electrons lost equal electrons gained. The other kinds have **not** been compared with official answers.
- **No disguised JEE questions** (`copies`): two steps of one real question never stand together, also not from another start (NH4Cl for
  (NH4)2SO4). This also blocks I2 + thiosulphate after every I2 step, so few paths with two traps are left.
- Every concept-book step is named blind by Luna before the design is paid for. Paid trial: 11 of 12 questions agreed ($0.0023). XeF4 + water was
  refused, rightly: it gives Xe and XeO3.
- **Not known:** no linked question has been designed, written or put on the ladder by real models. Some steps are marked "source not checked yet" in the JSON file; Luna wrote the same equation for them.
- **No copies of real questions:** lists, statements and linked questions close to any stored JEE question are thrown away by code
  (`question_review.nearest_real`). Reaction questions rely on the writer's rule and the reviewers.

### New traps of problem 11 (2027-01-02)
- In `naive_for_graph_edges` (`knowledge/inorg_condition_variants.json`), field `by`: who wrote it. A wrong product never changes the key.
- Every reaction with a new trap was named blind by Luna: 68 of 81 agreed. Of the other 13, 11 traps were taken out (another product is possible too).
- An official JEE key outranks Luna when Luna answers exactly our trap (HXeO4- in alkali, 2014P2_Q27): `check_products`.
- SnCl2: the shape Claude had approved the same day was taken back (a chain in the solid; an older rule blocks it).

- **Second round the same day (the author: add all, leave none, fix the unclear ones):** 228 more wrong products for the concept book, 25 reactions from JEE
  papers and 12 book reactions with exact conditions ("fix_..."). `inorg_exceptions.POOL` is now all 415 true/false pairs.
- **More traps in a question are preferred (the author):** `TRAP_COUNTS`: 1, 2 or 3 reactions with a trap (10, 40, 50 %), plus an exception. This replaces
  "never three". Every trapped product must decide a statement (`evaluate`). m + n in half of the linked questions. Lists 1 to 3, statements 1 to 3 false.
- Where no fact tells right from wrong, the molar mass does. Such statements are dull, so these traps are rare (`PLAIN_CHANCE`).
- Easy traps together come at most as often as the hard ones (`easy_chance`). Most picks hold a hard trap.
- Paid check: Luna agreed on 30 of 37 new reactions and 17 of 20 picks, $0.0154. Only the new reactions and the picks were checked, not all 228.

### The exceptions (2027-01-02)
- **All are in (the author: "Add all the exceptions rn", easy ones with less weight):** `inorg_exceptions.POOL`, 232 true/false pairs. In
  `knowledge/inorg_statements.json` E001-E134 are the exception notes and F001-F123 the student mistakes; 36 entries say the same as another rule
  (`same_as`) and are not stored twice. 121 are easy and come half as often (`EASY_WEIGHT`).
- **Checked or not:** 41 were checked in sources before. **Checked 2027-01-02:** Luna judged the 184 new pairs blind, in random order, and agreed with 183 ($0.0118, `outputs/pairs_check_20270102.json`); the other, F028, was looked up. The 184 added on 2027-01-02 were worded by Claude from general knowledge, **no source was
  looked up and nobody has read them**. Their source line says so.
- **The book was wrong, so these were corrected:** F021 ([Fe(H2O)6]3+ is the stronger acid, not [Cr(H2O)6]3+), F048 (tetrahedral d5 has 5 unpaired
  electrons, not 0), student mistake 70 (NCl3 does give HOCl; the approved E056 is used). The concept book itself was not changed.
- **How they are picked:** at random by weight: easy ones half, used ones less, those with an element of the question 4 times more. None may name a
  species of the question.
- **Reactions:** in half of the questions one option is an exception, true or in its tempting false form. Gemini picks it out of 10 offered, those
  with an element of the reaction first. Code prints the approved words and knows if it is true.
- **Linked, and lists:** in a quarter the answer is m + n: m is the number as before, n is how many of three exceptions are correct.
  For lists code picks the three. Real papers do ask "x + y", but this form with statements is ours.
- **Statements:** in half of the questions one of the four may be any exception, whatever the topic.
- Not in the old reaction systems (`INORG_ONLY=system`), which are retired.
- Six false versions were reworded by Claude to take out "always" and "only", which give a false statement away (34, 65, 104, 108, 113, 117).
  The author has not read these six.
- Five exceptions also became traps in linked steps (57, 58, 99, 118, 124).

### The trap rules and the two new kinds
- `docs/inorg_trap_rules.md`: **171 rules** read from our stored papers, 125 from JEE Advanced 2012-25 and 46 from JEE Main, each with its
  real question. It also lists 35 more species confirmed in sources, 4 undecided and 1 refused.
- `knowledge/inorg_statements.json` (194 pairs, some rules give two) uses every one of those questions except 2024P2_Q17, whose key is only on
  solution sites. `core/pipeline/inorg_statements.py` picks 4 rules of one theme (complexes, structure, reactions, trends, extraction, tests, mole
  ratios, solids); no two statements of a question name the same species.
- `core/pipeline/inorg_list.py`: code also works out what the usual rule says; at least 3 species must break it and its total must be wrong.
- **Weak points, known:**
  - The false statements were written by Claude and read by nobody else. A chemist should read the file.
  - Statements are close to the real question they come from, and the check for old JEE questions in disguise does **not** run on these two kinds.
    The same is true of the question review (Muse and Mistral).
  - Wording can give the key away. ", because" stood only in false statements and was removed (test added); "both" and "same" are still more
    common in false ones (13 to 4, and 10 to 4).
  - They may be plain recall: Granite solved 8 of 8 of the old lists in November.
  - "Polar and sp3d" lists are probably the easiest: the mistake there is a beginner's.
  - 4 rules can be combined in very many ways, but there are only 194 ideas. Different sets are not different ideas.
- Each "Try also" species in the rule list is an idea, **not checked**. Confirming them is the way to more traps.

### Wrong answer keys in our stored JEE papers (all of 2012-25 compared, 2027-01-02)
- **44 of 509 keys were wrong**: 33 organic, 6 inorganic, 5 physical. 2 were already left out of tests. 9 more have no usable key and 14 are
  wrong entries (2025 paper 2, Q8-16, is a copy of paper 1). Full list and sources: `docs/jee_key_check_2027-01-02.md`.
- **All 44 are corrected** in `data/jee_advanced/` (the author, 2027-01-02), 6 more of them are now left out of tests. The five corrected on
  2027-01-01 stay.
- No inorganic trap rule or statement is wrong because of them. JEE Main keys are not compared.
- Why it matters: a wrong key makes a question look hard. The ladder, the level floor and the model comparison below all used these papers.
  Saved results are unchanged. A trial showed small effects: 0 to 3 questions of 49 per model. 5 of those 49 are counted twice.

### Replacing Granite (the ladder's first step)
- **The author, 2027-01-02:** the ladder simply needs better models. Next job.
- Granite itself is not a good judge: it calls 32 % of easy JEE Main questions hard and 55 % of JEE Advanced ones.
- Rules fixed before the test: both models fail = hard. Easy Main called hard at most 15 %, Advanced at least 40 %, widest gap wins.
- 95 JEE questions, 8 models tried on airouter (`outputs/ladder_test_20270101/`: `run.py`, `fresh.py`, `pairs.py`; `pairs.py` is free):

| Pair | Easy Main called hard | Advanced called hard | Available |
|---|---|---|---|
| Granite + Llama 3.3 70B | 8 % | 49 % | Granite only on OpenRouter |
| Llama 3.3 70B + Phi-4 | 8 % | 46 % | Phi-4 only on OpenRouter |
| Phi-4 alone | 14 % | 53 % | OpenRouter |
| Llama 3.3 70B + Nemotron Nano | 15 % | 36 % | airouter, just fails |
| Llama 3.3 70B + Nova Lite | 31 % | 67 % | airouter, fails |

- **Result: no airouter-only pair passes.** With an OpenRouter key, Granite + Llama 3.3 is the best pair so far.
- **Not confirmed yet:** on 175 fresh questions only Llama was run (alone it fails 52 % of easy Main and 81 % of Advanced; 32 of the 175 gave no
  answer). The partner still has to be run on them (`fresh.py`). The ladder is **not changed**; that needs the author's yes.
- The gaps rest on small groups (26 to 28 easy Main), so a few questions change them.

### Engine mistakes
- Fixed: [Cu(NH3)4]2+ is square planar (it was tetrahedral; that shape was never asked).
- Fixed 2027-01-02: [NiF6]2- has 0 unpaired electrons (it was 4). Still not approved: no official key found, only coaching sites.
- Fixed 2027-01-02: `Cu -> CuSO4` and `Fe -> FeSO4` were stored as the hydrated salt giving H2SO4. No question ever used them.

### Change 3, the question check with a fix loop: partly approved by the author, still open
| Done and approved earlier | Status |
|---|---|
| 1. One do-not-ask list for every question type | Now part of change 2 |
| 2. Nothing is asked unless it is approved | The gate works |
| 3. Question check | Work continues here |

1. The two reviewers alone catch 7 of the 10 known wrong questions (target 8), 0 of 13 good ones wrongly flagged. Never caught by reading:
   `130818` (the approved facts block it), `233850` (the code check catches it), `202925` (organic; **gets through**).
   Idea not tried: a stronger reviewer model.
2. The fix loop was tested with real models only once (planted P4 + NaOH flaw: found, fixed, passed the recheck).
3. Not checked that a saved lesson really stops the same mistake later.
4. Lessons (`knowledge/review_lessons.json`): one per kind of fault and chain; a new one is used straight away when the chain shares a species; set
   "status" to approve or reject one. Tested offline only.
5. A reviewer that gives no answer is asked once more, then the question is dropped (`not_reviewed`). Inorganic only. Offline only.
6. Cheap models have no output cap, only 300 seconds (`models.NO_OUTPUT_CAP`); Gemini, Claude Haiku and GPT-6 Luna keep theirs. To check in the
   first paid run: airouter adds no cap of its own. The ladder's old fail rates were measured with a cap.
7. **Fixed 2027-01-02:** an inorganic question whose ladder call failed could never be judged again. It is now parked with its key and judged on
   the next run (`inorg_qfirst.judge_parked`), by the same ladder rules. Tested offline only.

### Reaction questions: open problems found stage by stage
Stages: 1 draw a chain and check its products (Luna), 2 design (Gemini Pro), 3 write (Gemini Flash), 4 review, 5 ladder, 6 solution. Stages 1 to 3
were run with real models on three chains (about $0.15 in all). Stages 4 to 6 not yet. **The author wants these gone through before stage 4.**

| Stage | Problem | State |
|---|---|---|
| 1 | Too few traps: 27. The 17 older ones were not checked in sources as the 10 new ones were | Open. `docs/inorg_traps_to_review.md` |
| 1 | 4 more traps wait for approved facts (CuFeS2 -> Cu2S not CuO; CuSO4 -> CuI not CuI2; KMnO4 -> Mn2+ not MnO2 and the reverse) | Open. CuI2 does not exist, so do not simply approve its facts |
| 1 | Luna names products the source leaves out | Works in real calls; has not met a real clash |
| 2 | Words such as "gas X" or "X over Pt" can give a trapped species away | Partly fixed: only a trap in the last step counts |
| 2 | The designer adds conditions ("excess oxygen") | Rule in `TRAP_RULES`, kept in 1 rerun |
| 2 | No automatic check of an inorganic design; Gemini Pro thinks at "low" | Open |
| 2, 3 | Best result so far is medium: options fall back on basic facts ("shape of NH3") | Open. Idea: mix in the new statements |
| 3 | Two options contradict each other | Rule kept in 1 rerun; if it returns, check it in `evaluate` |
| all | 20 of 75 real questions have an amount as answer; we have no such reaction question | Open, step 3 of the scaling plan |

Exceptions of the concept book: 43 good ones sorted, 41 approved (`docs/inorg_exceptions_to_review.md`), in use since 2027-01-02; the new statement
questions are the natural place.

## Working rules from the author
- **The goal is thousands to lakhs of questions**, so there must be a lot of traps and question types (2027-01-01).
- Facts and traps are checked in trusted sources. JEE papers and NCERT are the best; other trusted ones count too. Code may suggest
  a trap, but it is not trusted alone.
- **What a JEE paper shows is accepted without a second source if nobody has disputed that question** (2027-01-01). First make sure our stored
  key is the official one. Similar species that the question does not name still need their own source.
- **The key comes only from the chemistry we have stored, computed by code, "no matter what"** (2027-01-02). A model may choose what to ask and
  word it, never decide a key or bring in other chemistry.
- No real JEE question again, also not with other numbers or words (2027-01-02).
- The pipeline must do the work itself (pick the chain, write, check). Claude does not hand-pick examples. Fix the root cause, not the symptom.
- Run expensive things stage by stage, not from the start each time.
- The code must work with both routers: OpenRouter is the main one, airouter the backup. No dummy keys.
- **The target is JEE Advanced, so our methodology itself (rules, limits, question types) must be checked against real JEE Advanced
  papers, not only the facts** (2027-01-01).
- Do not move to the next change until the current one is done properly and approved.
- No code changes to organic or physical for now. Record what applies to them in "To do later" below.
- No paid calls without asking first, with a cap. Do not keep proposing to generate more questions.
- Never record a decision as the author's unless they said it.
- Follow `CLAUDE.md` (simple code, small changes, tests first). Short, plain answers.
- To approve a fact, look for an official NTA or JEE Advanced key first and save the question ID.

## Where things are
| What | Where |
|---|---|
| Approved facts and the tool to change them | `knowledge/inorg_approved_facts.json`, `tools/inorg_facts.py` (`sync`, `list`, `set`) |
| The gate | `core/engine/inorganic/species.py`: `askable` (approved only), `known` (everything computed) |
| Question check, lessons | `core/pipeline/question_review.py`, `knowledge/review_lessons.json` |
| Inorganic loop | `core/pipeline/inorg_qfirst.py` (`run`, `draw`, `design_question`, `write_question`, `evaluate`, `_list_question`) |
| Lists and statements | `core/pipeline/inorg_list.py`, `core/pipeline/inorg_statements.py`, `knowledge/inorg_statements.json` |
| Trap rules, plan, reviewed traps and exceptions | `docs/inorg_trap_rules.md`, `docs/inorg_scaling_plan.md`, `docs/inorg_traps_to_review.md`, `docs/inorg_exceptions_to_review.md` |
| Reaction traps with sources | `knowledge/inorg_condition_variants.json` |
| Model tests for the ladder | `outputs/ladder_test_20270101/` |
| Test results of change 3 | `outputs/question_review_20270101/` |
| What changed and why | `docs/ChangeLog.md`, entries of 2027-01-01 and 2026-12-31 |

Run tests with `PYTHONIOENCODING=utf-8`, or some fail on printing. Full suite: 721 tests (2027-01-01), about 3 minutes when split by class into 90 parts and run 11 at a time on a copy of the folder without `.env`. One physical test, `test_forms_shapes` `test_conditions_are_posable`, can fail by chance: it needs one of 16 random draws to fit (failed once, then passed 16 reruns; not fixed). Leave `outputs/unparseable_replies.jsonl`
and `outputs/.spend_*` out of commits.

## The three problems

1. **Our chemistry facts and rules are not reliable enough, and corrections do not reach every question type.**
2. **Nothing checked the question itself** (is it true, complete, with one reading?). Almost every check asks only whether
   the answer matches our key. Change 3 is the answer to this; it is not finished.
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
9. **A formula can be used for show.** A solving program can include a formula in a way that cancels out (x / x), and the check
   that every formula matters still accepts it. Known open bug: the one skipped test,
   `test_program__fe_radius_program_pads_with_x_over_x` in `tests/test_regressions.py`. For later, not started.

**Worth taking over from inorganic, later** (Claude's suggestions, none decided or tested):
1. Read the trap behind each real JEE physical question and write it down as a rule with its question ID. This is aimed at problem 3
   (traps that are only slips) and problem 4 (no insight step).
2. Keep a trap only if the tempting route gives a different answer. Inorganic lists enforce this in code; here the shortcut check can
   still be skipped (problem 5).
3. Statement questions made by code from those rules (a true sentence and its tempting false version). They need no Gemini call, so they are
   cheap. Possible replacement for the fact questions, which were all easy (problem 7). Wait for the inorganic ladder result first.
4. An automatic check of the design before the writer is paid. Open for inorganic too; build it there first.
5. **At the end (the author, 2027-01-02):** more physical traps from JEE Advanced books, once we can make hard questions from the traps we have.
   Steps: "For the end: more traps from JEE Advanced books" above.
6. **Options from a Gemini call of their own (the author, 2027-01-02):** one call writes the question, a second one only the options, since they decide how
   hard it is. Wrong options come from the trap answers of the program (each typical mistake pushed through the calculation), never from random
   numbers. Code checks that exactly one is right. Built for inorganic "X and Y are, respectively" (`inorg_qfirst.write_options`). Not built here.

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

**Worth taking over from inorganic, later** (Claude's suggestions, none decided or tested):
1. Read the trap behind each real JEE organic question and write it down as a rule with its question ID. The
   33 wrong organic keys are corrected, so this can now be done safely. Aimed at problems 3 and 5 (same reactions, long but not hard).
2. Ask only where the usual rule fails: in a count, several molecules must break the rule and the rule's total must be wrong
   (as in `inorg_list.py`). Aimed at problem 4 (checklist statements).
3. Statement questions made by code from those rules, one true and one tempting false version. They need no Gemini call, so they are cheap.
   Wait for the inorganic ladder result first.
4. Wording checks: the question must not name the trapped group or product, no two options may contradict each other, and words such as
   "because" or "both" must not stand mostly in false options.
5. An automatic check of the design before the writer is paid. Open for inorganic too; build it there first.
6. **At the end (the author, 2027-01-02):** more organic traps from JEE Advanced books, once we can make hard questions from the traps we have.
   Steps: "For the end: more traps from JEE Advanced books" above.
7. **Options from a Gemini call of their own (the author, 2027-01-02):** one call writes the question, a second one only the options, since they decide how
   hard it is. Wrong options come from the tempting wrong products of the scheme (other regio- or stereochemistry, a step that goes on or stops),
   never random structures, and finding one product alone must not give the answer. Code checks that exactly one is right. Built for
   inorganic "X and Y are, respectively" (`inorg_qfirst.write_options`). Not built here.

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

**Status 2027-01-01 of the problems below (found on 2026-12-31):** 1, 2 and 3 are fixed by changes 1 and 2, as far as the approved
facts are right (CuO, NiS and FeS wait for a decision). 4 is caught by the question check when a reviewer sees it; the stored
list is still not shared. 5 to 10 are open. 11 is partly fixed.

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

**Settled: [Co(H2O)6]3+ is low-spin, 0 unpaired electrons** (approved by the author, 2027-01-01). Water is usually a weak ligand;
this is an exception. Proof: NTA final key, JEE Main 4 April 2024 Shift 2, question 68019113863. Already asked in JEE Main and
in 8 of our 138 questions, so do not overuse it.

**How to approve facts from now on:** look for an official NTA or JEE Advanced key first and save the question ID as the reason.
Only facts no official key covers need the author's or Gauransh's judgement.
Checking this way on 2027-01-01 found an approved fact that disagrees with JEE ([Fe(C2O4)3]3- spin, now blocked), so **the
approved facts need the same check**, not only the waiting ones.

## The ladder
- GLM-5.3-Flash and MiniMax M3 are about equally strong (35 and 36 of 49), so step 3 does not separate levels.
- One try is noisy: 27 of 102 GLM verdicts changed on a second run.
- GLM 5 tries on 48 real questions: correlation with student results 0.37, against 0.25 for one try and 0.14 for question
  length. Tells easier from harder, not four levels. The papers are older than the model, so memory may play a part.
- A wrong key makes a question look hard. Fix problems 1 and 2 before trusting any ladder.
- Wanted: Mains easy and Mains medium levels; one model per family, no family with another job in the pipeline.

## Suggested order (one change at a time, tested before the next)
1. One shared do-not-ask list inside the engines that every question type obeys. **Inorganic: done 2027-01-01**
   (now "rejected" records in the approval file below; blocks 2 of the 3 wrong inorganic questions). Organic: not started.
   **Then the rule was reversed (change 2, done 2027-01-01, inorganic):** nothing is asked unless it is approved in
   `knowledge/inorg_approved_facts.json`. Waiting for the author or Gauransh: `docs/inorg_facts_to_decide.md`.
2. **Change 3, built 2027-01-01, PARTLY APPROVED by the author, work continues.** `core/pipeline/question_review.py` plus a rounding check, with a
   fix loop. Reviewers alone: 7 of 10 known wrong questions (target 8), 0 of 13 good ones flagged. With the rounding check and
   the approved facts: 9 of 10; organic `202925` gets through. One real loop test passed. Original aim: a check on the
   question itself. It must first catch the 10 known wrong questions without rejecting good ones.
   Our pipeline must find these mistakes by itself; so far reviews found them.
   Part of it, for all three subjects: **is the new question an old JEE question in disguise?** Today a draft is compared only
   with the 2-3 real questions shown to the writer (physical also with our accepted ones), mostly by wording. Compare it
   with all stored JEE papers, by chemistry and method too, or "Advanced level" may only mean "copied from Advanced".
3. Reactions with two products containing the same element (P4 + NaOH). **Done for inorganic** (2027-01-01), read from the source (`inorg_products.source_products`).
4. New sources of insight steps for each subject.

**Carry each change over to organic and physical where it fits** (the author), one at a time and tested. The approval gate
suits organic (Lucas, AgNO2 rules); physical needs the question check more.

## To do later: carry the inorganic changes over to organic and physical

**Rule from the author (2027-01-01): no code changes to organic or physical until the author says so.** Inorganic comes first.
This list only records which inorganic changes also apply.

| Inorganic change | Organic | Physical |
|---|---|---|
| Nothing is asked unless it is approved (`knowledge/inorg_approved_facts.json`, `tools/inorg_facts.py`) | **Applies, most important.** Approve the test rules (Lucas first) and the reactions with their limits (AgNO2, acetylating tertiary alcohols, HBr with ethers) | Mostly not needed: the formulas were fine. Could hold hidden assumptions (van der Waals critical relations) |
| Approve facts from official JEE keys, with the question ID as proof | **Applies** | Applies to conventions (rate-constant definition, sign of work) |
| A wrong fact is recorded as rejected, with the reason, so it cannot return | **Applies** | Applies to wrong ways of joining formulas (K_c as K_p) |
| Every rewrite is told all errors found so far, not only the latest | **Applies** (`org_qfirst.py` sends only the latest) | **Applies** (`qfirst.py` sends only the latest) |
| The writer sees its own rejected draft | **Applies** (not shown today) | Already done |
| Mistakes found in one question are shown when the next is designed and written (`question_review.remember`, `lessons_block`) | **Applies**, steps below | **Applies**, steps below |
| Writer sees real JEE questions and must give one reading | Already done | Already done |
| A reaction with a second product that fits the same wording is not used; read from the concept book (`inorg_products.source_products`) | Could apply (the graph keeps one product there too?), not checked | Not needed |
| Wrong stored JEE keys corrected from the official final keys | Done 2027-01-02: 33 corrected (`docs/jee_key_check_2027-01-02.md`) | Done 2027-01-02: 5 corrected (same file) |
| A chain needs a trap that changes an answer; the designer is told the trap (`inorg_qfirst._traps`) | Could apply, not checked | Not needed: it joins formulas |
| A question that no ladder model solves is held for review, not accepted (`unconfirmed_key`) | Had it first | **Done 2027-01-02** (the author allowed this physical change): 3 of the 41 old physical questions were of this kind |
| A question whose ladder call failed is judged on the next run (`inorg_qfirst.judge_parked`) | **Applies.** Today it goes on hold; only `--resume` saves it, until the next organic run, and the batch script does not use that | Already works: its program is run again |
| Reviewer outage handled apart from real faults (change 3, item 5) | **Applies**, steps below | **Applies**, steps below |
| Trap rules read from real JEE papers (`docs/inorg_trap_rules.md`) and questions built on them by code (`inorg_list.py`, `inorg_statements.py`) | Could apply, see "Worth taking over" under Organic | Could apply, see "Worth taking over" under Physical |
| Gemini picks the material itself from everything stored, 10 questions a call; code only says why a pick cannot be keyed (`inorg_pick.py`) | **Applies**: reactions and traps of the graph | **Applies**: formulas and their typical mistakes. Today code draws 3-5 formulas |
| Trap total: hard 1, easy 0.5, at least 2.5 with one hard trap (`MIN_TOTAL`); exceptions count as traps | **Applies**; no easy/hard marks there yet | Could apply: weigh the typical mistakes of a formula |
| A false option states exactly what a student who fell for a hard trap would say (`_lure`) | **Applies** | **Applies** to option questions: the trap answers of the program |
| Every option about a product must change for a student who fell for a trap (`_falls` in `evaluate`); options that join two products are allowed, no longer required | **Applies**: the option must change with the wrong product | **Applies** to option questions: every option must change with a typical mistake |
| **Prefer questions whose answer is a number** (amounts, "how many of these 6 to 8 are correct"), then several right options; few with one right option. The model still chooses, it is shown the results of real students | **Applies, strongest here**: fully right (median) number 7 % (38 questions), several right 15 % (42), one right 28 % (38), matching 30 % (17) | **Applies**: number 13 % (67), several right 12 % (30), one right 37 % (23), matching 23 % (6). Mostly number questions already |
| Never print the trap: no option "X is <formula>" of a trapped product, right or wrong; ask for a property that follows from it (`evaluate`, "prints the formula") | **Applies**: no option that names or draws the trapped product, ask for something that follows from it | Mostly not needed: the trap is a wrong step, not a substance |
| The designer gets only the choices that work, worked out by code beforehand, and chooses among them (`inorg_linked.workable`). Before, it was told the rules and its choices were sent back | **Could apply**: list which properties differ between the right and the wrong product | **Could apply**: list which asked quantities change with a typical mistake |
| **Official student results for every JEE Advanced question** (jeeadv.ac.in/reports, tables for all of chemistry) | **Applies, free**: they show which organic questions students really fail, so which mistakes are worth building on | **Applies, free**: the same for physical questions |
| Traps and true/false pairs labelled by those results, with the numbers shown to the model: proven (under 20 % full marks), unmeasured, easy (`inorg_products.student_result`, `level`) | **Applies**, once each trap names the real question it comes from | **Applies**, once each typical mistake names its real question |
| Options from a Gemini call of their own (`write_options`) | **Applies**, see "Organic" | **Applies**, see "Physical" |
| Formats "X and Y are, respectively" and matching lists, options and lists shuffled (`_match`, `shuffle`) | **Applies** | Matching applies, "respectively" to pairs of numbers |
| A model chooses what a number question asks, code keys it (`inorg_linked.build`) | Applies to amounts after a scheme | Already done |
| What else is in the vessel is told to the designer, and is taken out before the next reagent | **Applies**: functional groups that react too | Not needed |
| Repeats: a used trap is told to Gemini and drawn less (`trap_uses`) | **Applies** | **Applies** |
| No real JEE question again, also not from another start (`copies`, `nearest_real`) | **Applies** | **Applies** |
| Option questions in which every option is a reaction of its own, all turned by a trap (`inorg_options.py`) | **Applies**: "which of these give product P", "which go with inversion" | **Could apply**: four situations, one law |
| A question built like a real one is refused by its chemistry, not only by its wording (`inorg_linked.built_like`) | **Applies**: same start, reagents and asked product | **Applies**: same law, same given and asked quantities |
| No hint in the text: no telling colour beside a hidden letter; no loose statements beside a long calculation | **Applies** (colours and tests that name the group) | The second part applies |
| New hard traps taken from the real questions fewest students solved, 2026 included; each with a balanced equation, the question and its result (`docs/inorg_hard_traps_to_decide.md`) | **Applies, free to list**: 77 organic questions were solved by under 20 % | **Applies, free to list**: 77 physical ones; there the trap is a wrong step or formula |
| A product that really forms beside the one asked about is never counted as a wrong answer (`inorg_products.made_too`) | **Applies, important for the key**: minor and side products | Not needed |
| Where two products hold the element or group asked about, only what forms or how much is asked, never a property of "the product" (`inorg_products.unclear`) | **Applies**: mixtures of isomers, two organic products | Not needed |
| The picker chooses among ready sets that keep every rule; it does not put them together by itself (`inorg_options.sets`, `inorg_pick._sequences`) | **Applies** | **Applies**: ready sets of formulas that join |
| **Variety at thousands of questions:** ready sets do not limit it, they are every set the stored traps allow (347 inorganic ones today, but only about 21 clearly different questions when two share at most one reaction). The number of hard traps is the limit | **Applies**: count the clearly different sets before a large run, add traps until there are enough | **Applies**: the same with formulas; new numbers in one setting are not a new question |
| Two hard traps in one question, each of which changes the answer by itself: one sample, two equal halves, one number (`inorg_two.py`). In inorganic the three hardest real amount questions hold two | **Applies, after it is proven**: two reactions of one substance, yields or masses joined | **Could apply**: two processes on equal samples; its questions join several steps already |
| A new question shares at most one reaction with any earlier one, and the picker is told the earlier sets (`inorg_options.SHARED`, `earlier`) | **Applies** | **Applies**: formulas and the quantity asked |
| Adding something is compared with the state before: nothing old may vanish unnoticed | **Applies** | **Applies** |
| A true/false fact only where it belongs to the question's own chemistry, and none forced in (`inorg_exceptions.belonging`) | **Applies**: a fact about the same functional groups or reagents | **Applies**: a fact about the same law or quantity |
| The long linked type as the main kind, picked from ready sequences listed with their traps (`inorg_pick._sequences`) | **Applies**: ready reaction chains that end in an amount or a count | Mostly there already: its questions join formulas |
| Facts and true/false pairs written from memory are judged blind by another model | **Applies** | Applies to conventions |
| Spending cap that counts running calls (`models.SPEND.cap`) | In shared code, off unless set | The same |
| High design thinking | No: tried and taken back, 11 cents a design against 2, little gain (the author) | No, the same |

None of the rows from "Gemini picks" on has been shown to make questions harder yet (see "Second four questions" and below). Carry them over only after that.

**Steps to add the lessons to organic and physical** (the author wants this later; the functions already take any subject):
1. Save: call `question_review.remember(subject, probs, keys)` right after the review in `org_qfirst.run` and
   `qfirst.write_and_solve`.
2. Show: put `question_review.lessons_block(subject, keys)` into that subject's designer and writer prompts.
3. Choose `keys`, what makes two questions alike. Inorganic uses the species of the chain. Suggested, not decided: the reaction
   ids (`cand["edges"]`) for organic, the formula numbers (`cand["txs"]`, as text) for physical.
4. Write a few approved starting lessons. Organic: Lucas next to other groups, AgNO2 on secondary bromides, acetylating tertiary
   alcohols, HBr with allyl aryl ethers. Physical: state every volume and temperature, name the van der Waals assumption, never
   use K_c as K_p.
5. Test as for inorganic: one lesson per flaw, approved always shown, rejected never returns.

**Steps to add the reviewer outage fix to organic and physical** (copy it from `inorg_qfirst.run`; the same idea fits both):
1. Where the review is called (`org_qfirst.run`, `qfirst.write_and_solve`): if the first problem starts with "not reviewed by",
   call `question_review.problems` once more.
2. If it still does, drop the question and go to the next draw: no rewrite by the writer, no saved lesson; log `not_reviewed`.
3. Test as in `tests/test_question_review.py` `FixLoop`: one outage gives no extra draft, two drop the question, and a real
   fault found on the second ask still reaches the writer.

**Which known wrong questions these could fix** (expected from the code and the review tests; not tested in a full run):

| Question | Subject | What could stop it |
|---|---|---|
| `202925` | Organic | **Still gets through.** Approving reactions with their limits (HBr with allyl aryl ethers, AgNO2 on secondary bromides) |
| `185937` | Organic | The question review already flags it (ring closing to a lactam) |
| `101359`, `133759`, `204811` | Physical | The question review already flags them |
| `025814` | Physical | The question review flags it, but for a different reason than the real flaw (no temperature for the initial pressure) |
| `233850` | Physical | The rounding check already stops it |

**Already connected to organic and physical, before that rule was given:** the question review (two reviewers, shared code) and,
for physical, the rounding check. Organic `CLAIM_RETRIES` went from 1 to 2. They were left as they are.

## State of the code (on branch `handoff-2026-12-31`, not merged into main)
- Inorganic now goes designer -> writer -> code key (`SYSTEM_SHARE`, `PRODUCTS_SHARE`, `LIST_SHARE` = 0).
  **Do not use it for real questions yet:** of 3 test questions, 1 was safe to use, 1 rejected, 1 needed fixing.
- Physical and inorganic writers see real JEE questions, for wording only.
- Rejected questions no longer use up physical formulas.
- Test results: `outputs/ladder_test_20261231/`. JEE Advanced 2026 questions: `data/jee_advanced_2026_test.json` (schemes
  written out in words by Claude; worth checking).
- `outputs/unparseable_replies.jsonl` has 129+ lines from tests; left out of the commit.
- **Routers (decided by the author): OpenRouter is the main one, airouter the backup when OpenRouter does not work.** Since
  2027-01-01 the code follows this for every subject (`models.moves_to_airouter`): a refused key or no credit moves the rest of
  the run; any other OpenRouter failure, after its retries, moves only that model. The batch script and the calibration tools use the same
  switch. Tested offline, not with live calls.
- Which model replaces Granite: see "Replacing Granite" at the top. Granite is not on airouter; every other model we use is.
