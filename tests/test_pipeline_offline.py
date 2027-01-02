"""End-to-end pipeline runs with scripted model replies (no API calls, no cost).

Run:  python -m unittest tests.test_pipeline_offline
"""

import json
import os
import re
import shutil
import sys
import tempfile
import unittest
from unittest import mock

import run_groundup_final as entry
from core import dedup, models
from core.pipeline import adapters, flow, forms_layer, gate, queues

CHAIN = [1, 4]          # mass -> moles -> gas volume at 1 atm, 273 K (answer 2.24 L for 4.4 g CO2)


class FakeModels:
    """Scripted replies keyed on the role and on what the prompt asks for."""

    def __init__(self, council_answers, hint_answers=None, verdicts=None, refine_mode="reword", fail_council=False):
        self.council_answers = council_answers          # model slug -> final answer
        self.hint_answers = hint_answers or {}           # model slug -> answer after a hint
        self.verdicts = verdicts or {}                   # answer string -> verifier dict
        self.refine_mode = refine_mode
        self.fail_council = fail_council
        self.calls = []

    def __call__(self, role, model, system, user, **kw):
        self.calls.append(role)
        if role in ("generator", "refiner") and "invent a concrete" in user:
            return {"coherent": True, "scenario": "carbon dioxide gas",
                    "values": {"s0.mass": 4.4, "s0.molar_mass": 44}}
        if role in ("generator", "refiner") and "Write one JEE" in user:
            return {"stem": "4.4 g of CO2 (molar mass 44 g mol⁻¹) is collected. Taking the molar volume "
                            "at 1 atm and 273 K as 22.4 L, find the volume of the gas. Give the answer in L, to 3 significant figures."}
        if role in ("generator", "refiner") and "too easy" in user:
            return {"mode": self.refine_mode, "feedback": "hide the molar volume cue"}
        if role in ("generator", "refiner") and "misread" in user:
            return {"hint": "The volume is asked at 1 atm and 273 K."}
        if role == "extractor":
            section = user.split("What does the question ask for?")[1].split("3) For each constant")[0]
            opts = dict(re.findall(r"^(\d+)\. (.+)$", section, re.M))
            asked = next(int(k) for k, v in opts.items() if v.startswith("volume of the gas"))
            n_const = user.count("molar volume of an ideal gas")
            return {"values": {"s0.mass": 4.4, "s0.molar_mass": 44}, "asked": asked,
                    "constants_stated": [True] * max(1, n_const)}
        if role == "council":
            if self.fail_council and model == models.LADDER[2][1]:
                raise RuntimeError("503 provider overloaded")
            hinted = "A teacher adds this hint" in user
            ans = (self.hint_answers if hinted else self.council_answers)[model]
            return {"working": f"n = 4.4/44 = 0.1 mol; V = ... = {ans}",
                    "answer": f"[TYPE: stoichiometry] [CALC_VALUE: {ans}] [CALC_UNIT: L] [SUBSTANCE: CO2]",
                    "objection": None}
        if role == "verifier":
            ans = re.search(r"STUDENT'S FINAL ANSWER: (\S+)", user).group(1)
            return self.verdicts.get(ans, {"verdict": "wrong", "failure_type": "genuine_difficulty",
                                           "failed_step": 2, "reasoning": "used the wrong molar volume"})
        if role == "solution_checker":
            return {"errors": []}
        if role == "solution_writer":
            return {"solution": "n = 0.1 mol; V = 0.1 × 22.4 = 2.24 L."}
        raise AssertionError(f"unexpected call: {role}")


class _Env:
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        cfg = entry.get_subject_config("physical")
        self.cfg = dict(cfg, output_file=os.path.join(self.tmp, "out.json"),
                        pending_file=os.path.join(self.tmp, "pending.json"),
                        coverage_state_file=os.path.join(self.tmp, "cov.json"))
        self.patches = [
            mock.patch.object(entry, "get_subject_config", lambda s: self.cfg),
            mock.patch.object(models, "key_is_set", lambda *a: True),
            mock.patch("core.pipeline.qf_checks._level_floor", lambda *a, **k: None),   # never Jev's level check in tests
            mock.patch.object(dedup, "STORE", __import__("pathlib").Path(self.tmp, "seen.json")),
            mock.patch.object(queues, "_OUT", self.tmp),
            mock.patch.object(forms_layer, "FORM_WEIGHTS", {"forward": 1}),   # these fakes answer the forward chain
            mock.patch("tools.results.promote", lambda *a, **k: 0),
            mock.patch.object(adapters.PhysicalAdapter, "candidates", self._fixed_candidates),
            mock.patch.object(entry, "compute_meta_tags_for_subject", lambda *a, **k: {"stub": True}),
        ]
        for p in self.patches:
            p.start()
        # the dedup default argument was bound at import time
        self.dd = [mock.patch.object(dedup.duplicate_of, "__defaults__", (dedup.STORE,)),
                   mock.patch.object(dedup.record, "__defaults__", (dedup.STORE,))]
        for p in self.dd:
            p.start()

    def tearDown(self):
        for p in self.dd + self.patches:
            p.stop()
        shutil.rmtree(self.tmp, ignore_errors=True)

    @staticmethod
    def _fixed_candidates(self_adapter, coverage, chapter=None, n=6, exclude=()):
        plan = self_adapter.plan(CHAIN)
        cand = {"edges": [f"e{t}" for t in CHAIN], "nodes": ["mass", "moles", "gas_volume"],
                "chapters": ["Stoichiometry"], "txs": CHAIN, "trap_ids": [], "weight": 1.0,
                "description": "", "_steps": plan.steps, "_plan": plan}
        return [] if tuple(cand["edges"]) in exclude else [cand]

    def _run(self, fake, kind="chains", extra=()):
        with mock.patch.object(models, "ask_json", fake), \
                mock.patch.object(sys, "argv", ["run_groundup_final.py", "--subject", "physical", "--seed", "1",
                                                "--kind", kind, "--flow", "engine", *extra]):
            return entry.main()

    def _records(self):
        if not os.path.exists(self.cfg["output_file"]):
            return []
        with open(self.cfg["output_file"], encoding="utf-8") as f:
            return json.load(f)



