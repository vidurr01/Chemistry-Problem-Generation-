# How real JEE Advanced chemistry questions are built (2019–2025)

Every real question from 2019–2025 (235 records; 231 after removing duplicates in the data) was taken apart by hand,
one by one, in the same fields. Today's 15 kept pipeline questions were scored the same way. Real questions are a
yardstick only: nothing here goes into generation as content (novelty rule).

- Per-question records: `outputs/jee_adv_structure_2019_2025.jsonl`. Ours: `outputs/our_questions_structure_20261126.json`.
- Fields: what is **given**, what is **hidden** (must be worked out, never named), the solution **chain** with each step
  tagged R (recall), P (standard pattern) or I (insight: a step the usual route skips or gets wrong), the **crux**
  (the step that decides it), how the wrong **options** are built, and a **grade** on the reviewer's scale
  (M = Mains, AE/AM/AH = Advanced easy/medium/hard). Code adds words and the 2022–25 student results.
- Limits: 42 organic/physical records are image-only in the data (structures missing), so their chains are partial;
  2019–21 have no student data; a few answer keys in the data contradict their own solutions (noted per record).

## 1. Check: do the grades mean anything?

Graded without looking at student results, then compared (2022–25, median % of students with full marks):

| Grade | Questions | Median full marks |
|---|---|---|
| Mains | 13 | 55 % |
| Advanced-easy | 58 | 28 % |
| Advanced-medium | 36 | 15 % |
| Advanced-hard | 15 | 2.6 % |

The order holds at every step, so the grades separate real difficulty.

## 2. What real papers contain

| Subject | M | AE | AM | AH |
|---|---|---|---|---|
| Inorganic (74) | 10 | 43 | 17 | 4 |
| Organic (81) | 8 | 34 | 29 | 10 |
| Physical (76) | 13 | 44 | 12 | 7 |
| **All (231)** | **31 (13 %)** | **121 (52 %)** | **58 (25 %)** | **21 (9 %)** |

Half of a real paper is Advanced-easy. About a third is medium or hard, and that third is what separates students.

## 3. The one feature that makes a question hard: an insight step

| Grade | Has an insight step | Mean steps | Median words | Has a hidden element |
|---|---|---|---|---|
| M | 0 of 31 | 1.5 | 41 | 15 of 31 |
| AE | 6 of 121 | 2.0 | 46 | 88 of 121 |
| AM | 30 of 58 | 2.4 | 40 | 52 of 58 |
| AH | 19 of 21 | 3.3 | 57 | 21 of 21 |

- Hard questions are **short** (median 57 words, about three steps). Difficulty does not come from length or the
  number of steps; it comes from one step where the obvious route gives a wrong answer.
- A hidden element alone is not enough: 88 of 121 easy questions have one too (a product to name, a structure to
  draw). What separates hard ones is that the hidden thing is **not the one a well-practised student expects**.
- The question never signals the insight step. The stem reads like a routine question.

## 4. The kinds of insight step in the 21 hard questions

| Kind | Count | What happens (abstract) |
|---|---|---|
| Something happens first | 5 | A reaction or second equilibrium runs before the one the student goes to: a neutralisation before a buffer, an ion equilibrium that removes most of a common ion, a precipitation on mixing, water's own ionisation for a very weak acid, two gases formed instead of one. |
| The hidden product is not the usual one | 6 | Conditions or the reagent make a different product than the textbook default, or a rare second reaction follows (a different oxide of N; a reduced metal ion plus a liberated halogen that then reacts on; a gas that reacts with a metal salt). |
| A counting or convention trap | 5 | The quantity per formula unit or per step is not what it looks like: a rate constant defined per reaction, a molecule containing several atoms of the element, a salt that takes several acid anions, a step that changes the number of molecules, atoms of one size in voids. |
| Rare reasoning | 5 | A less-taught effect decides it: radical resonance, tautomer-driven reactivity, steric inhibition of resonance, an unusual reading of a curve, enumeration after a sequence. |

Medium questions use the same kinds, one notch more familiar (the trap is a known one, or the rare step is half-signalled).

## 5. Today's 15 pipeline questions, scored the same way

| | Ours (15) | Real Advanced |
|---|---|---|
| Grades | M 1, AE 12, AM 2, AH 0 | M 13 %, AE 52 %, AM 25 %, AH 9 % |
| Has an insight step | **1 of 15** | AM 30 of 58, AH 19 of 21 |
| Mean steps | 3.6 | AE 2.0, AH 3.3 |

Where ours differ:
1. **The step count is high, but every step is a standard pattern.** Ours are long (organic schemes print 5–6
   steps) yet have no step where the usual route fails. Real hard questions are the opposite: short, with one such step.
2. **The trap is signalled or stated.** The physical stems name the products (Cl₂ question) or give the divalent
   base by formula; the inorganic stems print the condition (air excluded) next to the reaction. In real hard
   questions nothing in the stem points at the trap.
3. **Organic statements are checks, not the difficulty.** Ours ask Tollens, formula, sp² count about compounds the
   student has already drawn. Real hard organic asks for an amount or a count that changes when one step is misread.
4. **Inorganic counts never chain.** Each row is one recalled product. Real hard inorganic chains two hidden
   products (the second reacting on) and asks an amount or a property of the second.

## 6. What this means for option A (inorganic hidden product → amount)

Targets taken from this study (structure only, no real content):
- One question, at most about 60 words, about three steps.
- Exactly one insight step of the kinds in section 4, most naturally "the hidden product is not the usual one" or
  "something happens first", with the usual product's answer computed by the engine as the trap.
- A second hidden species that the first one produces (a product that reacts on), asked as an amount.
- Nothing in the stem names or hints the insight step.
- Graded against this file's grades, not only the ladder: a question passes as AM/AH only if it has an I step.
