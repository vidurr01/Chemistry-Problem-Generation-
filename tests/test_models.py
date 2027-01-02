"""The model layer (core/models.py): the solvers' calculator, routing and retries (no API calls).

Run:  python -m unittest tests.test_models
"""

import os
import threading
import time
import unittest
from types import SimpleNamespace
from unittest import mock

from core import models


class Calculator(unittest.TestCase):
    def test_ordinary_arithmetic(self):
        self.assertEqual(models._eval_calc("2.5 * 6.022e23 / 1000"), "1.5055e+21")
        self.assertEqual(models._eval_calc("2**10"), "1024")
        self.assertEqual(models._eval_calc("10**-3"), "0.001")
        self.assertEqual(models._eval_calc("factorial(5)"), "120")
        self.assertEqual(models._eval_calc("sqrt(16) + log10(1000)"), "7")

    def test_huge_powers_and_factorials_fail_fast(self):
        # 9**9**9 used to build an integer with ~370 million digits and hang the solver's tool loop
        for expr in ("9**9**9", "10**10**10", "factorial(100000)", "factorial(2.5)"):
            t0 = time.time()
            self.assertTrue(models._eval_calc(expr).startswith("ERROR"), expr)
            self.assertLess(time.time() - t0, 1.0, expr)


def _reply(content=None, tool_calls=None):
    msg = SimpleNamespace(content=content, tool_calls=tool_calls, reasoning=None, model_extra={})
    return SimpleNamespace(choices=[SimpleNamespace(message=msg, finish_reason="stop")], usage=None, model="m")