class FakeFactModels:
    """Fact questions: the generator copies the options; members answer with letters taken
    from the key that the engine stored (read back from the stem's TRUE/FALSE trace)."""

    def __init__(self, member_letters):
        self.member_letters = member_letters      # slug -> function(answer_letters) -> reply
        self.calls = []

    def __call__(self, role, model, system, user, **kw):
        self.calls.append(role)
        if role in ("generator", "refiner") and "multiple-choice question" in user:
            lead = user.split("copy this question sentence\nEXACTLY:\n")[1].split("\n")[0]
            opts = user.split("with their letters:\n")[1].split("\n\nDo not add")[0]
            return {"stem": f"Consider the following.\n{lead}\n{opts}"}
        if role in ("generator", "refiner") and "too easy" in user:
            return {"mode": "new_inputs", "feedback": "use other statements"}
        if role == "council":
            letters = self.member_letters[model](self.key).replace(" and ", "")
            return {"working": "checked each statement",
                    "answer": f"[TYPE: fact] [CALC_VALUE: {letters}] [CALC_UNIT: none] [SUBSTANCE: null]",
                    "objection": None}
        if role == "verifier":
            from core.engine.facts import letters_of
            ans = letters_of(re.search(r"STUDENT'S FINAL ANSWER: (.*)", user).group(1))
            return {"verdict": "correct"} if ans == self.key else \
                {"verdict": "wrong", "failure_type": "genuine_difficulty", "failed_step": 1}
        if role == "solution_checker":
            return {"errors": []}
        if role == "solution_writer":
            return {"solution": "Each statement checked."}
        raise AssertionError(f"unexpected call: {role}")


