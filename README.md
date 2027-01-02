# JEE Advanced Chemistry Question Generator

A pipeline that writes JEE-Advanced-style chemistry questions for **physical**, **inorganic** and
**organic** chemistry, and measures each one before it enters the dataset.

The answer key never comes from a language model. It is computed in code: a chemistry engine for
physical formulas, property tables for inorganic species, and RDKit reaction rules for organic
schemes. Models only design and write the question, solve it as a student would, and explain
their mistakes. Everything that decides acceptance (grading, checks, the key) runs in code.

---

## Contents

1. [How it works](#how-it-works)
2. [Quick start](#quick-start)
3. [Commands](#commands)
4. [The three subjects](#the-three-subjects)
5. [Models](#models)
6. [Checks and acceptance](#checks-and-acceptance)
7. [Results and human review](#results-and-human-review)
8. [Calibration](#calibration)
9. [Knowledge base](#knowledge-base)
10. [Repository layout](#repository-layout)
11. [Documentation](#documentation)
12. [Operational notes](#operational-notes)

---

## How it works

Every subject follows the same **question-first** pattern. Only the draw and the way the key is
computed differ between subjects.

```
Draw        pick the chemistry: formulas (physical), a reaction chain (inorganic),
   │        or a start molecule and a 4-6 step scheme (organic)
Design      the designer plans ONE question around a hidden link; Jev checks the design
   │
Write       the writer writes the stem (and options as checkable claims)
   │
Key         code computes the answer: a program over engine steps (physical),
   │        or code decides every claim (inorganic, organic)
Checks      no stated intermediate, every step matters, not a copy, coherent, level check
   │
Judge       duplicate check → solver ladder (closed book, weakest first) →
   │        grading by code → insight-hint tests
   ├─ weakest solver solves it  → too easy → refine (new twist / one more step), up to 3 rounds
   └─ weakest solver fails it   → accepted
   │
Save        question + readable solution (every calculation checked in code,
            then by the solution checker) → outputs/ and results/
```

### Commitments enforced in code

1. **The key is computed.** No model writes or approves an answer key.
2. **No model checks its own family's work.** Google designs and writes, OpenAI writes the
   solving program, IBM / Z.ai / MiniMax solve, Anthropic checks the written solution, Qwen
   checks the solvers' traces, and Jev (TypeSafe) judges fit, level and coherence.
3. **Grading is code only.** Solved means the answer is within 1 % of the key (option letters and
   text answers are matched by shape). An answer code cannot read counts as not solved.
4. **Failed runs are held, never dropped.** A question whose solver calls fail is parked and
   re-judged; after repeated failures it moves to an on-hold file for later reruns.
5. **Facts are never overwritten by judgements.** Each solver's record keeps the raw
   `answer_matches` and `counts_as_solved`; a question keeps `council_n_correct` beside
   `council_n_solved`.

### Why the ladder and the hint tests

The ladder measures how hard a question is; it never decides the answer, which is already
computed. Solvers are called weakest first, and a stronger one is called only when every weaker
one failed, so most questions cost one cheap call. A failure can mean the question is hard, but
it can also mean the wording was unclear. The **insight hint** (written by code) names the kind of
step the solver missed; if the solver then solves it, the failure came from that step, not from
the wording.

`docs/PIPELINE.md` maps every stage to the function and file that does it.

---

## Quick start

**Requirements:** Python 3.12+, an [OpenRouter](https://openrouter.ai/) key. An
[airouter.in](https://airouter.in/) key is optional and is used when OpenRouter does not work (no credit, a refused key, an outage).

```bash
pip install -r requirements.txt      # openai, sympy, scipy, pint, rdkit, reportlab
cp .env.example .env                 # then set OPENROUTER_KEY=... (and optionally AIROUTER_KEY=...)
```

`.env` is gitignored. Never commit keys.

**Generate one question:**

```bash
python run_groundup_final.py --subject physical
python run_groundup_final.py --subject inorganic
python run_groundup_final.py --subject organic
```

**Generate a batch with a spending cap (US dollars, as OpenRouter reports it):**

```bash
python generate_questions.py --physical 5 --inorganic 5 --organic 5 --max-spend 2.00
```

**Run the offline tests (no API calls):**

```bash
python -m unittest discover -s tests -t .
python tools/audit_engine.py            # checks every physical chain of up to 3 steps
```

---

## Commands

### `run_groundup_final.py` — one question

| Flag | Meaning |
|---|---|
| `--subject {physical,inorganic,organic}` | subject (default `physical`) |
| `--chapter "<name>"` | restrict draws to one chapter of the subject's graph |
| `--seed N` | random seed |
| `--max-run-spend USD` | start no new draw or refinement round past this spend (default 0.45; 0 = no cap) |
| `--flow {question,engine}` | physical: question first (default) or the older engine-first loop |
| `--kind {auto,chains,facts}` | physical: chain question or fact (statement) question |
| `--designer MODEL`, `--coder MODEL` | try another OpenRouter model for one run |
| `--rerun-held` | judge every on-hold question again first (e.g. after a fix) |
| `--resume` | organic: continue from the stage where the last run stopped |

### `generate_questions.py` — batches

| Flag | Meaning |
|---|---|
| `--physical N --inorganic N --organic N` | questions per subject |
| `--physical-chapter`, `--inorganic-chapter`, `--organic-chapter` | per-subject chapter limit |
| `--order` | subject order (default `organic,inorganic,physical`) |
| `--max-spend USD` | stop the batch at this total spend |
| `--max-consecutive-failures N` | give up on a subject after N runs in a row accept nothing (default 6) |
| `--child-timeout S` | time limit per run (default 1800 s) |

The full console of every run is appended to `outputs/batch_run.log`.

### Review and inspection tools

```bash
python tools/evaluate.py --subject physical      # acceptance, solved vs correct, traps, spend
python tools/results.py pending                  # questions awaiting a human score
python tools/results.py score <id> 3 --rationale "..."   # 0-3 human score
python tools/results.py reject <id> --reason "..."       # remove from the final set (never re-added)
python tools/results.py promote                  # copy missing accepted questions into results/
python tools/results.py queue                    # items code could not settle
python tools/results.py dismiss <reason> <subject> <item_id> --note "..."

python tools/step_by_step.py draw                # physical, one stage at a time:
                                                 # draw, design, write, solve, numbers, check, judge, save, solution
python tools/step_by_step.py real                # a real JEE Advanced question through the pipeline (never saved)
```

### Environment switches

| Variable | Effect |
|---|---|
| `OPENROUTER_KEY` | required |
| `AIROUTER_KEY` | optional fallback router |
| `LLM_ROUTER=airouter` | send calls to airouter.in instead of OpenRouter |
| `PHYS_FIT=off` | skip Jev's formula-fit scoring in physical draws |
| `INORG_ONLY=linked\|products\|system\|list\|statements` | make only that inorganic question kind (linked is on by default for 25 % of draws, the others are off) |

---

## The three subjects

### Physical — formulas and a solving program

| Stage | What happens | File |
|---|---|---|
| Draw | 3-5 engine formulas, each sharing a quantity with one already drawn; Jev scores 6 sets, the best is used; a twist is drawn (inverse, ratio, difference, simultaneous, condition) | `core/pipeline/qf_draw.py` |
| Design | one design around a hidden link; Jev checks it with cut-offs calibrated on real JEE designs | `qf_design.py` |
| Write | every number is a blank `[[name]]` with a realistic range, plus a range for the answer | `qf_writer.py` |
| Solve | the coder writes `solve()` from the question **with its blanks**, before any number exists; it may call only the drawn engine formulas | `qf_coder.py`, `core/engine/sandbox.py` |
| Numbers | code (no model) picks values until the answer is in range, robust to rounding (≤ 2 %), changed by at least 2 typical mistakes, and uses every value | `qf_numbers.py` |
| Checks | no stated intermediate, every formula matters, not a copy; Jev coherence and level checks | `qf_checks.py` |
| Refine | too easy → Jev ranks 8 reasons; code applies the likeliest (new twist, one more formula); up to 3 rounds | `refine.py`, `qfirst.py` |

**Why the program is written before the numbers.** The coder sees only blanks, so it cannot
work backwards from a chosen answer; it must encode the chemistry the question describes. The
numbers are then picked by code by running that program, so the printed values and the key always
agree, and a value set is rejected if rounding moves the answer by more than 2 % or if typical
mistakes would still give the right answer.

#### The physical engine (`core/engine/`)

Every computable concept-book entry is a **step**: a computation between two graph nodes, with its
inputs, its answer, the constants a question must state, and the typical mistakes a student makes
at that step. Chaining steps wires each step's outputs into the next by name; the inputs left over
are exactly what the question must give.

- **Traps are computed, not described.** Each mistake's wrong value is run through the rest of the
  chain, so a trap is the final answer a student making that mistake would write.
- **Coherence.** Steps link only through the same quantity (a rate-increase factor is not a rate
  constant; ΔT is not an osmotic pressure), role tags keep one substance through a chain (a
  titration's NaOH cannot become a dissociating gas), and chains cross chapters only along bridges
  where the quantity means the same thing.
- **Constants are always stated** (R, F, N_A, half-lives, molar volume, atomic masses), so a
  convention can never turn a right answer wrong. So is any value books disagree on (C_v of a
  linear triatomic gas is stated as 7R/2).
- **Nothing stated twice.** A question never states a value its other data already fix. A step
  hands on what it fixes (a Nernst EMF's 298 K, a cell's ΔS) and derives what follows (n of a gas
  from P, V, T). `tools/audit_engine.py` checks every chain of up to three steps offline.

The engine holds **311 physical steps** across all twelve chapters, including every formula used
by the JEE Advanced physical questions of 2012-2025 (`docs/advanced_formula_map.md`).
The 82 concept-book entries that are facts, classifications or plot readings can become **fact
questions**: four statements built by code from category tables or true/false pools, asked as
"one or more correct", "exactly one correct" or "exactly one incorrect". They are off by default
(`fact_share` 0 in `subject_config.py`); `--kind facts` makes one.

#### The older engine-first flow (`--flow engine`)

Before question-first, physical questions were made engine first: walk the knowledge graph for a
chain the engine can compute, let the writer pick a value for every input, compute the answer and
traps, then write the stem around those exact inputs. A **chemistry gate** checked the stem: an
extractor model copied the stated facts into a form, and code compared every value (within 0.1 %),
the asked quantity and every constant; a mismatch made the writer rewrite the stem. The flow is
kept for comparison and its tests.

### Inorganic — reaction chains and code-checked claims

A random walk of 2-4 reactions in the inorganic graph, kept only if a later species has a property
code can compute. The designer picks which species stay hidden, what is asked and the format
(`msq`, `mcq_correct`, `mcq_incorrect`, `count`, `identify`); the writer writes every option as a
**claim** (species, property, value), and code decides each claim from the property tables in
`core/engine/inorganic/`.

Question kinds: **hidden products** (`inorg_products.py`) and **one reaction system with products
as letters** (`inorg_system.py`); a species-list kind (`inorg_list.py`) exists but is off by default.
Flow: `core/pipeline/inorg_qfirst.py`.

### Organic — reaction schemes computed with RDKit

A real starting molecule (`core/engine/organic/pool.py`) and a 4-6 step scheme with one or two
branch points. Every step is computed by an RDKit rule (174 rules in `core/engine/organic/rules.py`),
and compounds are labelled P, Q, R, …. Code prints the scheme; the writer writes the lead and the
options as claims; code decides every claim (structure, formula, stereocentres, tests, …).
A blind per-step check holds any scheme whose step another model does not confirm.

Formats: `msq`, `mcq_correct`, `count`, `integer`. Flow: `core/pipeline/org_qfirst.py`.

---

## Models

All calls go through OpenRouter first and airouter.in when OpenRouter does not work. The
roster lives in `core/models.py`.

| Role | Model | Does |
|---|---|---|
| Designer | `google/gemini-3.1-pro-preview` | plans one question per draw |
| Writer | `google/gemini-3.7-flash` | writes the question and every rewrite |
| Coder | `openai/gpt-6-luna` | physical: writes the solving program; organic: blind step check |
| Jev | `typesafe/jev-1.14` (Decisions API) | formula fit, design, level and coherence checks, why a question was too easy |
| Ladder | `ibm-granite/granite-4.2-8b` → `z-ai/glm-5.3-flash` → `minimax/minimax-m3` | closed-book solves, weakest first; each step runs only if the steps below failed |
| Trace checker | `qwen/qwen3.8-flash` | reads the solvers' working to tell a hard question from a flawed one |
| Solution writer | `google/gemini-3.8-flash` | readable solution for accepted questions |
| Solution checker | `anthropic/claude-haiku-5.5` | checks the written solution line by line |
| Extractor | `deepseek/deepseek-v4-flash-0731` | physical engine-first flow only: chemistry gate |

The **difficulty label** saved with a question records which ladder step first solved it
(`advanced`, `advanced_medium`, `hard_advanced`, `mains_hard`). The level of a question is set by
the human score (see [Results](#results-and-human-review)).

---

## Checks and acceptance

- **Duplicate check** — a signature of the engine steps and inputs; organic also blocks schemes
  sharing 3+ compounds with an accepted one.
- **Ladder** — a question is accepted when the weakest solver (Granite) fails it, and too easy
  when it solves it.
- **Hint tests** — an insight hint written by code separates failures caused by wording from
  failures caused by the step itself.
- **Review queues** — `outputs/queue_<reason>_<subject>.json` (`engine_unknown`,
  `gate_unreadable`, `engine_wrong`, `objection_unresolved`, `ladder_consensus`, `unconfirmed_key`,
  `step_disagreement`, `question_flawed`); list with
  `tools/results.py queue`, clear with `dismiss`.
- **Parking** — if a solver call fails, the question is parked in
  `outputs/pending_questions_<subject>.json` and judged first on the next run. After 3 failed
  rechecks it moves to `outputs/on_hold_questions_<subject>.json`; `--rerun-held` judges those again.

---

## Results and human review

### The 138-question set

The question set behind our write-up is in `data/generated_questions_138/`: **138 questions**
generated between 19 and 26 November 2026, pooled from two machines.

| Subject | Questions | Recorded spend | Per question |
|---|:---:|:---:|:---:|
| Physical | 41 | $7.86 | $0.19 |
| Organic | 39 | $3.86 | $0.10 |
| Inorganic | 58 | $0.89 | $0.015 |
| **Total** | **138** | **$12.61** | **$0.09** |

Spend is everything recorded, including runs that produced nothing, divided by the questions kept.
Failed calls and timeouts were not always recorded, so treat these as representative costs.

**Pipeline labels** (the ladder step that first solved each question): `advanced` 91,
`advanced_medium` 32, `hard_advanced` 8, `mains_hard` 7.

**Review.** Each question was rated once by an AI reviewer (Claude), not by experts:
10 were wrong and 18 were repeats (4 near-repeats, plus 14 copies of one question), which left
110 rated questions: 64 Mains medium or easier, 24 Mains medium-hard and 22 Advanced (hard JEE Main
counted as Advanced).

How well the labels track the ratings (Spearman ρ, with p from 20,000 within-subject shuffles):

| Subject | Rated | ρ | p | Pairs in the right order |
|---|:---:|:---:|:---:|:---:|
| All | 110 | 0.09 | 0.42 | 58 % |
| Physical | 36 | 0.37 | 0.025 | 76 % |
| Organic | 35 | 0.02 | 1.0 | 52 % |
| Inorganic | 39 | 0.03 | 0.88 | 53 % |

Outside physical, the label a question gets says little about how hard it is.

### Working files

Accepted questions are written to `outputs/generated_questions_<subject>.json` (raw run output,
with a full attempt log in `*_attempts.jsonl`) and copied into the final sets in `results/` with
empty human-review fields. Existing scores are never overwritten. The `results/` files are the
working sets of the machine that last ran the pipeline, not the 138-question set: 78 of their 102
questions are among the 138, and the rest come from runs outside 19-26 November.

| File | Subject | Questions |
|---|---|:---:|
| `results/generated_questions_physical_final.json` | Physical | 30 |
| `results/generated_questions_inorganic_final.json` | Inorganic | 55 |
| `results/generated_questions_organic_final.json` | Organic | 17 |
| `results/rejected.json` | questions removed from the final sets | — |

What each run writes to `outputs/`:

| File | Contents |
|---|---|
| `generated_questions_<subject>.json` | every accepted question, with its engine trace, solver records and solution |
| `generated_questions_<subject>_attempts.jsonl` | every attempt: passes, rejections, solver results, the per-question notebook |
| `coverage_state_<subject>.json` | how often each edge, chapter and trap type was used, so rare ones are drawn first |
| `pending_questions_*.json`, `on_hold_questions_*.json` | parked and held questions |
| `queue_<reason>_<subject>.json` | review queues |
| `batch_run.log` | timestamped console of `generate_questions.py` |

**Human score (0-3)**, set with `tools/results.py score`:

| Score | Meaning |
|:---:|---|
| 0 | Wrong — chemically or mathematically incorrect or contradictory |
| 1 | JEE Mains level — multi-step, standard mechanisms or multi-formula calculations |
| 2 | Between JEE Mains and JEE Advanced — medium Mains to easy or borderline Advanced |
| 3 | JEE Advanced level — multi-concept integration, a non-obvious step |

Each question stores `human_eval_score`, `human_eval_level` and `human_eval_rationale`.

---

## Calibration

The yardstick is real JEE Advanced: `calibration/anchor_calibration.py` blind-solves real
numerical questions (2021-2025, keys checked against published solutions) and grades them against
the official key in code.

```bash
python calibration/anchor_calibration.py --council --strong <model>   # same call as the ladder
python calibration/anchor_calibration.py --set mains --council         # JEE Mains set instead
python calibration/anchor_calibration.py --regrade                     # re-score saved answers, no API calls
```

It shows how hard real JEE Advanced questions are for the solver models: the yardstick that
generated questions are compared against. Answers are read with `core.answers.numeric_value`
(fractions such as 11/51, × 10ⁿ, labels and units). `--workers N` solves questions in parallel.

The answer keys were checked against published solutions: eight keys were corrected and one
transcription fixed (each change keeps `was` / `now` / `sources` in the question record), and five
items are excluded through `exclude_reason` (missing paragraph text, a missing plot, or a disputed
key).

Solve rates on the real numerical set (n ≈ 49; numeric-only, figure-dependent items dropped,
so each rate is roughly ±7 points):

| Model | Solved |
|---|:---:|
| `gpt-6-luna` | 45 / 49 (92 %) |
| `qwen3.8-flash` | 44 / 49 (90 %) |
| `qwen3.5-35b-a3b` | 42 / 48 (88 %) |
| `minimax-m3` | 36 / 43 (84 %) |
| `glm-5.3-flash` | 35 / 49 (71 %) |
| `llama-4-maverick` | 33 / 49 (67 %) |
| `gpt-oss-120b` | 30 / 49 (61 %) |
| `granite-4.2-8b` | 21 / 48 (44 %) |

MiniMax M3's rate is over the 43 answers code could read. Counted over all 49 questions it is
36 / 49 (73 %), the figure our write-up uses.

Results files: `calibration/anchor_calibration_results_<model>[_council].json` (`_mains` variants
hold the JEE Mains runs). The design, level, fit and coherence cut-offs Jev uses are calibrated by
`tools/calibrate_*.py` and stored in `knowledge/*calibration*.json`.

---

## Knowledge base

Each subject has a concept book and a knowledge graph with the same schema, built by
`tools/build_graph.py`:

| Subject | Graph | Nodes are | Size |
|---|---|---|---|
| Physical | `knowledge/reaction_graph_physical.json` | physical quantities | 185 nodes / 238 edges |
| Inorganic | `knowledge/reaction_graph_inorg.json` | chemical species | 354 nodes / 407 edges |
| Organic | `knowledge/reaction_graph.json` | functional-group classes | 57 nodes / 198 edges |

```bash
python tools/build_graph.py --subject physical
python tools/build_graph.py --subject inorganic
python tools/build_graph.py --subject organic --overwrite-organic   # replaces the hand-curated graph
```

**How the graphs are used.** An edge is one concept-book transformation (a reaction, or a formula
step for physical). A chain is a walk through the graph: each step starts at the node where the
previous one ended, whatever chapter its edge belongs to, so a question can run e.g. Gaseous State
→ Stoichiometry. A question's `chapter` is the chapters its chain passes through, in order (also
stored as the list `chapters`), and the solvers' closed-book sheet covers those chapters.
`--chapter` restricts chains to one chapter instead; a wrong value prints the valid ones.

- **Physical** edges come from the engine, so every edge is a computation it can do. A step that
  keeps the same quantity (a dilution, Boyle's law) is a self-loop.
- **Inorganic** edges take substrate and product from both sides of the reaction together, so the
  two always share an element. A soluble salt is also linked to the ion it releases
  (K₂Cr₂O₇ → Cr₂O₇²⁻), so a chain can continue with the ion's reactions. These 24 links are not
  concept-book entries; they are marked `"synthetic": true` and follow standard solubility rules
  (no AgCl → Cl⁻).
- **Organic** nodes are functional-group classes. The graph was curated by hand after it was
  built, so `build_graph.py` refuses to rebuild it without `--overwrite-organic`.

Where an edge has several concept-book entries, `chain_txs()` (`core/graph_traversal.py`) picks
them so that, wherever possible, step N's product is literally step N+1's substrate. The build
rules live in `tools/graph_rules_inorganic.py` and `tools/graph_rules_physical.py`. Entries that
are facts rather than steps (shapes, trends, classifications) stay out of the graph and are listed
in `knowledge/graph_unmapped*.json`.

| File | Role |
|---|---|
| `concept_book.json`, `concept_book_inorg.json`, `concept_book_physical.json` | per-subject concept books |
| `reaction_graph*.json` | knowledge graphs |
| `graph_unmapped*.json` | entries left out of each graph |
| `inorg_blocked_edges.json`, `inorg_condition_variants.json` | inorganic graph audit decisions |
| `reaction_orders.json` | ordering dimensions (acidity, nucleophilicity, …) |
| `node_labels.json` | display names for organic graph nodes |
| `*calibration*.json` | calibrated cut-offs for Jev's checks |
| `molecule_constructor.json`, `qualitative_tests.json` | reference data, not read by the pipeline |

### Data (`data/`)

| Path | Contents |
|---|---|
| `jee_advanced/*.json` | JEE Advanced papers 2012-2025 (calibration, `step_by_step.py real`) |
| `jee_mains/` | JEE Mains questions (Mains calibration set) |
| `seeds/meta_tag_norm_stats_{inorganic,physical}.json` | z-score baselines for the meta tags saved at acceptance (organic uses `calibration/meta_tag_norm_stats.json`) |
| `seeds/*.json` (others) | seed questions and JEE chemistry statistics; reference only |
| `chapterwise/*.json` | per-chapter concept maps; reference only |
| `raw_papers/` | official papers, kept locally, not in git |

---

## Repository layout

```
run_groundup_final.py     generate one question
generate_questions.py     batch driver: N questions per subject, spending cap
subject_config.py         per-subject paths and settings (source of truth)
core/
  engine/                 base (steps, chains, traps), chem, forms, facts, sandbox (runs programs)
    physical/             311 formula steps across 12 chapters
    inorganic/            species, property tables
    organic/              RDKit rules, scope, start-molecule pool, claim properties
  pipeline/
    qfirst.py + qf_*.py   physical question-first stages (draw, design, writer, coder, numbers, checks)
    inorg_*.py            inorganic flow and question kinds
    org_*.py              organic flow, start picker, step check
    flow.py               judging (ladder, grading, hints) shared by all subjects
    refine.py             Jev calls and refinement cases
    trace_check.py        solver-trace checker
    gate.py, queues.py    chemistry gate, review queues
  models.py               model roster, routers, spend tracking
  answers.py              reading and comparing answers
  dedup.py, coverage.py, blackboard.py, graph_traversal.py, meta_tags.py, solution_check.py, llm.py
knowledge/                concept books, graphs, calibrated cut-offs
data/                     JEE papers, seeds, chapter maps
calibration/              anchor solve rates, ladder studies, norm stats
tools/                    step_by_step, results, evaluate, audits, calibrate_*, build_graph
tests/                    offline tests (engine answers, pipeline runs, regressions)
results/                  final question sets with human-review fields
outputs/                  run output: accepted questions, attempt logs, queues, coverage, batch logs
docs/                     design notes, change log, reviews
```

All scripts resolve paths from their own location and read `.env` from the repo root.

---

## Documentation

| File | What it covers |
|---|---|
| `docs/PIPELINE.md` | every stage → function → file (start here) |
| `docs/Flow.md` | how data moves through the system |
| `docs/ChangeLog.md` | every change, with date and reason |
| `docs/Decisions.md` | design decisions and why |
| `docs/pipeline_overview.html` | architecture page |
| `docs/advanced_formula_map.md` | JEE Advanced physical formulas → engine steps |
| `docs/jee_advanced_question_types_2019_2025.md` | question kinds in real papers |
| `docs/what_we_tried.md` | approaches tried and their results |
| `docs/live_review_*.md`, `docs/pipeline_review_*.md` | hand reviews of live runs and stages |

---

## Operational notes

- **Python:** 3.12+; `python` or `python3`, any platform.
- **Spend:** every run prints its spend; `--max-run-spend` caps one run, `--max-spend` caps a batch.
- **Figures:** no OCR or images in the pipeline; questions that need a figure are not generated.
- **Constants:** values such as R, F, N_A and atomic masses are always stated in the question, so a
  convention can never make a right answer wrong.
- **Nomenclature:** generated questions use IUPAC names.