class ToolCalls(unittest.TestCase):
    """Ladder solvers call the calculator tool; these calls now get the same retries and router switch as
    every other call (before: one transient error or one unreadable reply parked the question)."""

    def _ask(self, script, env=None, sent=None):
        served = []

        def client(where=None):
            def create(**kw):
                served.append(where)
                if sent is not None:
                    sent.append([dict(m) for m in kw["messages"]])
                step = script.pop(0)
                if isinstance(step, Exception):
                    raise step
                return step
            return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
        env = env or {"OPENROUTER_KEY": "or-test", "AIROUTER_KEY": ""}
        with mock.patch.dict(os.environ, env), mock.patch.object(models, "_client", client), \
                mock.patch.object(models, "_OPENROUTER_OUT", threading.Event()), \
                mock.patch("core.llm.time.sleep"), mock.patch("core.llm._log_unparseable"), \
                mock.patch.object(models, "_log_unparseable"), \
                mock.patch.object(models.SPEND, "add", lambda *a: None), mock.patch("builtins.print"):
            out = models.ask_json("council", "openai/gpt-6-luna", "s", "u", tools=models.CALC_TOOL)
        return out, served

    def test_a_transient_error_is_retried(self):
        class Busy(Exception):
            status_code = 503
        out, served = self._ask([Busy("503 overloaded"), _reply('{"answer": "2.24"}')])
        self.assertEqual(out["answer"], "2.24")
        self.assertEqual(len(served), 2)

    def test_an_unreadable_final_reply_is_asked_again(self):
        out, _ = self._ask([_reply("I think the answer is 2.24"), _reply('{"answer": "2.24"}')])
        self.assertEqual(out["answer"], "2.24")

    def test_a_python_program_instead_of_json_is_answered_in_the_same_conversation(self):
        """Llama 3.3 wrote a Python program three times running (2026-11-18): it is now told, in the same
        conversation, to use the calculator and reply with the JSON; a fresh start had repeated the program."""
        code = "```python\nimport math\nn_H2 = 1.9 * 0.644 / (0.08206 * 294)\n```"
        sent = []
        out, served = self._ask([_reply(code), _reply('{"answer": "54.6"}')], sent=sent)
        self.assertEqual((out["answer"], len(served)), ("54.6", 2))
        second = sent[1]
        self.assertEqual(second[-2], {"role": "assistant", "content": code})          # its own reply kept
        self.assertEqual(second[-1]["content"], models.FORMAT_NUDGE)
        self.assertEqual(second[1]["content"], "u")                                     # the same conversation

    def test_a_program_then_an_empty_reply_is_still_answered(self):
        """Run of 2026-11-19: Llama wrote a program, was told, then replied with nothing; the empty reply
        ended the call and the parked question was parked again. An empty reply is now told too."""
        code = "```python\nimport math\n```"
        sent = []
        out, served = self._ask([_reply(code), _reply(""), _reply('{"answer": "50.3"}')], sent=sent)
        self.assertEqual((out["answer"], len(served)), ("50.3", 3))
        third = sent[2]
        self.assertEqual(third[-1]["content"], models.EMPTY_NUDGE)
        self.assertNotIn({"role": "assistant", "content": ""}, third)                # no empty assistant turn

    def test_tool_rounds_then_answer(self):
        call = SimpleNamespace(id="c1", function=SimpleNamespace(name="calculate",
                                                                 arguments='{"expression": "0.1*22.4"}'))
        out, served = self._ask([_reply(tool_calls=[call]), _reply('{"answer": "2.24"}')])
        self.assertEqual((out["answer"], len(served)), ("2.24", 2))

    def test_thinking_and_calculator_rounds_are_kept(self):
        """Kept for the dataset (SFT traces): every round's thinking, the calculator call and its result."""
        call = SimpleNamespace(id="c1", function=SimpleNamespace(name="calculate",
                                                                 arguments='{"expression": "0.1*22.4"}'))
        first, last = _reply(tool_calls=[call]), _reply('{"answer": "2.24"}')
        first.choices[0].message.reasoning = "n = 0.1 mol at STP, so V = n × 22.4"
        last.choices[0].message.reasoning = "the calculator gave 2.24 L"
        out, _ = self._ask([first, last])
        self.assertEqual(out["_reasoning"], "n = 0.1 mol at STP, so V = n × 22.4\n\nthe calculator gave 2.24 L")
        self.assertEqual(out["_turns"][0]["tool_call"], {"name": "calculate", "arguments": '{"expression": "0.1*22.4"}'})
        self.assertEqual(out["_turns"][0]["tool_result"], "2.24")
        self.assertEqual(out["_turns"][1]["content"], '{"answer": "2.24"}')

    def test_out_of_credit_moves_to_airouter(self):
        class Out(Exception):
            status_code = 402
        out, served = self._ask([Out("Error code: 402"), _reply('{"answer": "2.24"}')],
                                env={"OPENROUTER_KEY": "or-test", "AIROUTER_KEY": "ar-test"})
        self.assertEqual(out["answer"], "2.24")
        self.assertEqual(served, ["openrouter", "airouter"])

    def _both(self, first_error, model="openai/gpt-6-luna"):
        """The routers that served one plain call, OpenRouter failing with first_error each time."""
        served = []

        def fake_call_json(create, parse, **k):
            served.append(models.router(model))
            if served[-1] == "openrouter":
                raise first_error
            return {"ok": True}
        self.addCleanup(models._OPENROUTER_OUT.clear)
        self.addCleanup(models._NOT_ON_OPENROUTER.clear)
        with mock.patch.dict(os.environ, {"OPENROUTER_KEY": "or-test", "AIROUTER_KEY": "ar-test", "LLM_ROUTER": ""}), \
                mock.patch.object(models, "call_json", fake_call_json):
            try:
                models.ask_json("t", model, "s", "u")
            except Exception as e:                       # noqa: BLE001
                return served, e
        return served, None

    def test_airouter_takes_over_whenever_openrouter_does_not_work(self):
        """The author, 2027-01-01: OpenRouter is the main router, airouter the backup when it does not work (an expired key
        used to stop the run; only 402 switched)."""
        for status in (401, 402, 403, 503):
            models._OPENROUTER_OUT.clear()
            models._NOT_ON_OPENROUTER.clear()
            e = type("Err", (Exception,), {"status_code": status})(f"Error code: {status}")
            self.assertEqual(self._both(e), (["openrouter", "airouter"], None), status)
            # a bad key or no credit ends OpenRouter for the run; any other failure only for that model
            self.assertEqual(models._OPENROUTER_OUT.is_set(), status in (401, 402), status)

    def test_our_own_mistakes_and_bad_replies_do_not_switch(self):
        bad = type("Err", (Exception,), {"status_code": 400})("Error code: 400 - bad request")
        for e in (bad, ValueError("unreadable reply: timeout")):
            self.assertEqual(self._both(e), (["openrouter"], e))

    def test_a_model_airouter_lacks_stays_on_openrouter(self):
        e = type("Err", (Exception,), {"status_code": 401})("Error code: 401")
        self.assertEqual(self._both(e, "ibm-granite/granite-4.2-8b"), (["openrouter"], e))