class PipelineOffline(_Env, unittest.TestCase):
    """Ladder order: models.LADDER = [granite-4.2-8b, glm-5.3-flash, minimax-m3]."""

    def test_accepts_and_labels_by_first_solver(self):
        slugs = [s for _, s in models.LADDER]
        fake = FakeModels(
            council_answers={slugs[0]: "2.45", slugs[1]: "2.24", slugs[2]: "2.24"},
            hint_answers={slugs[0]: "2.24"},
            verdicts={"2.24": {"verdict": "correct"}})
        self.assertEqual(self._run(fake), 0)
        recs = self._records()
        self.assertEqual(len(recs), 1)
        r = recs[0]
        self.assertEqual(r["answer"], 2.24)
        # GLM first: hard Mains or Advanced; the level check (not calibrated here) would decide which
        self.assertEqual((r["difficulty_label"], r["ladder_first_solver"]), ("advanced_or_mains_hard", models.LADDER[1][0]))
        self.assertEqual((r["council_n_called"], r["council_skipped"]), (2, [models.LADDER[2][0]]))
        self.assertEqual(r["tags"]["knowledge"], "closed_book")
        self.assertEqual(len(r["hint_tests"]), 1)                       # only the failed step
        self.assertEqual(fake.calls.count("council"), 2 + 1)            # two steps + one hint re-solve
        self.assertTrue(r["solution"])
        self.assertTrue(os.path.exists(dedup.STORE))

    def test_slip_at_the_bottom_no_longer_counts(self):
        """Solvers have a calculator now: a "slip" verdict is not offered and a wrong number is a
        failure, so the next step is called (it used to count as solved -> too easy)."""
        slugs = [s for _, s in models.LADDER]
        fake = FakeModels(
            council_answers={slugs[0]: "22.4", slugs[1]: "2.24", slugs[2]: "2.24"},
            hint_answers={slugs[0]: "22.4"},
            verdicts={"2.24": {"verdict": "correct"},
                      "22.4": {"verdict": "wrong", "failure_type": "slip", "member_expression": "0.1*22.4"}},
            refine_mode="reword")
        self.assertEqual(self._run(fake), 0)
        recs = self._records()
        self.assertEqual(len(recs), 1)
        self.assertEqual(recs[0]["ladder_first_solver"], models.LADDER[1][0])
        self.assertEqual(fake.calls.count("council"), 2 + 1)            # two steps + one hint re-solve

    def test_too_easy_until_rounds_run_out(self):
        slugs = [s for _, s in models.LADDER]
        fake = FakeModels(council_answers={s: "2.24" for s in slugs}, verdicts={"2.24": {"verdict": "correct"}})
        self.assertEqual(self._run(fake), 0)
        self.assertEqual(self._records(), [])
        # original + 3 refinements; the bottom step solves each time, so no step above it is called
        self.assertEqual(fake.calls.count("council"), 1 * 4)
        # each too-easy round: the refiner chooses and rewrites; the first draft is the generator's
        self.assertEqual(fake.calls.count("refiner"), 3 * 2)
        self.assertEqual(fake.calls.count("generator"), 2)              # inputs + first stem

    def test_ladder_climbs_to_the_top(self):
        slugs = [s for _, s in models.LADDER]
        fake = FakeModels(
            council_answers={slugs[0]: "2.45", slugs[1]: "1.12", slugs[2]: "2.24"},
            hint_answers={slugs[0]: "2.24", slugs[1]: "2.24"},
            verdicts={"2.24": {"verdict": "correct"},
                      "1.12": {"verdict": "wrong", "failure_type": "slip", "member_expression": "0.05*22.4"}})
        self.assertEqual(self._run(fake), 0)
        r = self._records()[0]
        self.assertEqual((r["difficulty_label"], r["council_n_called"], r["council_skipped"]), ("advanced_medium", 3, []))
        by = {c["name"]: c for c in r["council"]}
        self.assertFalse(by[models.LADDER[1][0]]["slip_confirmed"])     # 0.05*22.4 ≠ 2.24
        self.assertEqual(len(r["hint_tests"]), 2)

    def test_no_step_solves_is_held_for_review(self):
        slugs = [s for _, s in models.LADDER]
        fake = FakeModels(
            council_answers={s: "2.45" for s in slugs},
            hint_answers={s: "2.24" for s in slugs},
            verdicts={"2.24": {"verdict": "correct"}})
        self.assertEqual(self._run(fake), 0)
        self.assertEqual(self._records(), [])              # until 2027-01-02 it was accepted as hard_advanced
        self.assertTrue(queues.load("unconfirmed_key", "physical"))

    def test_council_failure_parks_then_recheck_accepts(self):
        slugs = [s for _, s in models.LADDER]
        answers = {slugs[0]: "2.45", slugs[1]: "2.45", slugs[2]: "2.24"}
        verdicts = {"2.24": {"verdict": "correct"}}
        # the top step (called because both lower steps failed) is unreachable -> parked
        self.assertEqual(self._run(FakeModels(answers, answers, verdicts, fail_council=True)), entry.EXIT_COUNCIL_FAILED)
        with open(self.cfg["pending_file"], encoding="utf-8") as f:
            self.assertEqual(len(json.load(f)), 1)
        # the parked run's audit copy is saved too (it was saved only when a run ended normally)
        runs = os.path.join(self.tmp, "runs")
        self.assertEqual(len(os.listdir(runs)), 1)
        with open(os.path.join(runs, os.listdir(runs)[0]), encoding="utf-8") as f:
            self.assertTrue(json.load(f)["chains"])
        self.assertEqual(self._run(FakeModels(answers, {slugs[0]: "2.24", slugs[1]: "2.24"}, verdicts)), 0)
        self.assertEqual(len(self._records()), 1)
        with open(self.cfg["pending_file"], encoding="utf-8") as f:
            self.assertEqual(json.load(f), [])

    def test_parked_question_that_keeps_failing_is_put_on_hold(self):
        """A parked question whose recheck fails every time goes ON HOLD after MAX_RECHECK_FAILURES runs (its own
        file, kept whole, never judged automatically) and the run goes on to generate: a failed call is not a
        wrong answer, and before, it stopped every later run for good."""
        slugs = [s for _, s in models.LADDER]
        answers = {slugs[0]: "2.45", slugs[1]: "2.45", slugs[2]: "2.24"}
        verdicts = {"2.24": {"verdict": "correct"}}
        failing = lambda: FakeModels(answers, answers, verdicts, fail_council=True)

        def pending():
            with open(self.cfg["pending_file"], encoding="utf-8") as f:
                return json.load(f)
        self.assertEqual(self._run(failing()), entry.EXIT_COUNCIL_FAILED)
        first = pending()[0]["pending_id"]
        for n in range(1, entry.MAX_RECHECK_FAILURES):
            fake = failing()
            self.assertEqual(self._run(fake), entry.EXIT_COUNCIL_FAILED)
            self.assertEqual([(p["pending_id"], p["recheck_failures"]) for p in pending()], [(first, n)])
            self.assertEqual(fake.calls.count("generator"), 0)          # stopped before generating anything
        fake = failing()
        self.assertEqual(self._run(fake), entry.EXIT_COUNCIL_FAILED)    # the new question parks too (same fakes)
        self.assertGreater(fake.calls.count("generator"), 0)           # but the run went on to generate
        left = pending()
        self.assertEqual(len(left), 1)
        self.assertNotIn("recheck_failures", left[0])                  # a new item (ids are second-stamped)
        with open(entry.on_hold_file(self.cfg), encoding="utf-8") as f:
            held = json.load(f)
        self.assertEqual([(h["pending_id"], h["recheck_failures"]) for h in held],
                         [(first, entry.MAX_RECHECK_FAILURES)])
        self.assertIn("stem", held[0])                                 # kept whole, ready to re-run
        self.assertIn("last_error", held[0])
        log_path = os.path.splitext(self.cfg["output_file"])[0] + "_attempts.jsonl"
        with open(log_path, encoding="utf-8") as f:
            self.assertEqual([r["pending_id"] for r in map(json.loads, f) if r["event"] == "pending_on_hold"], [first])
        # later, with the models working again: --rerun-held judges it first, and it is accepted
        with open(self.cfg["pending_file"], "w", encoding="utf-8") as f:
            json.dump([], f)                                            # the new parked item is not under test
        hints = {slugs[0]: "2.24", slugs[1]: "2.24"}
        working = FakeModels(answers, hints, verdicts)
        self.assertEqual(self._run(working, extra=["--rerun-held"]), 0)
        recs = self._records()
        self.assertEqual(len(recs), 1)
        self.assertIn(held[0]["stem"].strip()[:80], json.dumps(recs[0], ensure_ascii=False))   # the held question
        with open(entry.on_hold_file(self.cfg), encoding="utf-8") as f:
            self.assertEqual(json.load(f), [])

    def _parks_then_accepts(self, broken):
        """`broken` fails one kind of call; the run must park the question (not crash), and
        the next run, with every model reachable, judges and accepts it."""
        slugs = [s for _, s in models.LADDER]
        answers = {slugs[0]: "2.45", slugs[1]: "2.45", slugs[2]: "2.24"}
        hints = {slugs[0]: "2.24", slugs[1]: "2.24"}
        verdicts = {"2.24": {"verdict": "correct"}}
        self.assertEqual(self._run(broken(answers, hints, verdicts)), entry.EXIT_COUNCIL_FAILED)
        with open(self.cfg["pending_file"], encoding="utf-8") as f:
            pending = json.load(f)
        self.assertEqual(len(pending), 1)
        self.assertEqual(self._records(), [])
        self.assertEqual(self._run(FakeModels(answers, hints, verdicts)), 0)
        self.assertEqual(len(self._records()), 1)
        with open(self.cfg["pending_file"], encoding="utf-8") as f:
            self.assertEqual(json.load(f), [])
        return pending[0]

    def test_hint_resolve_failure_parks(self):
        """A solver that is unreachable for the hint re-solve (after the ladder went through)."""
        class HintDown(FakeModels):
            def __call__(self, role, model, system, user, **kw):
                if role == "council" and "A teacher adds this hint" in user:
                    raise RuntimeError("503 provider overloaded")
                return super().__call__(role, model, system, user, **kw)
        self.assertIn("hint re-solve", self._parks_then_accepts(HintDown)["error"])

    def test_parked_fact_without_a_fact_engine_is_dropped(self):
        """A parked fact question whose subject has no fact engine cannot be judged: it is
        dropped and the run goes on, instead of crashing every later run."""
        slugs = [s for _, s in models.LADDER]
        with open(self.cfg["pending_file"], "w", encoding="utf-8") as f:
            json.dump([{"pending_id": "PENDING_x", "kind": "fact", "txs": [1], "edges": ["fact:x"],
                        "nodes": ["x"], "chapters": [], "values": {}, "stem": "?"}], f)
        fake = FakeModels({slugs[0]: "2.45", slugs[1]: "2.24"}, {slugs[0]: "2.24"}, {"2.24": {"verdict": "correct"}})
        with mock.patch.dict(adapters.FACT_ADAPTERS, clear=True):
            self.assertEqual(self._run(fake), 0)
        with open(self.cfg["pending_file"], encoding="utf-8") as f:
            self.assertEqual(json.load(f), [])
        self.assertEqual(len(self._records()), 1)

    def test_duplicate_inputs_cost_no_question_calls(self):
        """Inputs that are already an accepted question are caught before a stem is written,
        read back or solved, and the next round always asks for new inputs (a reworded stem
        would have the same inputs and be the same duplicate again)."""
        slugs = [s for _, s in models.LADDER]
        make = lambda: FakeModels({slugs[0]: "2.45", slugs[1]: "2.24"}, {slugs[0]: "2.24"},
                                  {"2.24": {"verdict": "correct"}}, refine_mode="reword")
        self.assertEqual(self._run(make()), 0)
        self.assertEqual(len(self._records()), 1)
        again = make()                                # proposes the same values every time
        self.assertEqual(self._run(again), 0)
        self.assertEqual(len(self._records()), 1)
        self.assertEqual(set(again.calls), {"generator", "refiner"})     # input proposals only
        self.assertEqual(len(again.calls), 1 + flow.MAX_ROUNDS)

    def test_cut_off_writer_replies_do_not_crash(self):
        """Run 6: the refiner's input proposal was cut off mid-JSON three times and the run crashed."""
        slugs = [s for _, s in models.LADDER]

        class Flaky(FakeModels):
            seen = {"inputs": 0, "stem": 0}
            def __call__(self, role, model, system, user, **kw):
                if role == "generator" and "invent a concrete" in user and self.seen["inputs"] == 0:
                    self.seen["inputs"] += 1
                    raise ValueError("Could not parse JSON from model output: cut off")
                if role == "generator" and "Write one JEE" in user and self.seen["stem"] == 0:
                    self.seen["stem"] += 1
                    raise ValueError("Could not parse JSON from model output: cut off")
                return super().__call__(role, model, system, user, **kw)

        fake = Flaky(council_answers={slugs[0]: "2.45", slugs[1]: "2.24", slugs[2]: "2.24"},
                     hint_answers={slugs[0]: "2.24"}, verdicts={"2.24": {"verdict": "correct"}})
        self.assertEqual(self._run(fake), 0)
        self.assertEqual(len(self._records()), 1)            # recovered on the next attempt and accepted

    def test_trace_shows_inputs_as_given(self):
        ad = adapters.PhysicalAdapter(entry.get_subject_config("physical"))
        r = ad.compute(ad.plan(CHAIN), {"s0.mass": 4.4015, "s0.molar_mass": 44.0098})
        self.assertEqual(r.trace[0]["inputs"]["mass"], 4.4015)          # not rounded to 4.402

    def test_harder_question_prompts(self):
        from core.pipeline import stages
        seen = {}
        def capture(role, model, system, user, **kw):
            seen[role] = user
            return {"coherent": True, "values": {}, "stem": "x"}
        with mock.patch.object(models, "ask_json", capture):
            stages.propose_inputs("Physical Chemistry", "chain", [], traps=["uses log₁₀ without 2.303"])
            self.assertIn("uses log₁₀ without 2.303", seen["generator"])
            self.assertIn("shortcut or approximation would mislead", seen["generator"])
            stages.write_stem("Physical Chemistry", "s", "chain", [], {}, [], "k", "s⁻¹", [])
            self.assertIn("never name the law, equation or method", seen["generator"])


