# Pipeline review and implementation list (started 2026-11-27)

We go through the pipeline stage by stage. For each stage: what it does now, what is wrong (with evidence), and the
changes **the author has agreed to**. Only agreed changes are implemented, in the order of the list at the end.
Nothing is changed in code until it is in "Agreed changes".

Subject under review now: **physical**. Stage numbers follow the physical flow (`core/pipeline/qfirst.py`).

| # | Stage | Code | Status |
|---|---|---|---|
| 1 | Formula draw | `adapters.random_formulas` | reviewed; code re-checked 2026-11-27 |
| 2 | Formula fit (Jev) | `qf_draw.best_draw` | code read 2026-11-27; not discussed yet |
| 3 | Design (Gemini 3.1 Pro) + Jev design check | `qf_design` | code read 2026-11-27; not discussed yet |
| 4 | Writing (Gemini 3.7 Flash) + ask / level / blank checks | `qf_writer`, `qf_checks.level_problem` | code read 2026-11-27; not discussed yet |
| 5 | Solving program (GPT-6 Luna) | `qf_coder` | code read 2026-11-27; not discussed yet |
| 6 | Numbers | `qf_numbers` | code read 2026-11-27; not discussed yet |
| 7 | Checks on the finished question (incl. shortcut check) | `qf_checks`, `qf_shortcut` | code read 2026-11-27; not discussed yet |
| 8 | Duplicate check | `core/dedup.py` | code read 2026-11-27; not discussed yet |
| 9 | Ladder (Granite → GLM → MiniMax), trace checker, hint test | `flow.judge`, `trace_check` | code read 2026-11-27; not discussed yet |
| 10 | Refinement when too easy | `qfirst.refine_round` | code read 2026-11-27; not discussed yet |
| 11 | Save (solution writer + checker) | `run_groundup_final.save_accepted` | code read 2026-11-27; not discussed yet |

---

## Stage 1 — Formula draw

**What it does now.** Code picks 3–5 of the engine's formulas, linked by a shared quantity; 70 % of picks prefer a
formula that feeds or takes another's result; formulas already in 2 accepted questions are skipped; at most one
formula whose answer is a word.

**Source material (counted 2026-11-27 from the files):**

| | Count |
|---|---|
| Formula entries in the concept book (`knowledge/concept_book_physical.json`) | 393 |
| In the graph / engine (`knowledge/reaction_graph_physical.json`) | 311 |
| Not in the graph (`knowledge/graph_unmapped_physical.json`) | 82 |
| Usable by the draw now | 298 (13 skipped as used in 2 accepted questions) |

By chapter (concept book / in graph): Stoichiometry 62/59, Kinetics & Nuclear 45/36, Thermodynamics 39/34, Ionic
Equilibrium 37/32, Gaseous State 35/29, Atomic Structure 34/34, **Surface Chemistry 30/5**, Electrochemistry 29/18,
Chemical Equilibrium 27/21, Dilute Solutions 25/20, Thermochemistry 15/14, Solid State 15/9.

**Where the 393 go:**
- 82 never entered the graph. Reason (code): a physical entry becomes a graph edge only if the physical engine has
  Python code for it (`core/engine/physical` `edge_nodes`, used by `tools/graph_rules_physical.tx_nodes`); nobody
  wrote engine code for these 82. (Corrected 2026-11-27: I first said "automatic name matching", which was wrong.)
- All 82 classified one by one (`outputs/physical_unmapped_82_classified.json`): 12 calculable, 3 maybe calculable,
  14 fixed rule with a non-numeric answer, 15 graph reading, 38 plain facts.
- 311 in the graph; 13 of them blocked for now (already in 2 accepted questions); 298 drawable.

**Problems found:**