class OutputCap(unittest.TestCase):
    def _sent(self, model, tools=None):
        """What one call sends for its length limit: (has a cap, its own timeout)."""
        sent = []

        def create(**kw):
            sent.append(("max_tokens" in kw, kw.get("timeout")))
            return _reply('{"answer": "2"}')
        client = SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
        with mock.patch.object(models, "_client", lambda where=None: client), \
                mock.patch.object(models.SPEND, "add", lambda *a: None):
            models.ask_json("coder", model, "s", "u", max_tokens=8000, tools=tools)
        return sent

    def test_cheap_models_have_no_cap_and_dear_ones_keep_it(self):
        """A cap only cuts a cheap model off in the middle of its thinking (the author, 2027-01-01)."""
        for model in (*(slug for _n, slug in models.LADDER), *models.QUESTION_REVIEWERS, models.TRACE_CHECKER,
                      models.EXTRACTOR):
            for tools in (None, models.CALC_TOOL):
                self.assertEqual(self._sent(model, tools), [(False, models.UNCAPPED_TIMEOUT)], model)
        for model in (models.DESIGNER, models.GENERATOR, models.SOLUTION_WRITER, models.SOLUTION_CHECKER, models.CODER):
            self.assertEqual(self._sent(model), [(True, None)], model)

    def test_no_cap_after_the_switch_to_airouter(self):
        sent = []

        def client(where=None):
            def create(**kw):
                sent.append((where, "max_tokens" in kw))
                if where == "openrouter":
                    raise type("Err", (Exception,), {"status_code": 401})("Error code: 401")
                return _reply('{"answer": "2"}')
            return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
        with mock.patch.dict(os.environ, {"OPENROUTER_KEY": "or-test", "AIROUTER_KEY": "ar-test", "LLM_ROUTER": ""}), \
                mock.patch.object(models, "_OPENROUTER_OUT", threading.Event()), \
                mock.patch.object(models, "_client", client), mock.patch("builtins.print"), \
                mock.patch.object(models.SPEND, "add", lambda *a: None):
            models.ask_json("coder", models.TRACE_CHECKER, "s", "u")
        self.assertEqual(sent, [("openrouter", False), ("airouter", False)])


class Keys(unittest.TestCase):
    def test_a_key_for_the_router_the_model_goes_to(self):
        with mock.patch.dict(os.environ, {"OPENROUTER_KEY": "", "AIROUTER_KEY": "ar-test"}):
            self.assertTrue(models.key_is_set())
            self.assertTrue(models.key_is_set("openai/gpt-6-luna"))
            self.assertFalse(models.key_is_set("microsoft/phi-4"))        # only OpenRouter serves it
        with mock.patch.dict(os.environ, {"OPENROUTER_KEY": "or-test", "AIROUTER_KEY": ""}):
            self.assertTrue(models.key_is_set("microsoft/phi-4"))
        with mock.patch.dict(os.environ, {"OPENROUTER_KEY": "your-key-here", "AIROUTER_KEY": ""}):
            self.assertFalse(models.key_is_set())                          # the .env placeholder

    def test_no_script_goes_round_the_router(self):
        """The author, 2027-01-01: airouter takes over when OpenRouter does not work, in the scripts too (the batch driver and two
        calibration tools read OPENROUTER_KEY themselves and stopped without it)."""
        root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        for f in ("generate_questions.py", "calibration/anchor_calibration.py", "calibration/council_eval.py"):
            with open(os.path.join(root, f), encoding="utf-8") as fh:
                text = fh.read()
            self.assertNotIn('environ.get("OPENROUTER_KEY"', text, f)
            self.assertNotIn("openrouter.ai/api", text, f)
            self.assertIn("key_is_set()", text, f)