class FactQuestions(_Env, unittest.TestCase):
    def _fixed_candidates(self, *a, **k):          # facts use the real candidate builder
        raise AssertionError("not used")

    def setUp(self):
        super().setUp()
        self.patches[5].stop()                      # restore the real PhysicalAdapter.candidates (unused here)
        from core.pipeline import adapters as ad
        real = ad.PhysicalFactsAdapter.result

        def capture(fq, _real=real):
            self.fake.key = fq.answer
            return _real(fq)
        self.cap = mock.patch.object(ad.PhysicalFactsAdapter, "result", staticmethod(capture))
        self.cap.start()

    def tearDown(self):
        self.cap.stop()
        self.patches[5].start()
        super().tearDown()

    def test_fact_question_accepted_with_letters(self):
        slugs = [s for _, s in models.LADDER]
        wrong = lambda key: "ABCD".replace(key[0], "")[0]          # a single wrong letter
        # bottom step wrong, middle step right -> accepted, labelled "advanced"
        self.fake = FakeFactModels({slugs[0]: wrong, slugs[1]: lambda key: " and ".join(key), slugs[2]: wrong})
        self.assertEqual(self._run(self.fake, kind="facts"), 0)
        recs = self._records()
        self.assertEqual(len(recs), 1)
        r = recs[0]
        self.assertEqual(r["question_kind"], "fact")
        self.assertEqual(len(r["options"]), 4)
        self.assertEqual((r["council_n_solved"], r["difficulty_label"]), (1, "advanced_or_mains_hard"))
        self.assertNotIn("extractor", self.fake.calls)                  # the fact gate is code only


class Grading(unittest.TestCase):
    """Smoke test 1: 'Yes' to 'determine whether a precipitate forms' was graded as a failure."""
    def _res(self, answer, kind):
        from types import SimpleNamespace
        return SimpleNamespace(answer=answer, kind=kind)

    def test_text_answers_matched_by_code(self):
        from core.pipeline import flow
        g = flow._grade(self._res("precipitate forms", "text"), {"final_answer": "Yes"}, {"verdict": "correct"})
        self.assertEqual((g["answer_matches"], g["counts_as_solved"], g["match_by"]), (True, True, "code"))
        g = flow._grade(self._res("forward", "text"), {"final_answer": "backward"},
                        {"verdict": "correct", "answer_equivalent": True})     # code decides, not the verifier
        self.assertEqual((g["answer_matches"], g["match_by"]), (False, "code"))

    def test_an_answer_code_cannot_read_is_not_matched(self):
        """No verifier since 2026-11-19: what code cannot compare counts as not matched."""
        from core.pipeline import flow
        r = self._res("ion 1 precipitates first", "text")
        g = flow._grade(r, {"final_answer": "Cl⁻ first"}, {"verdict": "correct", "answer_equivalent": True})
        self.assertEqual((g["answer_matches"], g["counts_as_solved"], g["match_by"]), (False, False, "code"))

    def test_text_answer_shapes(self):
        from core.answers import text_answers_match as m
        cases = [
            ("precipitate forms", "Yes, AgCl precipitates", True), ("precipitate forms", "No", False),
            ("no precipitate", "No precipitate will form since Q < Ksp", True),
            ("forward", "shifts to the right", True), ("forward", "towards the reactants", False),
            ("no shift", "no effect on the equilibrium", True), ("backward", "reverse direction", True),
            ("isotopes", "They are isotopes", True), ("isobars", "isotones", False),
            ("Th-234", "²³⁴₉₀Th", True), ("Th-234", "234Th", True), ("Th-234", "Pa-234", False),
            ("CH2O", "CH₂O", True), ("CH2O", "C6H12O6", False), ("AgCl", "AgCl(s)", True),
            ("1s2 2s2 2p6", "1s²2s²2p⁶", True), ("3d", "3d orbital", True), ("3d", "4f", False),
            ("not allowed", "Not possible: l must be less than n", True),
            ("2H2 + O2 -> 2H2O", "4H2 + 2O2 -> 4H2O", True), ("2H2 + O2 -> 2H2O", "H2 + O2 -> H2O2", False),
        ]
        for engine, member, want in cases:
            self.assertEqual(m(engine, member), want, (engine, member))
        self.assertIsNone(m("ion 1 precipitates first", "chloride first"))
        self.assertTrue(m("at equilibrium", "The system is already at equilibrium"))
        self.assertTrue(m("at equilibrium", "no net reaction"))
        self.assertIsNone(m("forward", "the system at equilibrium shifts forward"))     # ambiguous -> verifier
        self.assertFalse(m("precipitate forms", "No precipitate forms"))

    def test_every_text_step_has_an_answer_format(self):
        from types import SimpleNamespace
        from core.engine.physical import ANSWER_FORMATS, STEPS
        from core.pipeline.adapters import PhysicalAdapter
        text_steps = {tx for tx, st in STEPS.items() if st.kind == "text"}
        self.assertEqual(text_steps - set(ANSWER_FORMATS), set())
        fmt = PhysicalAdapter.answer_format(SimpleNamespace(answer="forward", trace=[{"tx": 161}]))
        self.assertEqual(fmt, "Answer with exactly one of: forward, backward, no shift.")
        self.assertIsNone(PhysicalAdapter.answer_format(SimpleNamespace(answer=2.24, trace=[{"tx": 4}])))

    def test_a_matching_answer_is_solved_whatever_a_diagnosis_says(self):
        """No verifier since 2026-11-19: solved = the answer matches (code). Run 4: 29.52 L against 29.79 L."""
        from core.pipeline import flow
        r = self._res(29.79, "positive")
        for diag in (None, {"verdict": "correct"}, {"verdict": "wrong", "failure_type": "slip"},
                     {"verdict": "right_answer_wrong_reasoning"}):
            self.assertTrue(flow._grade(r, {"final_answer": "29.52"}, diag)["counts_as_solved"], diag)
        self.assertFalse(flow._grade(r, {"final_answer": "31.2"}, {"verdict": "correct"})["counts_as_solved"])

    def test_numbers_stay_code_matched(self):
        from core.pipeline import flow
        g = flow._grade(self._res(2.24, "positive"), {"final_answer": "3.1"}, {"verdict": "correct"})
        self.assertFalse(g["answer_matches"])
        self.assertEqual(g["match_by"], "code")

    def test_value_formatting(self):
        from core.pipeline.stages import _fmt_value
        self.assertEqual(_fmt_value(0.00035), "3.5 × 10⁻⁴")                 # run 5 printed "0.00035 × 10⁰"
        self.assertEqual(_fmt_value(4e-05), "4 × 10⁻⁵")
        self.assertEqual(_fmt_value(1.725e-10), "1.725 × 10⁻¹⁰")
        self.assertEqual(_fmt_value(0.0591), "0.0591")
        self.assertEqual(_fmt_value(100.0), "100.0")