| # | Problem | Evidence |
|---|---|---|
| 1.0 | 82 entries have no engine code, so they never entered the graph. | `core/engine/physical` `edge_nodes`; `graph_unmapped_physical.json` |
| 1.1 | The 26 Nov audit said all 82 are qualitative ("no formula is missing"). Wrong: 12 are calculable (3 more maybe). | `outputs/physical_unmapped_82_classified.json` |
| 1.3 | The 67 non-numeric entries (14 rules, 38 facts, 15 graph reading) can't be graph edges (the graph holds only steps that compute a number). Their only path, physical fact questions (`core/engine/physical/facts_data.py`, 36 sources), is off: `fact_share = 0` since 2026-11-26 (all 4 accepted were Mains-hard). So they are used nowhere. | `subject_config.py:68`, commit 1700a59 |
| 1.4 | Graph-reading entries (15) can't be used: the writer must write "text only (no graph or figure)". Real papers use graphs (one of the main physical kinds 2019–2025). | `core/pipeline/qf_writer.py` prompt; `outputs/jee_adv_physical_kinds_2019_2025.json` |
| 1.5 | Of the 67 non-numeric entries, 17 appear in JEE Advanced 2019–2025 (7 partly): graph-reading 6 of 15, rules 3 of 14, facts 8 of 38 (14 of the 77 real physical questions). 50 never appear in those years. | keyword scan of `data/jee_advanced` 2019–2025, each hit read by hand (2026-11-27) |
| 1.2 | The 70 % chain preference (`CHAIN_PREFER`) was chosen in the live review and never tested. | `core/pipeline/adapters.py:32` comment |

**Agreed changes:** none yet.

---

## Code check of the whole physical flow (2026-11-27)

The author asked for every stage to be checked against the code, not against notes. Read: `qfirst.py`, `adapters.py`,
`qf_draw.py`, `qf_design.py`, `qf_writer.py`, `qf_checks.py`, `qf_coder.py`, `qf_numbers.py`, `qf_shortcut.py`,
`dedup.py`, `flow.judge`, `refine.py`, `run_groundup_final.build_record`, `models.py`, `subject_config.py`.
Data: `outputs/generated_questions_physical.json` (30 records: 24 question-first, 6 older), the 5 physical logs of
the 26 Nov batch (`outputs/batch_20261126/*physical*.log`, 19 draws), and the calibration files in `knowledge/`.
Counts below were re-run from these files on 2026-11-27.

### Stage 1 re-check
All four statements in "What it does now" match the code (`adapters.py:388-440`). Counts re-run: 393 / 311 / 82 /
13 / 298, same as above. New:

| # | Finding | Evidence |
|---|---|---|
| 1.6 | The 3 physical questions found wrong on 25 Nov (022806, 031247, 041311) are still in the accepted file and are not in `results/rejected.json`. So they still count as "used": formulas 136 and 210 are blocked only because of these wrong questions (both their uses are 022806 and 031247), and formula 3 is blocked partly because of 041311. They are also shown to the designer and writer as "situations already used". | `generated_questions_physical.json`; `results/rejected.json`; `docs/implementation_spec_2026-11-25.md:32-34` |
| 1.7 | `overused_formulas` does not read `results/rejected.json`; `accepted_questions` (stage 3) does. The two "accepted" lists differ. | `adapters.py:364-386`, `qf_design.py:259-283` |
| 1.8 | Code comment says the draw is "truly at random … no graph, chain" condition. Wrong: it is connected and prefers chain links. | `qfirst.py:4-5` |

### Stage 2 — Formula fit (Jev)
**What it does.** Draws 6 sets; Jev scores each on "can this be one natural problem"; the first set at or above
0.504 is taken. On by default (`PHYS_FIT` = "on", `qf_draw.py:121`); the 26 Nov batch ran with it on (`[fit]` lines in
the logs).