class JevRetries(unittest.TestCase):
    """refine._jev_post: a refusal no retry can change is said at once; a transient one is retried."""

    def _post(self, errors):
        import io
        import json
        import urllib.error
        from core.pipeline import refine
        tries, pauses = [], []

        def urlopen(req, timeout=0):
            tries.append(1)
            if errors:
                code = errors.pop(0)
                raise urllib.error.HTTPError("u", code, "x", {}, io.BytesIO(b"{}"))
            body = json.dumps({"answers": {"q": {"noul": 0.7}}, "usage": {}}).encode()
            return mock.MagicMock(__enter__=lambda s: SimpleNamespace(read=lambda: body), __exit__=lambda *a: False)
        with mock.patch.dict(os.environ, {"OPENROUTER_KEY": "or-test", "AIROUTER_KEY": ""}), \
                mock.patch("urllib.request.urlopen", urlopen), mock.patch("time.sleep", pauses.append), \
                mock.patch.object(models.SPEND, "add", lambda *a: None):
            try:
                out = refine.jev_decide({"x": 1}, {"q": "?"})
            except RuntimeError as e:
                out = e
        return out, len(tries), pauses

    def test_a_bad_key_is_not_retried(self):
        out, tries, pauses = self._post([401])
        self.assertIsInstance(out, RuntimeError)
        self.assertEqual((tries, pauses), (1, []))

    def test_jev_moves_to_airouter_when_openrouter_does_not_work(self):
        from core.pipeline import refine
        self.addCleanup(models._OPENROUTER_OUT.clear)
        self.addCleanup(models._NOT_ON_OPENROUTER.clear)
        airouter = SimpleNamespace(post=lambda *a, **k: {"answers": {"q": {"noul": 0.7}}, "usage": {}})
        import io
        import urllib.error
        for status in (401, 503):
            models._OPENROUTER_OUT.clear()
            models._NOT_ON_OPENROUTER.clear()
            err = mock.Mock(side_effect=lambda *a, **k: (_ for _ in ()).throw(
                urllib.error.HTTPError("u", status, "x", {}, io.BytesIO(b"{}"))))
            with mock.patch.dict(os.environ, {"OPENROUTER_KEY": "or-test", "AIROUTER_KEY": "ar-test", "LLM_ROUTER": ""}), \
                    mock.patch("urllib.request.urlopen", err), mock.patch("time.sleep"), \
                    mock.patch.object(models, "_client", lambda where=None: airouter), \
                    mock.patch.object(models.SPEND, "add", lambda *a: None):
                self.assertIn("q", refine._jev_post({"x": 1}, {"q": {"type": "noul"}}, "t"), status)

    def test_an_overloaded_router_is_retried(self):
        out, tries, _ = self._post([503, 503])
        self.assertEqual((out, tries), ({"q": 0.7}, 3))


class NumbersInAnswers(unittest.TestCase):
    def test_thousands_separators_and_approximate_signs(self):
        from core.answers import numeric_value
        for text, want in (("1,200 J", 1200.0), ("12,500", 12500.0), ("-1,200", -1200.0), ("1,234,567.5 J", 1234567.5),
                           ("≈ 0.25", 0.25), ("~0.25", 0.25), ("approximately 0.25", 0.25), ("Approx. 3.1 kJ", 3.1),
                           ("2.5 × 10⁻³ M", 0.0025), ("pH = 4.74", 4.74), ("3/4", 0.75)):
            self.assertAlmostEqual(numeric_value(text), want, msg=text)
        for text in ("1,2", "2, 3", "x = 2, y = 3", "Option B"):     # not one number: left to the verifier
            self.assertIsNone(numeric_value(text), text)


class RunSpend(unittest.TestCase):
    """A run keeps its running spend in SPEND_FILE, so the batch driver counts a run killed at its timeout
    (which never prints "Spend this run")."""

    def test_running_total_file_and_the_drivers_reading_of_it(self):
        import tempfile
        import generate_questions as gq
        path = os.path.join(tempfile.mkdtemp(), "spend.txt")
        spend = models.Spend()
        with mock.patch.dict(os.environ, {"SPEND_FILE": path}):
            spend.add("council", {"cost": 0.01})
            spend.add("verifier", {"total_cost": 0.002})
        self.assertAlmostEqual(gq._run_spend(path, printed=[]), 0.012)
        self.assertFalse(os.path.exists(path))                           # read once, then removed
        self.assertEqual(gq._run_spend(path, printed=[0.05]), 0.05)       # no file: the printed line
        self.assertEqual(gq._run_spend(path, printed=[]), 0.0)