class SmokeTest3(unittest.TestCase):
    """Smoke test 3 accepted a question 2/3 members really solved: a blank reply counted as a
    failure, and an answer off only by rounding e^(-34.1) counted as wrong."""

    def setUp(self):
        self.ad = adapters.PhysicalAdapter(entry.get_subject_config("physical"))

    def test_tolerance_widens_only_when_rounding_moves_the_answer(self):
        from core import answers
        r = self.ad.compute(self.ad.plan([205, 213, 215]), {
            "s0.initial_concentration": 0.06, "s0.concentration": 0.015, "s0.time": 2400.0,
            "s1.T1": 430.0, "s1.k2": 0.00402, "s1.T2": 450.0, "s2.T": 550.0})
        self.assertGreater(r.tolerance, 0.015)
        self.assertLessEqual(r.tolerance, 0.10)
        self.assertTrue(answers.matches(r.answer, "1.51e-15", r.kind, r.tolerance))
        for t in r.traps:                                   # no trap inside the tolerance
            self.assertFalse(answers.matches(r.answer, str(t["wrong_answer"]), r.kind, r.tolerance))
        r2 = self.ad.compute(self.ad.plan(CHAIN), {"s0.mass": 4.4, "s0.molar_mass": 44})
        self.assertEqual(r2.tolerance, 0.01)

    def test_blank_council_reply_is_asked_again(self):
        from core.pipeline import stages
        replies = iter([{"working": "", "final_answer": None},
                        {"working": "k = ...", "final_answer": "2.24", "unit": "L"}])
        with mock.patch.object(models, "ask_json", lambda *a, **k: next(replies)):
            out = stages._solve("x/y", "stem")
        self.assertEqual(out["final_answer"], "2.24")
        with mock.patch.object(models, "ask_json", lambda *a, **k: {"working": "", "final_answer": None}):
            with self.assertRaises(ValueError):
                stages._solve("x/y", "stem")

    def test_fragile_answer_asks_the_previous_step(self):
        from core.pipeline import flow
        from core.blackboard import Blackboard
        plan = self.ad.plan([205, 213, 215])
        values = {"s0.initial_concentration": 0.06, "s0.concentration": 0.015, "s0.time": 2400.0,
                  "s1.T1": 430.0, "s1.k2": 0.00402, "s1.T2": 450.0, "s2.T": 550.0}
        cand = {"edges": ["a", "b", "c"], "nodes": ["rate_law", "k", "Ea", "fraction"], "chapters": ["Kinetics"],
                "txs": [205, 213, 215], "trap_ids": [], "weight": 1.0, "description": "", "_plan": plan,
                "_steps": plan.steps}
        bb = Blackboard("physical")
        bb.start_chain(cand)
        cand2, vals2, r2 = flow._stable_ask(self.ad, cand, values, self.ad.compute(plan, values), bb)
        self.assertEqual(cand2["txs"], [205, 213])
        self.assertEqual(r2.trace[-1]["dst"], "activation_energy")
        self.assertAlmostEqual(r2.answer, 156.1, places=0)
        self.assertNotIn("s2.T", vals2)
        self.assertLessEqual(r2.tolerance, flow.FRAGILE_TOL)
        self.assertEqual(len(cand2["edges"]), 2)
        self.assertEqual(len(cand2["nodes"]), 3)

    def test_shared_trap_descriptions_name_the_step(self):
        r = self.ad.compute(self.ad.plan([205, 213, 215]), {
            "s0.initial_concentration": 0.06, "s0.concentration": 0.015, "s0.time": 2400.0,
            "s1.T1": 430.0, "s1.k2": 0.00402, "s1.T2": 450.0, "s2.T": 550.0})
        descs = [t["desc"] for t in r.traps]
        self.assertEqual(len(descs), len(set(descs)))
        self.assertTrue(any("activation energy" in d for d in descs))

    def test_solution_structure_is_flattened(self):
        from core.pipeline.stages import _solution_text
        txt = _solution_text({"step1": {"description": "Find k.", "calculation": "k = ln4/2400"},
                              "final_answer": "1.5e-15"})
        self.assertEqual(txt.splitlines()[0], "Step 1:")
        self.assertIn("k = ln4/2400", txt)
        self.assertTrue(txt.endswith("Final answer: 1.5e-15"))
        self.assertEqual(_solution_text(" plain text "), "plain text")

    def test_answer_under_another_key_is_read(self):
        """Qwen3.8-Flash replied {"answer": 100.1} with its working only in the reasoning trace."""
        from core.pipeline import stages
        with mock.patch.object(models, "ask_json",
                               lambda *a, **k: {"answer": 100.1, "_reasoning": "k = ... so 100.1"}):
            out = stages._solve("qwen/qwen3.8-flash", "stem")
        self.assertEqual(out["final_answer"], 100.1)
        self.assertIn("reasoning trace", out["working"])
        with mock.patch.object(models, "ask_json",
                               lambda *a, **k: {"solution": "steps", "result": "2.24", "unit": "L"}):
            out = stages._solve("x/y", "stem")
        self.assertEqual((out["final_answer"], out["working"]), ("2.24", "steps"))

    def test_json_with_latex_backslashes(self):
        from core.llm import parse_json
        self.assertEqual(parse_json(r'x {"stem": "\Delta G for \ce{H2O}", "n": 1} y'),
                         {"stem": r"\Delta G for \ce{H2O}", "n": 1})
        self.assertEqual(parse_json(r'{"q": "keep \"this\" and \\ that"}')["q"], 'keep "this" and \\ that')


