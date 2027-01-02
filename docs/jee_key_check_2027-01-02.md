# Stored JEE Advanced keys against the official final keys (2027-01-02)

All 509 stored chemistry questions of 2012-25 compared by hand by Claude. No API calls.
**The 44 wrong keys were corrected in `data/jee_advanced/` the same day** (the author: "Correct the keys"). "Stored" below is the old key.
The other groups (no key, wrong entries, several answers) are not changed.
JEE Main keys are not compared.

| Result | Questions |
|---|---|
| Wrong key | **44**: 33 organic, 6 inorganic, 5 physical. 2 of them were already left out of tests |
| No usable key stored ("Based on image" and similar) | 9 |
| Wrong entry: another subject, another paper or a copy | 14 |
| The official key accepts more than one answer, or gave no marks | 15, of which 2 were already left out |
| Could not be decided: our text has no options and another option order | 8 |

## Where the official keys came from

| Years | Source |
|---|---|
| 2012-17, 2025 | Official papers with the answers printed in them, already in `data/raw_papers/jee_advanced/` |
| 2018 | [Final key, copy on Scribd](https://www.scribd.com/document/381641494/FINAL-Keys-JEEAdv2018-P1-P2-pdf) |
| 2019, 2020, 2023, 2024 | [Copies on AglaSem](https://docs.aglasem.com/org/iit/jee-advanced/answer-key). The 2024 file does not say "final", but its keys show accepted alternatives |
| 2021 | [Final key, copy on Zollege](https://static.zollege.in/public/image/228889b33b5208e2ec80f75c20fe95f2.pdf) |
| 2022 | Paper 1: [final key, copy on CollegeDekho](https://static.collegedekho.com/media/uploads/2022/09/11/jeeadv-2022-final-answer-keys.pdf). Paper 2: compared on 2027-01-01, not repeated |

2018-24 are copies on other sites: jeeadv.ac.in no longer offers these keys.

## Wrong keys

Inorganic and physical:

| Question | Subject | Stored | Official |
|---|---|---|---|
| 2014P2_Q36 | Inorganic | A | D (KOH) |
| 2014P2_Q38 | Inorganic | A | C |
| 2019P2_Q7 | Inorganic | A, C | three are right: 3:1 mixture, Au +3, yellow from NOCl and Cl2 (our text has no options) |
| 2024P1_Q11 | Inorganic | 1 | 3 |
| 2024P2_Q12 | Inorganic, left out | 3 | 4 or 5 |
| 2024P2_Q17 | Inorganic, left out | 1 | 2 or 3 |
| 2012P1_Q31 | Physical | A | A, C |
| 2013P2_Q40 | Physical | A | D |
| 2016P1_Q19 | Physical | B | D |
| 2024P1_Q1 | Physical | B | D (2 : 1) |
| 2024P1_Q14 | Physical | A | C |

Organic:

| Question | Stored | Official | | Question | Stored | Official |
|---|---|---|---|---|---|---|
| 2012P1_Q33 | A, C | B, D | | 2018P2_Q8 | 2 | 7 |
| 2013P2_Q22 | B | B, D | | 2018P2_Q14 | C | D |
| 2013P2_Q31 | A | B | | 2019P1_Q17 | 6 | 4 |
| 2014P2_Q26 | A | D | | 2019P2_Q1 | A, B, C, D | A, B |
| 2014P2_Q30 | A | C | | 2020P1_Q4 | B | C |
| 2014P2_Q34 | A | C | | 2021P1_Q1 | A | B |
| 2014P2_Q40 | D | C | | 2021P1_Q6 | 0.80 | 3.20 or 3.90 |
| 2016P1_Q29 | A, B | A, B, C | | 2021P1_Q11 | A, B, C, D | C, D |
| 2016P1_Q30 | B, C | B | | 2021P2_Q1 | A, B, C, D | A, B |
| 2016P2_Q26 | A, D | B, C, D | | 2022P2_Q6 | 3 | 2 |
| 2017P1_Q19 | A, B, C | two names only | | 2023P1_Q3 | A, B, C, D | B |
| 2017P1_Q33 | C | A, acetophenone + NaOH/Br2 | | 2023P1_Q14 | A | D |
| 2017P2_Q31 | A, D | A, B | | 2023P2_Q4 | D | A |
| 2017P2_Q35 | C | D | | 2024P2_Q6 | B, C | C, D |
| 2018P1_Q4 | A, D | B | | 2025P1_Q15 | A | B |
| 2018P1_Q13 | A | C | | | | |
| 2018P2_Q1 | A, D | D | | | | |
| 2018P2_Q2 | B, C | D | | | | |

Many of the wrong organic ones are picture questions whose stored solution only says "option A is correct".

Left out of tests with the correction (`exclude_reason`), besides the 2 that already were: 2012P1_Q33 (text incomplete), 2021P1_Q6 (two
accepted values), 2017P1_Q19, 2017P1_Q33, 2019P2_Q1 and 2019P2_Q7 (our text has no options; the letters are those of the official paper).

The stored `solution_summary` of these questions was not rewritten and may still argue for the old key. Only the three old
`calibration/calibrate_thresholds*.py` scripts read it.

## No usable key stored

2023P2_Q13: 1791. 2024P1: Q3 B, Q8 8120, Q12 909, Q16 A, Q17 C. 2024P2: Q3 D, Q10 41, Q15 93018.
2025P2_Q5 is stored as "D or C, D"; the official key is C, D.

## Wrong entries

- 2015P1_Q39 and Q40 are physics questions. 2023P1_Q15 is a mathematics question.
- 2017P1_Q27 (Kc of 2A + B) and 2020P1_Q5 (2X + Y -> P) are not in those official papers.
- 2025P2_Q8 to Q16 are copies of paper 1. The real paper 2 questions 8 to 16 are missing.
- Not counted as wrong: 2012P1_Q32 belongs to paper 2 (Q36), 2017P2_Q34 and Q36 are the same question.

## More than one answer accepted

| Question | Official |
|---|---|
| 2012P2_Q22 | zero marks to all |
| 2012P2_Q36 | A, C, D or A, D |
| 2014P1_Q24 | A, C or A |
| 2014P1_Q25 | A, B, D or A, D |
| 2014P1_Q31 (left out) | 6 or 7 |
| 2016P1_Q28 | A or A, C |
| 2017P2_Q28 | A, B, C or A, B, C, D |
| 2018P2_Q5 | 5 or 6 |
| 2020P2_Q15 | -2640 to -2620, or -5280 to -5240 |
| 2021P1_Q17 | 9, 13 or 14 |
| 2021P1_Q18 | 8 or 12 |
| 2022P1_Q9 | A, D or D |
| 2022P2_Q4 (left out) | 2, 4 or 6 |
| 2024P2_Q4 | A or B |
| 2024P2_Q13 | 6 or 12 |

## Could not be decided

2017P1_Q36, 2019P1_Q2, Q4, Q6, 2019P2_Q3, Q8, Q15, Q16. Our text has no options, and our copy may use another option order.
The other letters of 2017 paper 1 and 2019 differ from the official ones only because the options are in another order; they were
compared by content.

## What it touches

- The corrections of 2027-01-01 to 2014P2_Q27, 2015P2_Q25, 2018P1_Q3 and 2021P1_Q16 agree with the official keys.
- No inorganic trap rule or statement is wrong because of these keys.
- Saved results were not changed. Re-marking the saved answers as a trial (free) moves each of the 12 models of the main calibration by 0 to 3
  questions of 49, and the 2027-01-01 ladder test by 0 to 2 verdicts a model. A paid rerun is not needed for the keys.
- The 49 questions of the main calibration hold 5 twice (2025P1_Q8 to Q12 and their copies in paper 2), so they are 44 different ones.