class ForcedCalculator(unittest.TestCase):
    """The author (2026-11-19): ladder solvers must use the calculator. Their first turn is tool_choice
    "required", later turns "auto"; a provider that refuses "required" is asked unforced, not failed."""

    def _run(self, script):
        choices = []

        def client(where=None):
            def create(**kw):
                choices.append(kw["tool_choice"])
                step = script.pop(0)
                if isinstance(step, Exception):
                    raise step
                return step
            return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
        with mock.patch.dict(os.environ, {"OPENROUTER_KEY": "or-test", "AIROUTER_KEY": ""}), \
                mock.patch.object(models, "_client", client), \
                mock.patch.object(models, "_OPENROUTER_OUT", threading.Event()), \
                mock.patch("core.llm.time.sleep"), mock.patch.object(models, "_log_unparseable"), \
                mock.patch.object(models.SPEND, "add", lambda *a: None), mock.patch("builtins.print"):
            out = models.ask_json("council", "meta-llama/llama-3.3-70b-instruct", "s", "u", tools=models.CALC_TOOL)
        return out, choices

    def test_first_turn_required_then_auto(self):
        call = SimpleNamespace(id="c1", function=SimpleNamespace(name="calculate", arguments='{"expression": "2*3"}'))
        out, choices = self._run([_reply(tool_calls=[call]), _reply('{"answer": "6"}')])
        self.assertEqual((out["answer"], choices), ("6", ["required", "auto"]))

    def test_one_tool_call_per_turn(self):
        """Hosts of Llama 3.3 refused a turn with several calls ("only supports single tool-calls at once!", 11 of
        96 calibration questions unanswered): parallel calls are switched off, and a turn that still has several
        keeps only its first in the conversation."""
        sent = []

        def client(where=None):
            def create(**kw):
                sent.append({"parallel": kw.get("parallel_tool_calls"), "messages": [dict(m) for m in kw["messages"]]})
                return script.pop(0)
            return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))
        two = [SimpleNamespace(id=f"c{i}", function=SimpleNamespace(name="calculate", arguments='{"expression": "1+1"}'))
               for i in (1, 2)]
        script = [_reply(tool_calls=two), _reply('{"answer": "2"}')]
        with mock.patch.dict(os.environ, {"OPENROUTER_KEY": "or-test", "AIROUTER_KEY": ""}), \
                mock.patch.object(models, "_client", client), \
                mock.patch.object(models, "_OPENROUTER_OUT", threading.Event()), \
                mock.patch("core.llm.time.sleep"), mock.patch.object(models, "_log_unparseable"), \
                mock.patch.object(models.SPEND, "add", lambda *a: None), mock.patch("builtins.print"):
            out = models.ask_json("council", "meta-llama/llama-3.3-70b-instruct", "s", "u", tools=models.CALC_TOOL)
        self.assertEqual(out["answer"], "2")
        self.assertEqual({s["parallel"] for s in sent}, {False})
        history = sent[1]["messages"]
        calls = [m for m in history if m.get("tool_calls")]
        self.assertEqual(len(calls[0]["tool_calls"]), 1)                            # only the first kept
        self.assertEqual(len([m for m in history if m.get("role") == "tool"]), 1)   # and only it answered

    def test_a_provider_that_refuses_required_is_asked_unforced(self):
        class Bad(Exception):
            status_code = 400
        out, choices = self._run([Bad("tool_choice required is not supported"), _reply('{"answer": "6"}')])
        self.assertEqual((out["answer"], choices), ("6", ["required", "auto"]))


class SolverPrompt(unittest.TestCase):
    def test_a_solver_given_the_calculator_is_told_no_code_runs(self):
        """Llama 3.x's template adds "Environment: ipython" when tools are passed: it wrote programs and then
        nothing (probe 2026-11-19: 0/5 usable; 5/5 with this line). Every solve that offers the calculator says so."""
        from core.pipeline import stages
        seen = []

        def fake(role, model, system, user, **kw):
            seen.append((system, kw.get("tools")))
            return {"working": "n = 2", "final_answer": "2", "unit": ""}
        with mock.patch.object(models, "ask_json", fake):
            stages._solve("meta-llama/llama-3.3-70b-instruct", "How many?")
        system, tools = seen[0]
        self.assertIs(tools, models.CALC_TOOL)
        self.assertIn("NO Python interpreter", system)
        self.assertIn("calculate function", system)


if __name__ == "__main__":
    unittest.main()