class GradingStress(unittest.TestCase):
    """Every answer form seen in live runs, plus the obvious variants. (engine answer, unit,
    tolerance) x (member answer, member unit, verifier diagnosis) -> counts as solved?"""

    def _r(self, answer, unit="", kind="positive", tol=0.01):
        from types import SimpleNamespace
        return SimpleNamespace(answer=answer, unit=unit, kind=kind, tolerance=tol)

    def _solved(self, r, ans, unit="", diag=None, working=""):
        """ans/unit are what the solver wrote in CALC_VALUE/CALC_UNIT; a raw answer that is not
        a usable line (unit '', non-numeric text) is graded the way the pipeline grades it."""
        from core import answers
        from core.pipeline import flow
        member = {"final_answer": ans, "unit": "", "working": working}
        if ans is not None:
            spec = answers.answer_spec(r.answer, r.kind, r.unit,
                                       getattr(r, "fmt", None))
            line = f"[TYPE: t] [CALC_VALUE: {ans}] [CALC_UNIT: {unit or (r.unit if spec['type'] == 'number' else 'none')}] [SUBSTANCE: null]"
            done = answers.complete_answer(answers.parse_answer_line(line), spec)
            if done.get("ok"):
                member.update(final_value=done["final_value"], final_answer=done["render"])
        g = flow._grade(r, member, diag or {"verdict": "wrong", "failure_type": "genuine_difficulty"})
        return g["counts_as_solved"]

    def test_numbers(self):
        r = self._r(29.79, "L")
        ok = {"verdict": "correct"}
        slip = {"verdict": "wrong", "failure_type": "slip"}
        self.assertTrue(self._solved(r, "29.52", "L", ok))            # run 4: inside 1%
        self.assertTrue(self._solved(r, "29.52", "L", slip))          # any diagnosis is ignored: code decides
        self.assertTrue(self._solved(r, "29.8", "L", ok))
        self.assertTrue(self._solved(r, 29.79, "L", ok))              # a number, not a string
        self.assertTrue(self._solved(r, "29790", "mL", ok))           # other unit, converted by the stated unit
        self.assertTrue(self._solved(r, "0.02979", "m³", ok))
        self.assertFalse(self._solved(r, "31.2", "L"))                # the uses-22.4 trap
        self.assertFalse(self._solved(r, "29790", "L"))               # wrong unit really is wrong
        self.assertFalse(self._solved(r, None, "L"))
        self.assertTrue(self._solved(r, "29.79", "L", {"verdict": "right_answer_wrong_reasoning"}))

    def test_decision_table(self):
        """Every row of the solved? table (Flow.md step 8)."""
        r = self._r(-192.2, "kJ mol⁻¹", kind="real")
        rows = [  # (answer, diagnosis, solved?)
            ("-192.2", {"verdict": "correct"}, True),
            # run 5: -190.28 by a wrong method is inside 1 % of -192.2; code only, so it counts (the author's
            # choice, 2026-11-19: on a hard question a wrong route rarely lands on the right number)
            ("-190.28", {"verdict": "wrong", "failure_type": "slip"}, True),
            ("-190.28", {"verdict": "wrong", "failure_type": "genuine_difficulty"}, True),
            ("-190.28", {"verdict": "wrong", "failure_type": "missing_knowledge"}, True),
            ("-192.2", {"verdict": "right_answer_wrong_reasoning"}, True),                   # code only: it matches
            ("-150", {"verdict": "wrong", "failure_type": "slip", "member_expression": "-221.1 + 85*152/1000 - 450*102.6/1000 + 0"}, False),
            ("-150", {"verdict": "wrong", "failure_type": "slip", "member_expression": "-150 - 42.2"}, False),  # no slip confirmation
            ("-150", {"verdict": "correct", "member_expression": "-150 - 42.2"}, False),   # code match decides the number
            ("-150", {"verdict": "wrong", "failure_type": "genuine_difficulty"}, False),
            (None, {"verdict": "wrong"}, False),
        ]
        work = "dH = -150 kJ; T dS = 42.2 kJ; so dG = -150 - 42.2 = -150 (arithmetic slip)"
        for ans, diag, want in rows:
            self.assertEqual(self._solved(r, ans, "kJ mol⁻¹", diag, work), want, (ans, diag))

    def test_fractions_expressions_and_powers(self):
        ok = {"verdict": "correct"}
        self.assertTrue(self._solved(self._r(0.2157), "0.2157", "", ok))
        self.assertTrue(self._solved(self._r(1.507e-15, tol=0.0225), "1.51e-15", "", ok))
        self.assertTrue(self._solved(self._r(-7.1, kind="real"), "-7.1", "", ok))
        self.assertFalse(self._solved(self._r(-7.1, kind="real"), "7.1", "", ok))     # sign matters

    def test_energy_units(self):
        ok = {"verdict": "correct"}
        r = self._r(156.1, "kJ mol⁻¹")
        self.assertTrue(self._solved(r, "156100", "J mol⁻¹", ok))
        self.assertTrue(self._solved(r, "156100", "J/mol", ok))
        self.assertFalse(self._solved(r, "156100", "kJ mol⁻¹", ok))   # the kJ-not-converted trap
        self.assertTrue(self._solved(self._r(0.0005776, "s⁻¹"), "0.03466", "min⁻¹", ok))
        self.assertTrue(self._solved(self._r(1.0, "atm"), "101.325", "kPa", ok))

    def test_an_unusable_line_is_not_solved(self):
        r = self._r(29.79, "L")                       # no verifier to read it: not matched
        self.assertFalse(self._solved(r, "about 29.8 (29.79)", "L", {"verdict": "correct", "answer_equivalent": True}))

    def test_slip_is_never_confirmed(self):
        """Slip confirmation is gone (solvers have a calculator): a wrong number never counts,
        whatever expression the verifier offers. The cases are the ones that used to be confirmed."""
        r, r7 = self._r(29.79, "L"), self._r(307.4, "kJ")
        d = {"verdict": "wrong", "failure_type": "slip", "member_expression": "(1.4173 * 0.0821 * 320.0) / 1.25"}
        d7 = {"verdict": "wrong", "failure_type": "slip", "member_expression": "0.45 * 6 * 96500 * 1.18 / 1000"}
        self.assertFalse(self._solved(r, "31.0", "L", d, "V = 1.4173 x 0.0821 x 320.0 / 1.25 = 31.0 L"))
        self.assertFalse(self._solved(r7, "0.2915", "kJ", d7, "W = nFE = 2 x 96500 x 1.51 = 291.5 J, i.e. 0.2915 kJ"))
        self.assertFalse(self._solved(r7, "471.6", "kJ", d7, "W = 0.45 x 6 x 96500 x 1.81 = 471.6 kJ"))

    def test_text_and_letters(self):
        from types import SimpleNamespace
        ok = {"verdict": "correct"}
        t = lambda a, f=None: SimpleNamespace(answer=a, unit="", kind="text", tolerance=0.01, fmt=f)
        self.assertTrue(self._solved(t("precipitate forms", "Answer yes or no."), "Yes", "", ok))
        self.assertTrue(self._solved(t("forward", "Answer with exactly one of: forward, backward, no shift."), "forward", "", ok))
        self.assertTrue(self._solved(t("Th-234"), "²³⁴₉₀Th", "", ok))
        self.assertFalse(self._solved(t("forward", "Answer with exactly one of: forward, backward, no shift."), "backward", "", ok))
        L = SimpleNamespace(answer="AC", unit="", kind="letters", tolerance=0.01)
        self.assertTrue(self._solved(L, "A and C", "", ok))
        self.assertFalse(self._solved(L, "A", "", ok))