| # | Finding | Evidence |
|---|---|---|
| 2.1 | It does separate real JEE formula sets from random ones (AUC 0.93; medians 0.66 vs 0.32). | `knowledge/fit_calibration_physical.json` (53 real, 60 random) |
| 2.2 | The floor 0.504 was set on real sets that are mostly 2 formulas (40 of 53). Our draws are 3–5. Jev's score falls with size: random sets median 0.42 (3 formulas), 0.29 (4), 0.26 (5). | same file |
| 2.3 | Result: the fit almost always picks 3-formula sets. 26 Nov batch: 19 draws → 17 with 3 formulas, 2 with 4, 0 with 5. The draw itself picks 3, 4, 5 equally (`adapters.py:414`). | batch logs, "DRAW" lines |

### Stage 3 — Design
**What it does.** One design per draw (`DESIGN_TRIES = 1`) by Gemini 3.1 Pro at reasoning "low"
(`models.py:33,48`). The designer picks the twist and must name one hidden step. Then Jev checks the design for
invented relation / glued parts / arbitrary condition.

| # | Finding | Evidence |
|---|---|---|
| 3.1 | Code comment says "three designs, the best kept". Code makes one. | `qfirst.py:7` vs `qf_design.py:298` |
| 3.2 | Design check cut-offs come from 28 real designs (3 flagged) and 10 bad ones (10 caught): small sample. | `knowledge/design_coherence_calibration_physical.json` |
| 3.3 | 26 Nov batch, 19 draws: designer said "impossible" 5 times, design check rejected 3, designer never dropped a formula. | batch logs |
| 3.4 | Twists the designer chose: batch 8 inverse, 3 simultaneous. All 24 accepted: inverse 15, condition 6, ratio 2, difference 1, simultaneous 0. | batch logs; `engine.form` in accepted file |

### Stage 4 — Writing + level check
**What it does.** Gemini 3.7 Flash, reasoning "low", 2 drafts per draw; numbers as blanks with ranges. Then Jev's
level score (0 = Main easy … 4 = Advanced hard), floor 1.162.

| # | Finding | Evidence |
|---|---|---|
| 4.1 | When there is a design (the normal path), the writer is NOT shown the real JEE example questions; only the no-design path shows them. The code comment says they are shown. | `qf_writer.py:93-124` vs `:147-148`; `qfirst.py:11-12` |
| 4.2 | The level floor passes 38 of 93 real JEE Main questions. | `knowledge/level_calibration_physical.json` |
| 4.3 | Jev scores our questions higher than real Advanced ones: medians ours 2.33 (11), real Advanced 1.66 (77), real Main 1.04 (93). | same file |
| 4.4 | In the 26 Nov batch it rejected nothing: 22 of 22 drafts passed (scores 1.44–2.58). | batch logs, `[level]` lines |

### Stage 5 — Solving program (the answer key)
**What it does.** GPT-6 Luna writes `solve()` from the blank question. It is also shown the design: route, what to
notice, the trap (`qf_coder.py:232-245`). The engine's steps do each formula; Luna's code decides how they are
joined (which result goes into which input, solving backwards, unit conversions).

| # | Finding | Evidence |
|---|---|---|
| 5.1 | The key is Luna's program. The comment "the engine still decides the answer" overstates it: the joining is Luna's. 022806's wrong key came from that joining (K_c used as K_p). | `qfirst.py:25-27`; `implementation_spec_2026-11-25.md:32` |
| 5.2 | Checks added since then (`role_problems`, `consistency_problems`, `answer_real_problems`, `rate_unit_problems`) each cover one known mistake pattern only. | `qf_checks.py:271-460` |

### Stage 6 — Numbers
Code, no model. Up to 200 value sets from the writer's ranges; kept if the answer is in range, rounding moves it
< 2 %, at least 1 typical mistake changes it, every range value is used (`qf_numbers.py`). Matches the comments. Most
batch questions were filled on the first value set tried. No problem found.