class AnswerSpec(unittest.TestCase):
    """The solver gives [TYPE] [CALC_VALUE] [CALC_UNIT] [SUBSTANCE]; code fills TARGET_UNIT
    (from the question), FINAL_VALUE (pint conversion) and RENDER."""

    def test_user_examples(self):
        from core.answers import answer_spec, complete_answer, parse_answer_line
        line = "[TYPE: thermochem] [CALC_VALUE: -45200] [CALC_UNIT: J] [TARGET_UNIT: ignored] [FINAL_VALUE: 9] [SUBSTANCE: null] [RENDER: x]"
        done = complete_answer(parse_answer_line(line), answer_spec(-45.2, "real", "kJ"))
        self.assertTrue(done["ok"])
        self.assertEqual((done["final_value"], done["target_unit"], done["render"]), ([-45.2], "kJ", "-45.2 kJ"))
        two = answer_spec(None, "real", "atm")
        two = {"type": "number", "unit": "atm", "count": 2}
        done = complete_answer(parse_answer_line(
            "[TYPE: equilibrium] [CALC_VALUE: 0.75, 570] [CALC_UNIT: atm, torr] [SUBSTANCE: N2, H2]"), two)
        self.assertTrue(done["ok"])
        self.assertAlmostEqual(done["final_value"][1], 0.75, places=6)
        self.assertEqual(done["substance"], ["N2", "H2"])
        self.assertEqual(done["render"], "0.75 atm, 0.75 atm")

    def test_unusable_lines_say_why(self):
        from core.answers import answer_spec, complete_answer, parse_answer_line
        num = answer_spec(29.79, "positive", "L")
        for line, why in [("V = 29.8 L", "no [CALC_VALUE"), ("[CALC_VALUE: about 29.8] [CALC_UNIT: L]", "not a plain number"),
                          ("[CALC_VALUE: 11/51] [CALC_UNIT: none]", "not a plain number"),
                          ("[CALC_VALUE: 29.8] [CALC_UNIT: blorps]", "cannot be read"),
                          ("[CALC_VALUE: 29.8] [CALC_UNIT: kg]", "cannot be converted"),
                          ("[CALC_VALUE: 29.8, 30] [CALC_UNIT: L]", "expected 1 value")]:
            done = complete_answer(parse_answer_line(line), num)
            self.assertFalse(done["ok"], line)
            self.assertIn(why, done["reason"], line)
        ch = answer_spec("forward", "text", "", "Answer with exactly one of: forward, backward, no shift.")
        self.assertTrue(complete_answer(parse_answer_line("[CALC_VALUE: Forward] [CALC_UNIT: none]"), ch)["ok"])
        self.assertFalse(complete_answer(parse_answer_line("[CALC_VALUE: to the right] [CALC_UNIT: none]"), ch)["ok"])

    def test_bad_line_is_restated_not_graded(self):
        from core.answers import answer_spec
        from core.pipeline import stages
        replies = iter([{"working": "n = ... so V = 29.8 L", "answer": "V = 29.8 L"},
                        {"answer": "[TYPE: gases] [CALC_VALUE: 29.8] [CALC_UNIT: L] [SUBSTANCE: N2]"}])
        calls = []
        def fake(role, model, system, user, **kw):
            calls.append(user[:30])
            return next(replies)
        with mock.patch.object(models, "ask_json", fake):
            out = stages._solve("x/y", "stem", spec=answer_spec(29.79, "positive", "L"))
        self.assertEqual((out["final_value"], out["final_answer"], out["format_repaired"]), ([29.8], "29.8 L", True))
        self.assertEqual(len(calls), 2)

    def test_restate_failure_goes_to_the_verifier(self):
        from core.answers import answer_spec
        from core.pipeline import stages
        replies = iter([{"working": "w", "answer": "about 29.8 L"}, {"answer": "still words"}])
        with mock.patch.object(models, "ask_json", lambda *a, **k: next(replies)):
            out = stages._solve("x/y", "stem", spec=answer_spec(29.79, "positive", "L"))
        self.assertNotIn("final_value", out)
        self.assertEqual((out["final_answer"], out["format_repaired"]), ("about 29.8 L", False))

    def test_stem_states_unit_and_significant_figures(self):
        from types import SimpleNamespace
        from core.pipeline import flow
        ad = SimpleNamespace(answer_format=lambda r: None)
        self.assertEqual(flow._answer_instruction(ad, SimpleNamespace(answer=29.79, unit="L", kind="positive")),
                         "Give the answer in L, to 3 significant figures.")
        self.assertEqual(flow._answer_instruction(ad, SimpleNamespace(answer=3.0, unit="", kind="count")),
                         "Give the answer as an integer.")
        self.assertEqual(flow._answer_instruction(ad, SimpleNamespace(answer=4.7, unit="", kind="ph")),
                         "Give the answer to 3 significant figures.")

    def test_prompt_asks_for_the_line(self):
        from core.answers import answer_spec
        from core.pipeline import stages
        p = stages._council_prompt("stem", spec=answer_spec(156.1, "positive", "kJ mol⁻¹"))
        self.assertIn("[TYPE: <topic in one word>] [CALC_VALUE: <value>] [CALC_UNIT: <unit>] [SUBSTANCE:", p)
        self.assertIn("conversion is done for you", p)


_NUCLIDE_FMT = "Give the product nuclide as element symbol and mass number (for example, C-14)."


class GeneratedVariants(unittest.TestCase):
    """Many writings of a correct answer must match; every trap value must not."""

    def _variants(self, v):
        mant, exp = f"{v:.3e}".split("e")
        e = int(exp)
        sup = str(e).translate(str.maketrans("0123456789-", "⁰¹²³⁴⁵⁶⁷⁸⁹⁻"))
        out = [v, str(v), f"{v:.4g}", f"{v:.3g}", f"{v:.3e}", f"{v:.4e}", f"{mant} × 10^{e}", f"{mant} × 10^({e})",
               f"{mant}×10{sup}", f"{mant} x 10^{e}", f"{mant}*10**{e}", f"{mant} × 10⁻⁰" if False else f"{mant}e{e}"]
        out += [f"≈ {v:.4g}" if False else f"{v:.4g} ", f"x = {v:.4g}", f"answer = {v:.4g}"]
        return out

    def test_correct_writings_match(self):
        from core import answers
        for v in (29.79, 0.000577, 1.507e-15, 156.1, 6.022e23, -7.1, 2500.0, 0.2157):
            for w in self._variants(v):
                self.assertTrue(answers.matches(v, w, "real", 0.01), (v, w))

    def test_trap_values_never_match(self):
        from core import answers
        for v, traps in ((29.79, (31.2, 22.66, 25.58, 14.89)), (156.1, (156100.0, 67.8, 15.61)),
                         (1.507e-15, (6.405e-22, 3.656e-07, 7.44e-35)), (2500.0, (2.5, 250.0, 25000.0))):
            for t in traps:
                for w in self._variants(t):
                    self.assertFalse(answers.matches(v, w, "real", 0.0225), (v, w))

    def test_units_by_stated_unit(self):
        from core import answers
        cases = [(156.1, "kJ mol⁻¹", 156100, "J mol⁻¹", True), (156.1, "kJ mol⁻¹", 156100, "kJ mol⁻¹", False),
                 (29.79, "L", 29790, "mL", True), (29.79, "L", 0.02979, "m³", True), (29.79, "L", 29.79, "dm³", True),
                 (0.25, "mol L⁻¹", 0.25, "M", True), (0.25, "mol L⁻¹", 250, "mmol L⁻¹", True),
                 (5.776e-4, "s⁻¹", 0.03466, "min⁻¹", True), (1.0, "atm", 760, "mmHg", True),
                 (2.24, "L", 2.24, "kg", False), (300.0, "K", 26.85, "°C", True), (1.0, "eV", 96.485, "kJ mol⁻¹", False)]
        for eng, eu, val, mu, want in cases:
            conv = answers.convert_unit(val, mu, eu)
            got = conv is not None and answers.answers_match(eng, conv, 0.01)
            self.assertEqual(got, want, (eng, eu, val, mu))


class GateCompare(unittest.TestCase):
    SPEC = [{"key": "s0.mass", "desc": "mass", "unit": "g", "kind": "positive"},
            {"key": "s0.eq", "desc": "equation", "unit": "", "kind": "text"}]
    VALUES = {"s0.mass": 4.4, "s0.eq": "2H2 + O2 -> 2H2O"}

    def test_exact_match_passes(self):
        g = gate.compare(self.SPEC, self.VALUES, {"values": {"s0.mass": "4.40", "s0.eq": "2 H2 + O2 → 2 H2O"},
                                                  "asked": 2, "constants_stated": [True]}, 2, ["c"])
        self.assertTrue(g["ok"], g)

    def test_wrong_value_missing_constant_and_wrong_question(self):
        g = gate.compare(self.SPEC, self.VALUES, {"values": {"s0.mass": 4.5, "s0.eq": "H2 + O2 -> H2O"},
                                                  "asked": 1, "constants_stated": [False]}, 2, ["c"])
        self.assertFalse(g["ok"])
        self.assertEqual(len(g["mismatches"]), 4)

    def test_unreadable(self):
        self.assertTrue(gate.compare(self.SPEC, self.VALUES, {"asked": 1}, 1, [])["unreadable"])


class LadderConsensus(unittest.TestCase):
    """Every ladder model gives the same answer and it is not the key: held for review (2026-11-19). Replayed on
    the 21 questions judged so far, it holds only the two with a wrong key."""

    def _r(self, answer, traps=()):
        from types import SimpleNamespace
        return SimpleNamespace(answer=answer, unit="eV", kind="positive", tolerance=0.01,
                               traps=[{"id": f"t{i}", "wrong_answer": w} for i, w in enumerate(traps)])

    def test_the_hydrogen_like_ion_is_held(self):
        from core.pipeline import flow
        graded = [{"name": n, "final_answer": "85.4"} for n in ("a", "b", "c")]
        self.assertEqual(flow._consensus_against_key(self._r(88.61), graded), 85.4)

    def test_different_wrong_answers_or_a_match_are_not_held(self):
        from core.pipeline import flow
        r = self._r(50.31)
        self.assertIsNone(flow._consensus_against_key(r, [{"final_answer": "56.3"}, {"final_answer": "54.6"},
                                                          {"final_answer": "54.6"}]))       # the flask: 3 % apart
        self.assertIsNone(flow._consensus_against_key(r, [{"final_answer": "40"}]))         # one model only
        self.assertIsNone(flow._consensus_against_key(r, [{"final_answer": "40"}, {"final_answer": None}]))

    def test_a_shared_known_trap_answer_is_hard_not_held(self):
        from core.pipeline import flow
        r = self._r(88.61, traps=(85.4,))
        graded = [{"final_answer": "85.4"}, {"final_answer": "85.5"}]
        self.assertIsNone(flow._consensus_against_key(r, graded))


class InorganicFactQuestions(FactQuestions):
    """Inorganic fact questions (asked with --kind facts since auto runs make hidden-products and reaction-system questions, 2026-11-26): a run makes one, every statement's truth computed
    by core/engine/inorganic/properties.py, graded by letters, judged by the same ladder."""

    def test_inorganic_fact_question_end_to_end(self):
        from core.engine.inorganic.tables import BY_ID
        self.cfg["display_name"] = "Inorganic Chemistry"
        slugs = [s for _, s in models.LADDER]
        wrong = lambda key: "ABCD".replace(key[0], "")[0]
        self.fake = FakeFactModels({slugs[0]: wrong, slugs[1]: lambda key: " and ".join(key), slugs[2]: wrong})
        self.assertEqual(self._run(self.fake, kind="facts", extra=["--subject", "inorganic"]), 0)
        recs = self._records()
        self.assertEqual(len(recs), 1)
        r = recs[0]
        self.assertEqual(r["question_kind"], "fact")
        self.assertEqual(len(r["options"]), 4)
        species = [it for t in BY_ID.values() for it, _ in t.rows]
        self.assertTrue(any(sp in " ".join(r["options"]) for sp in species))     # options about inorganic species


if __name__ == "__main__":
    unittest.main()