### Stage 7 — Checks on the finished question
| # | Finding | Evidence |
|---|---|---|
| 7.1 | Coherence check comment says "9 of 77 real questions rejected"; the calibration file says 10. | `qf_checks.py:99`; `coherence_calibration_physical.json` (`real_flagged` 10) |
| 7.2 | The shortcut check's "student who misses the step" program is written by Luna, the same model that wrote the key. If that program does not run, the question passes unchecked. Batch: 11 checks → 3 skipped (passed unchecked), 1 rejected (3.6 % gap), 1 rejected (step announced), 6 passed. | `qf_shortcut.py:94-104`; batch logs |

### Stage 8 — Duplicate check
| # | Finding | Evidence |
|---|---|---|
| 8.1 | It matches only the same formulas with exactly the same values. Values are drawn at random, so an exact repeat is almost impossible. It has never fired: 0 `[dedup]` lines in the saved logs. Repeats are caught instead by the text-overlap check (`too_close_to_past`) in stage 7. | `dedup.py`; `grep "[dedup]" outputs` |

### Stage 9 — Ladder
**What it does.** Granite 4.2 8B first; GLM-5.3-Flash only if Granite fails; MiniMax M3 only if GLM fails.
"Solved" = answer matches Luna's key, by code. Granite solves → too easy. Otherwise accepted, unless the trace
checker labels Granite's failure a slip / hallucination / too long / unexplained, or the question is held as flawed.

| # | Finding | Evidence |
|---|---|---|
| 9.1 | Acceptance needs only Granite to fail. Granite fails 32.1 % of easy Main questions (its own calibration). | `flow.py:538-552`; `models.py:105-107` |
| 9.2 | GLM and MiniMax only set the label; they never stop acceptance. Labels of the 24 accepted: GLM first 11, MiniMax first 9, none 4. | `flow.py:553`; accepted file |
| 9.3 | If the key is wrong, a model that gets the right answer counts as failing, so a wrong key looks hard. The only guard is when all called models agree within 2 % on one other answer. The 3 known-wrong questions were all accepted (GLM matched the key in 2, MiniMax in 1). | `flow.py:434-451`; accepted file |
| 9.4 | 4 of 24 accepted were solved by no model. For these, nothing but Luna's program supports the key. | accepted file (`ladder_first_solver` None) |
| 9.5 | The hint test is run and saved but does not affect acceptance. `recall` is always False, so every record is tagged "closed_book". | `flow.py:571-586`; `run_groundup_final.py` `tags` |
| 9.6 | "advanced" vs "mains_hard" uses the stage 4 level floor; all 11 GLM-solved accepted questions scored ≥ 1.81, so "mains_hard" has never been given. | `flow.py:555-567`; accepted `jev_level` |
| 9.7 | Old comments: the ladder note still talks of phi-4 / Llama (`flow.py:556-560`); `qfirst.py:22` and `subject_config.py` still mention a "verifier", removed 19 Nov. | those lines |

### Stage 10 — Refinement
Granite solved it → Jev picks one of 7 reasons (the "add a formula" reason is switched off, `qfirst.py:286`) →
the writer rewrites with that reason's fixed instruction. A new design is made only when the reason changes the
twist. At most 3 rounds (`flow.MAX_ROUNDS`). 20 of 24 accepted passed with no refinement, 4 after one. Nothing
found that differs from the code comments.

### Stage 11 — Save
The solution writer (Gemini 3.8 Flash) explains the key; the checker (Claude Haiku 5.5) checks the solution against
the key, not the key itself (`flow.checked_solution`). 23 of 24 accepted: "verified"; 1 saved with no solution
("writer_failed"). No problem found beyond 9.5's tag.

---

## Agreed changes (implementation order)

_Each entry: stage, file, what changes, how it is tested._

1. Stage 1, findings 1.6 and 1.7 — **done 2026-12-31**: `overused_formulas` (`core/pipeline/adapters.py`) skips questions
   in `results/rejected.json`; 022806, 031247 and 041311 rejected. Formulas 3, 136, 210 drawable again (301 drawable).
   Test: `test_rejected_questions_do_not_use_up_formulas`.
