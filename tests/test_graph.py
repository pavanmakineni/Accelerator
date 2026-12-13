"""Offline tests for the Reflexion graph: a fake LLM stands in for OpenAI, so no API calls and no cost.

    python -m unittest discover tests
"""
import json
import os
import sys
import unittest
from unittest import mock

# Must happen before importing starter.*: oneshot.py builds the OpenAI client at import time.
# Setting it here also means load_dotenv() will not replace it with the real key from .env.
os.environ["OPENAI_API_KEY"] = "test-not-a-real-key"
os.environ["SELFTEST"] = "0"   # basic Reflexion unless a test turns self-tests on (SelfTestGraphTest)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from starter import reflexion_graph, selftests  # noqa: E402

# Test fixtures for RS-01 (written from tasks/RS-01_*/spec.md; not agent output, never copied to runs/).
GOOD_RS01 = '''```python
from decimal import Decimal, ROUND_HALF_UP


def foreign_transaction_fee(amount, card_tier, is_atm, merchant_country):
    zero = Decimal("0.00")
    if amount <= 0 or merchant_country.upper() == "US":
        return zero
    if is_atm:
        fee = Decimal("3.00") + amount * Decimal("0.01")
    elif card_tier.lower() == "voyager":
        return zero
    else:
        fee = amount * Decimal("0.03")
    return fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
```'''

WRONG_RS01 = '''```python
from decimal import Decimal


def foreign_transaction_fee(amount, card_tier, is_atm, merchant_country):
    return Decimal("0.00")
```'''

# Ignores the ATM rule (always 3%), so visible_3 fails: passes 2 of 3.
ALMOST_RS01 = '''```python
from decimal import Decimal, ROUND_HALF_UP


def foreign_transaction_fee(amount, card_tier, is_atm, merchant_country):
    if amount <= 0 or merchant_country.upper() == "US" or card_tier.lower() == "voyager":
        return Decimal("0.00")
    return (amount * Decimal("0.03")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
```'''

BROKEN_RS01 = '''```python
def foreign_transaction_fee(amount, card_tier, is_atm, merchant_country)
    return 0
```'''

ATTEMPT_KEYS = {"n", "code", "passed", "total", "failures", "error"}


LESSON = "Rule 7 was broken: round the fee to cents with ROUND_HALF_UP and return exactly two decimal places."


class FakeLLM:
    """Replaces ask_llm for every node, told apart by each prompt's fixed first line.

    generate calls get the canned code replies in order (repeating the last) and are recorded in .prompts;
    reflect calls get `lesson` (or, if it is a list, its items in order) and are recorded in .reflect_prompts;
    the self-test writer gets `self_cases` and the recompute gets `answers` (.write_prompts / .recompute_prompts).
    """

    def __init__(self, *replies, lesson=LESSON, self_cases="", answers=()):
        self.replies = list(replies)
        self.lesson = lesson
        self.self_cases, self.answers = self_cases, list(answers)
        self.prompts = []           # generate prompts
        self.reflect_prompts = []   # reflect prompts
        self.write_prompts, self.recompute_prompts = [], []

    def __call__(self, prompt):
        if prompt.startswith(selftests.WRITE_HEADER):
            self.write_prompts.append(prompt)
            return self.self_cases
        if prompt.startswith(selftests.RECOMPUTE_HEADER):
            self.recompute_prompts.append(prompt)
            return "```python\nANSWERS = " + repr(self.answers) + "\n```"
        if prompt.startswith(reflexion_graph.REFLECT_HEADER):
            self.reflect_prompts.append(prompt)
            if isinstance(self.lesson, list):
                return self.lesson[min(len(self.reflect_prompts), len(self.lesson)) - 1]
            return self.lesson
        self.prompts.append(prompt)
        return self.replies[min(len(self.prompts), len(self.replies)) - 1]

    @property
    def calls(self):
        return len(self.prompts) + len(self.reflect_prompts) + len(self.write_prompts) + len(self.recompute_prompts)


def run_graph(task_id, fake):
    with mock.patch.object(reflexion_graph, "ask_llm", fake):
        return reflexion_graph.solve(task_id)


class GraphStructureTest(unittest.TestCase):
    def test_graph_has_the_four_nodes(self):
        nodes = set(reflexion_graph.build_graph().get_graph().nodes)
        self.assertTrue({"write_tests", "generate", "evaluate", "reflect"} <= nodes)


class PassingCodeTest(unittest.TestCase):
    def setUp(self):
        self.fake = FakeLLM(GOOD_RS01)
        self.final = run_graph("RS-01", self.fake)

    def test_stops_after_one_attempt_when_all_visible_tests_pass(self):
        self.assertEqual(len(self.final["attempts"]), 1)
        self.assertEqual(len(self.fake.prompts), 1)

    def test_attempt_record_shape(self):
        attempt = self.final["attempts"][0]
        self.assertEqual(set(attempt), ATTEMPT_KEYS)
        self.assertEqual((attempt["n"], attempt["passed"], attempt["total"]), (1, 3, 3))
        self.assertEqual(attempt["failures"], [])
        self.assertIsNone(attempt["error"])

    def test_state_after_run(self):
        self.assertTrue(self.final["test_report"]["all_passed"])
        self.assertIn("def foreign_transaction_fee", self.final["code"])
        self.assertEqual(self.final["lessons"], [])
        self.assertEqual(self.final["llm_calls"], 1)

    def test_prompt_contains_the_spec(self):
        self.assertIn("Foreign transaction fee", self.fake.prompts[0])
        self.assertIn("def foreign_transaction_fee", self.fake.prompts[0])

    def test_trace_is_json_serialisable(self):
        json.dumps(reflexion_graph.build_trace("RS-01", self.final))


class StopRuleTest(unittest.TestCase):
    """PLAN.md Task 5: the loop stops on all-pass, on MAX_ATTEMPTS, or when the task's call budget is spent."""

    def test_always_wrong_code_stops_at_max_attempts(self):
        fake = FakeLLM(WRONG_RS01)
        final = run_graph("RS-01", fake)
        n = reflexion_graph.MAX_ATTEMPTS
        self.assertEqual(len(final["attempts"]), n)
        self.assertEqual([a["n"] for a in final["attempts"]], list(range(1, n + 1)))
        self.assertEqual(len(final["lessons"]), n - 1)       # reflect runs between attempts, not after the last
        self.assertEqual(final["llm_calls"], fake.calls)
        self.assertEqual(final["llm_calls"], 2 * n - 1)       # n generate + (n - 1) reflect calls
        self.assertFalse(final["test_report"]["all_passed"])

    def test_wrong_then_right_stops_as_soon_as_it_passes(self):
        final = run_graph("RS-01", FakeLLM(WRONG_RS01, GOOD_RS01))
        self.assertEqual([a["passed"] for a in final["attempts"]], [1, 3])
        self.assertTrue(final["test_report"]["all_passed"])
        self.assertEqual(len(final["lessons"]), 1)

    def test_syntax_error_is_retried_too(self):
        final = run_graph("RS-01", FakeLLM(BROKEN_RS01, GOOD_RS01))
        self.assertEqual(len(final["attempts"]), 2)
        self.assertIsNotNone(final["attempts"][0]["error"])

    def test_call_budget_stops_early_and_is_never_exceeded(self):
        # A retry costs 2 calls (reflect + generate). Budget 3: attempt 1 (1 call) + one retry (2) = 3, then stop.
        with mock.patch.object(reflexion_graph, "MAX_CALLS_PER_TASK", 3):
            final = run_graph("RS-01", FakeLLM(WRONG_RS01))
        self.assertEqual(final["llm_calls"], 3)
        self.assertEqual(len(final["attempts"]), 2)
        # Budget 2: a retry would make 3 calls, so it never starts.
        with mock.patch.object(reflexion_graph, "MAX_CALLS_PER_TASK", 2):
            final = run_graph("RS-01", FakeLLM(WRONG_RS01))
        self.assertEqual((final["llm_calls"], len(final["attempts"])), (1, 1))

    def test_router_directly(self):
        sc = reflexion_graph.should_continue
        fail, ok = {"all_passed": False}, {"all_passed": True}
        self.assertEqual(sc({"test_report": ok, "attempts": [{}], "llm_calls": 1}), "done")
        self.assertEqual(sc({"test_report": fail, "attempts": [{}], "llm_calls": 1}), "reflect")
        self.assertEqual(sc({"test_report": fail, "attempts": [{}] * reflexion_graph.MAX_ATTEMPTS, "llm_calls": 1}),
                         "done")
        self.assertEqual(sc({"test_report": fail, "attempts": [{}],
                             "llm_calls": reflexion_graph.MAX_CALLS_PER_TASK}), "done")

    def test_recursion_limit_leaves_room_for_max_attempts(self):
        with mock.patch.object(reflexion_graph, "MAX_ATTEMPTS", 10), \
             mock.patch.object(reflexion_graph, "MAX_CALLS_PER_TASK", 100):
            final = run_graph("RS-01", FakeLLM(WRONG_RS01))
        self.assertEqual(len(final["attempts"]), 10)

    def test_recursion_limit_stops_a_runaway_loop(self):
        # If the router were buggy and never said "done", solve() must still stop (not run ~10,000 steps).
        from langgraph.errors import GraphRecursionError
        fake = FakeLLM(WRONG_RS01)
        with mock.patch.object(reflexion_graph, "should_continue", lambda state: "reflect"), \
             self.assertRaises(GraphRecursionError):
            run_graph("RS-01", fake)
        self.assertLessEqual(len(fake.prompts), reflexion_graph.MAX_ATTEMPTS + 2)


class ReflectTest(unittest.TestCase):
    """PLAN.md Task 6: reflect turns the latest failure into a lesson, from spec + code + test results."""

    def test_lesson_is_appended_to_memory(self):
        fake = FakeLLM(WRONG_RS01, GOOD_RS01, lesson="  Rule 4: charge 3% on purchases.  \n")
        final = run_graph("RS-01", fake)
        self.assertEqual(final["lessons"], ["Rule 4: charge 3% on purchases."])   # whitespace stripped
        self.assertEqual(final["llm_calls"], 3)                                    # generate, reflect, generate

    def test_prompt_has_spec_code_and_failures(self):
        fake = FakeLLM(WRONG_RS01, GOOD_RS01)
        run_graph("RS-01", fake)
        self.assertEqual(len(fake.reflect_prompts), 1)
        prompt = fake.reflect_prompts[0]
        self.assertIn("## Rule specification", prompt)
        self.assertIn("Harborline charges a fee", prompt)                 # from spec.md
        self.assertIn('return Decimal("0.00")', prompt)                    # the wrong code that was tested
        self.assertIn("Passed 1 of 3 tests", prompt)
        self.assertIn("visible_1", prompt)                                 # a failing test name
        self.assertIn("expected Decimal('3.00'), got Decimal('0.00')", prompt)
        self.assertIn("numbered rule", prompt)

    def test_prompt_has_the_error_when_code_does_not_load(self):
        fake = FakeLLM(BROKEN_RS01, GOOD_RS01)
        run_graph("RS-01", fake)
        prompt = fake.reflect_prompts[0]
        self.assertIn("could not be loaded or run", prompt)
        self.assertIn("SyntaxError", prompt)

    def test_empty_reply_falls_back_to_the_test_results(self):
        final = run_graph("RS-01", FakeLLM(WRONG_RS01, GOOD_RS01, lesson="   "))
        self.assertEqual(len(final["lessons"]), 1)
        self.assertTrue(final["lessons"][0].startswith("The previous attempt failed."))
        self.assertIn("visible_1", final["lessons"][0])

    def test_reflect_node_directly(self):
        state = {"spec": "SPEC TEXT", "code": "CODE TEXT",
                 "test_report": {"error": "Traceback ...\nModuleNotFoundError: No module named 'pytz'",
                                 "passed": 0, "total": None, "failures": []}}
        fake = FakeLLM(lesson="Use zoneinfo, not pytz.")
        with mock.patch.object(reflexion_graph, "ask_llm", fake):
            update = reflexion_graph.reflect(state)
        self.assertEqual(update, {"lessons": ["Use zoneinfo, not pytz."], "llm_calls": 1, "distrusted": []})
        self.assertNotIn("DISTRUST", fake.reflect_prompts[0])            # no self-test failures: prompt unchanged
        self.assertIn("No module named 'pytz'", fake.reflect_prompts[0])

    def test_long_errors_are_trimmed_to_the_end(self):
        report = {"error": "x" * 5000 + "THE LAST LINE", "passed": 0, "total": None, "failures": []}
        text = reflexion_graph.describe_results(report)
        self.assertTrue(text.endswith("THE LAST LINE"))
        self.assertLess(len(text), reflexion_graph.MAX_ERROR_CHARS + 100)


class FailingCodeTest(unittest.TestCase):
    """The first attempt's report for wrong or broken code (later attempts are covered by StopRuleTest)."""

    def test_wrong_answer_is_reported_as_failures(self):
        first = run_graph("RS-01", FakeLLM(WRONG_RS01))["attempts"][0]
        self.assertEqual((first["passed"], first["total"]), (1, 3))   # only the "US -> 0.00" case passes
        self.assertEqual(len(first["failures"]), 2)
        self.assertEqual(set(first["failures"][0]), {"name", "call", "message"})
        self.assertIsNone(first["error"])

    def test_syntax_error_is_reported_as_error_not_crash(self):
        first = run_graph("RS-01", FakeLLM(BROKEN_RS01))["attempts"][0]
        self.assertEqual(first["passed"], 0)
        self.assertIsNone(first["total"])
        self.assertIn("SyntaxError", first["error"])


class TokenCountingFakeLLM(FakeLLM):
    """Like FakeLLM, but also adds to oneshot's USAGE the way the real ask_llm does (10 in, 5 out per call)."""

    def __call__(self, prompt):
        reflexion_graph.USAGE["calls"] += 1
        reflexion_graph.USAGE["prompt_tokens"] += 10
        reflexion_graph.USAGE["completion_tokens"] += 5
        return super().__call__(prompt)


class TraceTest(unittest.TestCase):
    """PLAN.md Task 8: the trace pairs each attempt with its lesson and records the task's calls and tokens."""

    TRACE_KEYS = {"task_id", "model", "max_attempts", "solved_visible", "stop_reason", "best_attempt", "usage",
                  "lessons", "attempts", "selftest", "self_tests", "self_tests_dropped", "distrusted"}

    def setUp(self):
        saved = dict(reflexion_graph.USAGE)
        self.addCleanup(reflexion_graph.USAGE.update, saved)

    def test_each_attempt_carries_the_lesson_written_after_it(self):
        lessons = ["Lesson after attempt 1.", "Lesson after attempt 2."]
        final = run_graph("RS-01", FakeLLM(WRONG_RS01, BROKEN_RS01, GOOD_RS01, lesson=lessons))
        trace = reflexion_graph.build_trace("RS-01", final)
        self.assertEqual(set(trace), self.TRACE_KEYS)
        self.assertEqual([a["lesson"] for a in trace["attempts"]], lessons + [None])   # last attempt passed
        self.assertEqual([a["passed"] for a in trace["attempts"]], [1, 0, 3])
        self.assertEqual(set(trace["attempts"][0]), ATTEMPT_KEYS | {"lesson"})
        self.assertNotIn("lesson", final["attempts"][0])                                # state is not changed
        json.dumps(trace)

    def test_usage_is_this_tasks_share_of_the_running_total(self):
        reflexion_graph.USAGE.update(calls=100, prompt_tokens=1000, completion_tokens=500)  # earlier tasks
        with mock.patch.object(reflexion_graph, "ask_llm", TokenCountingFakeLLM(WRONG_RS01, GOOD_RS01)):
            final = reflexion_graph.solve("RS-01")
        # generate, reflect, generate = 3 calls x (10 in, 5 out)
        self.assertEqual(final["usage"], {"calls": 3, "prompt_tokens": 30, "completion_tokens": 15})
        self.assertEqual(reflexion_graph.build_trace("RS-01", final)["usage"], final["usage"])

    def test_calls_are_counted_even_without_token_data(self):
        final = run_graph("RS-01", FakeLLM(WRONG_RS01))     # plain fake: USAGE untouched
        n = reflexion_graph.MAX_ATTEMPTS
        self.assertEqual(final["usage"], {"calls": 2 * n - 1, "prompt_tokens": 0, "completion_tokens": 0})

    def test_stop_reason(self):
        defaults = {"MAX_ATTEMPTS": 4, "MAX_CALLS_PER_TASK": 12}
        cases = [(FakeLLM(GOOD_RS01), defaults, "passed"),
                 (FakeLLM(WRONG_RS01), defaults, "max_attempts"),
                 (FakeLLM(WRONG_RS01), dict(defaults, MAX_CALLS_PER_TASK=3), "call_budget")]
        for fake, overrides, expected in cases:
            with self.subTest(expected=expected), mock.patch.multiple(reflexion_graph, **overrides):
                final = run_graph("RS-01", fake)
                trace = reflexion_graph.build_trace("RS-01", final)
                self.assertEqual(trace["stop_reason"], expected)
                self.assertEqual(trace["solved_visible"], expected == "passed")


class BestSoFarTest(unittest.TestCase):
    """PLAN.md Task 10: the output is the best attempt on the visible tests, never a worse later one."""

    def best_of(self, *replies):
        final = run_graph("RS-01", FakeLLM(*replies))
        return final, final["best"]

    def test_worse_retry_does_not_replace_better_code(self):
        final, best = self.best_of(ALMOST_RS01, WRONG_RS01)             # 2/3, then 1/3 (x3)
        self.assertEqual([a["passed"] for a in final["attempts"]], [2, 1, 1, 1])
        self.assertEqual((best["n"], best["passed"], best["total"]), (1, 2, 3))
        self.assertEqual(best["code"], final["attempts"][0]["code"])     # attempt 1's code is the output
        self.assertNotEqual(best["code"], final["code"])                 # ...not the last attempt's
        self.assertEqual(reflexion_graph.build_trace("RS-01", final)["best_attempt"], 1)

    def test_better_retry_replaces_it(self):
        final, best = self.best_of(ALMOST_RS01, GOOD_RS01)
        self.assertEqual((best["n"], best["passed"]), (2, 3))
        self.assertEqual(best["code"], final["code"])

    def test_code_that_cannot_load_never_wins(self):
        final, best = self.best_of(WRONG_RS01, BROKEN_RS01)             # 1/3, then load errors
        self.assertEqual(best["n"], 1)
        final, best = self.best_of(BROKEN_RS01, WRONG_RS01, BROKEN_RS01)  # load error, 1/3, then load errors
        self.assertEqual(best["n"], 2)

    def test_ties_go_to_the_latest_attempt(self):
        final, best = self.best_of(WRONG_RS01)                          # 1/3 every time
        self.assertEqual(best["n"], reflexion_graph.MAX_ATTEMPTS)

    def test_pass_on_first_attempt(self):
        final, best = self.best_of(GOOD_RS01)
        self.assertEqual(best, {"n": 1, "code": final["code"], "passed": 3, "total": 3})

    def test_retry_prompt_still_shows_the_latest_code(self):
        fake = FakeLLM(ALMOST_RS01, WRONG_RS01, GOOD_RS01)
        run_graph("RS-01", fake)
        self.assertIn('return Decimal("0.00")', fake.prompts[2])          # attempt 2's code, which lesson 2 is about

    def test_rank_order(self):
        rank = reflexion_graph.rank
        no_load = {"passed": 0, "error": "SyntaxError"}
        self.assertLess(rank(None), rank(no_load))
        self.assertLess(rank(no_load), rank({"passed": 0, "error": None}))
        self.assertLess(rank({"passed": 0, "error": None}), rank({"passed": 1, "error": None}))


# Passes all 3 visible tests but lets Voyager skip the ATM fee too (breaks Rule 6): a bug only a self-test can see.
VOYAGER_BUG_RS01 = '''```python
from decimal import Decimal, ROUND_HALF_UP


def foreign_transaction_fee(amount, card_tier, is_atm, merchant_country):
    if amount <= 0 or merchant_country.upper() == "US" or card_tier.lower() == "voyager":
        return Decimal("0.00")
    fee = Decimal("3.00") + amount * Decimal("0.01") if is_atm else amount * Decimal("0.03")
    return fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
```'''

SELF_CASES = """```python
CASES = [
    {'name': 'a', 'args': 'Decimal("100.00"), "voyager", True, "FR"', 'expect': 'Decimal("4.00")', 'rule': 'Rule 6'},
    {'name': 'b', 'args': 'Decimal("50.00"), "classic", False, "us"', 'expect': 'Decimal("0.00")', 'rule': 'Rule 3'},
]
```"""
VISIBLE_ANSWERS = ["Decimal('3.00')", "Decimal('0.00')", "Decimal('5.00')"]   # RS-01's visible tests, recomputed
AGREE = VISIBLE_ANSWERS + ["Decimal('4.00')", "Decimal('0.00')"]               # both self-tests trusted
DISAGREE = VISIBLE_ANSWERS + ["Decimal('0.00')", "Decimal('1.50')"]            # neither trusted


def self_test_llm(*replies, answers=AGREE):
    return FakeLLM(*replies, self_cases=SELF_CASES, answers=answers)


class SelfTestGraphTest(unittest.TestCase):
    """PLAN.md Task 13: write_tests runs once, evaluate adds trusted self-tests, all_passed needs both suites."""

    def run_on(self, fake, **overrides):
        settings = {"SELFTEST": True, "MAX_ATTEMPTS": 4, "MAX_CALLS_PER_TASK": 12}
        settings.update(overrides)
        with mock.patch.multiple(reflexion_graph, **settings):
            return run_graph("RS-01", fake)

    def test_off_means_basic_reflexion(self):
        fake = self_test_llm(VOYAGER_BUG_RS01, GOOD_RS01)
        final = run_graph("RS-01", fake)                                   # SELFTEST=0 for this module
        self.assertEqual((final["self_tests"], fake.write_prompts, final["llm_calls"]), ([], [], 1))
        self.assertEqual(len(final["attempts"]), 1)                        # the Voyager bug goes unnoticed
        self.assertNotIn("self_passed", final["attempts"][0])

    def test_tests_are_written_and_filtered_once(self):
        fake = self_test_llm(GOOD_RS01)
        final = self.run_on(fake)
        self.assertEqual([c["name"] for c in final["self_tests"]], ["self_1", "self_2"])
        self.assertEqual((len(fake.write_prompts), len(fake.recompute_prompts)), (1, 1))
        self.assertEqual(final["llm_calls"], 3)                            # write + recompute + generate
        a = final["attempts"][0]
        self.assertEqual((a["passed"], a["total"], a["self_passed"], a["self_total"]), (3, 3, 2, 2))
        self.assertTrue(final["test_report"]["all_passed"])

    def test_failing_self_test_forces_a_retry(self):
        fake = self_test_llm(VOYAGER_BUG_RS01, GOOD_RS01)
        final = self.run_on(fake)
        first, second = final["attempts"]
        self.assertEqual((first["passed"], first["self_passed"]), (3, 1))  # visible all pass, one self-test fails
        self.assertEqual([(f["source"], f["name"]) for f in first["failures"]], [("self", "self_1")])
        self.assertEqual((second["passed"], second["self_passed"]), (3, 2))
        prompt = fake.reflect_prompts[0]
        self.assertIn("Visible tests (given with the task, always correct): passed 3 of 3.", prompt)
        self.assertIn("passed 1 of 2.", prompt)
        self.assertIn('- [self-test] self_1: foreign_transaction_fee(Decimal("100.00"), "voyager", True, "FR") -> '
                      "expected Decimal('4.00'), got Decimal('0.00')", prompt)
        self.assertIn("[self-test] self_1", fake.prompts[1])               # the retry prompt sees it too
        self.assertEqual(len(fake.recompute_prompts), 1)                   # not re-written per attempt

    def test_untrusted_tests_are_not_used(self):
        fake = self_test_llm(VOYAGER_BUG_RS01, GOOD_RS01, answers=DISAGREE)
        final = self.run_on(fake)
        self.assertEqual(final["self_tests"], [])
        self.assertEqual(len(final["self_tests_dropped"]), 2)
        self.assertEqual(len(final["attempts"]), 1)                        # back to visible-only behaviour
        self.assertEqual(final["llm_calls"], 3)

    def test_stuck_on_a_self_test_still_saves_visible_passing_code(self):
        final = self.run_on(self_test_llm(VOYAGER_BUG_RS01))
        trace = reflexion_graph.build_trace("RS-01", final)
        self.assertEqual(trace["stop_reason"], "max_attempts")
        self.assertTrue(trace["solved_visible"])                           # from the best attempt
        self.assertTrue(trace["selftest"])
        self.assertEqual(len(trace["self_tests"]), 2)
        self.assertEqual(final["llm_calls"], 2 + 4 + 3)                     # self-tests + 4 generate + 3 reflect

    def test_self_test_calls_count_against_the_budget(self):
        final = self.run_on(self_test_llm(VOYAGER_BUG_RS01), MAX_CALLS_PER_TASK=5)
        self.assertEqual((final["llm_calls"], len(final["attempts"])), (5, 2))   # 2 + 1, one retry (+2), stop

    def test_code_that_cannot_load_skips_self_tests(self):
        final = self.run_on(self_test_llm(BROKEN_RS01, GOOD_RS01))
        first = final["attempts"][0]
        self.assertIn("SyntaxError", first["error"])
        self.assertNotIn("self_passed", first)
        self.assertEqual(final["attempts"][1]["self_passed"], 2)

    def test_rank_puts_visible_tests_first(self):
        rank = reflexion_graph.rank
        self.assertGreater(rank({"passed": 3, "self_passed": 0}), rank({"passed": 2, "self_passed": 6}))
        self.assertGreater(rank({"passed": 3, "self_passed": 2}), rank({"passed": 3, "self_passed": 1}))

    def test_best_never_trades_a_visible_test_for_self_tests(self):
        # Attempt 1 passes visible (self 1/2); attempts 2-4 ignore the ATM rule and fail a visible test.
        final = self.run_on(self_test_llm(VOYAGER_BUG_RS01, ALMOST_RS01))
        self.assertEqual([a["passed"] for a in final["attempts"]], [3, 2, 2, 2])
        self.assertEqual(final["best"]["n"], 1)
        self.assertEqual((final["best"]["self_passed"], final["best"]["self_total"]), (1, 2))

    def test_self_test_crash_is_a_failure_not_a_load_error(self):
        visible = {"passed": 3, "total": 3, "all_passed": True, "error": None, "failures": []}
        own = {"passed": 0, "total": None, "all_passed": False, "error": "timed out after 10s", "failures": []}
        merged = reflexion_graph.merge_reports(visible, own, 4)
        self.assertIsNone(merged["error"])
        self.assertFalse(merged["all_passed"])
        self.assertEqual((merged["self_passed"], merged["self_total"]), (0, 4))
        self.assertIn("timed out after 10s", reflexion_graph.describe_results(merged))
        self.assertNotIn("could not be loaded", reflexion_graph.describe_results(merged))


# self_2 is WRONG (a lowercase "us" merchant pays no fee, Rule 3), but the fake recompute agrees, so it is trusted.
SELF_CASES_ONE_WRONG = """```python
CASES = [
    {'name': 'a', 'args': 'Decimal("100.00"), "voyager", True, "FR"', 'expect': 'Decimal("4.00")', 'rule': 'Rule 6'},
    {'name': 'b', 'args': 'Decimal("50.00"), "classic", False, "us"', 'expect': 'Decimal("1.50")', 'rule': 'Rule 3'},
]
```"""
AGREE_WITH_WRONG = VISIBLE_ANSWERS + ["Decimal('4.00')", "Decimal('1.50')"]


def wrong_test_llm(*replies, lesson):
    return FakeLLM(*replies, self_cases=SELF_CASES_ONE_WRONG, answers=AGREE_WITH_WRONG, lesson=lesson)


class DistrustTest(unittest.TestCase):
    """PLAN.md Task 14: reflect can flag a failing self-test as contradicting the spec; evaluate then skips it."""

    def run_on(self, fake):
        with mock.patch.multiple(reflexion_graph, SELFTEST=True, MAX_ATTEMPTS=4, MAX_CALLS_PER_TASK=12):
            return run_graph("RS-01", fake)

    def test_flagged_test_is_skipped_by_the_next_evaluate(self):
        fake = wrong_test_llm(VOYAGER_BUG_RS01, GOOD_RS01,
                              lesson="Rule 6: Voyager pays the ATM fee. self_2 contradicts Rule 3.\nDISTRUST: self_2")
        final = self.run_on(fake)
        first, second = final["attempts"]
        self.assertEqual(sorted(f["name"] for f in first["failures"]), ["self_1", "self_2"])
        self.assertEqual(final["distrusted"], ["self_2"])
        self.assertEqual((second["self_passed"], second["self_total"]), (1, 1))   # self_2 no longer run
        self.assertTrue(final["test_report"]["all_passed"])
        self.assertEqual(final["lessons"], ["Rule 6: Voyager pays the ATM fee. self_2 contradicts Rule 3."])
        self.assertIn("DISTRUST: <names of wrong self-tests", fake.reflect_prompts[0])
        self.assertIn("[visible] tests are always right", fake.reflect_prompts[0])

    def test_stops_when_only_distrusted_failures_remain(self):
        fake = wrong_test_llm(GOOD_RS01, lesson="The code is right; self_2 contradicts Rule 3.\nDISTRUST: self_2")
        final = self.run_on(fake)
        self.assertEqual(len(final["attempts"]), 1)                          # no wasted retry
        self.assertEqual(len(fake.prompts), 1)
        self.assertEqual(final["llm_calls"], 2 + 1 + 1)                       # self-tests, generate, reflect
        trace = reflexion_graph.build_trace("RS-01", final)
        self.assertEqual((trace["stop_reason"], trace["solved_visible"], trace["distrusted"]),
                         ("passed", True, ["self_2"]))

    def test_only_currently_failing_self_tests_can_be_distrusted(self):
        fake = wrong_test_llm(GOOD_RS01, lesson="Hmm.\nDISTRUST: visible_1, self_1, self_7")   # all three invalid
        final = self.run_on(fake)
        self.assertEqual(final["distrusted"], [])
        self.assertEqual(len(final["attempts"]), 4)                          # still stuck on self_2

    def test_without_a_distrust_line_nothing_is_distrusted(self):
        final = self.run_on(wrong_test_llm(GOOD_RS01, lesson="Just a lesson."))
        self.assertEqual(final["distrusted"], [])
        self.assertEqual(final["lessons"][0], "Just a lesson.")

    def test_a_self_test_crash_cannot_be_distrusted(self):
        report = {"passed": 3, "total": 3, "error": None, "self_passed": 0, "self_total": 2, "failures": [
            {"name": "self-tests", "call": "(all self-tests)", "message": "timed out after 10s", "source": "self"}]}
        state = {"spec": "SPEC", "code": "CODE", "test_report": report}
        with mock.patch.object(reflexion_graph, "ask_llm", FakeLLM(lesson="It hangs.\nDISTRUST: self-tests")):
            update = reflexion_graph.reflect(state)
        self.assertEqual(update["distrusted"], [])

    def test_split_distrust(self):
        split = reflexion_graph.split_distrust
        self.assertEqual(split("A lesson.\nDISTRUST: none"), ("A lesson.", []))
        self.assertEqual(split("A lesson.\ndistrust: `self_2`; self_4 "), ("A lesson.", ["self_2", "self_4"]))
        self.assertEqual(split("No line here."), ("No line here.", []))
        self.assertEqual(split("DISTRUST: self_1"), ("", ["self_1"]))         # empty lesson -> fallback in reflect

    def test_nothing_left_to_fix_needs_all_visible_tests_passing(self):
        check = reflexion_graph.nothing_left_to_fix
        ok = {"passed": 3, "total": 3, "error": None, "failures": [{"name": "self_2", "source": "self"}]}
        self.assertTrue(check({"test_report": ok, "distrusted": ["self_2"]}))
        self.assertFalse(check({"test_report": ok, "distrusted": []}))
        self.assertFalse(check({"test_report": dict(ok, passed=2), "distrusted": ["self_2"]}))
        self.assertFalse(check({"test_report": dict(ok, error="SyntaxError"), "distrusted": ["self_2"]}))
        crash = dict(ok, failures=[{"name": "self-tests", "source": "self"}])  # a self-test crash is never excused
        self.assertFalse(check({"test_report": crash, "distrusted": ["self-tests"]}))


class MemoryTest(unittest.TestCase):
    """PLAN.md Task 7: attempt 2+ prompts carry every lesson so far, the previous code and its test results."""

    def test_first_attempt_prompt_is_exactly_the_one_shot_prompt(self):
        # Fair comparison: same prompt as starter/oneshot.py main() for attempt 1.
        spec = open(os.path.join(ROOT, "tasks", "RS-01_foreign_transaction_fee", "spec.md")).read()
        one_shot = ("Implement this function in Python 3.9 using only the standard library. "
                    "Return one python code block with the full module, imports included.\n\n" + spec)
        fake = FakeLLM(WRONG_RS01, GOOD_RS01)
        run_graph("RS-01", fake)
        self.assertEqual(fake.prompts[0], one_shot)
        self.assertNotIn("Lessons from earlier attempts", fake.prompts[0])

    def test_second_prompt_has_lesson_previous_code_and_results(self):
        fake = FakeLLM(WRONG_RS01, GOOD_RS01, lesson="Rule 4: purchases pay 3% of the amount.")
        run_graph("RS-01", fake)
        second = fake.prompts[1]
        self.assertIn("Harborline charges a fee", second)                         # spec still there
        self.assertIn("## Your previous attempt", second)
        self.assertIn('return Decimal("0.00")', second)                           # the wrong code
        self.assertIn("expected Decimal('3.00'), got Decimal('0.00')", second)    # its failure
        self.assertIn("1. Rule 4: purchases pay 3% of the amount.", second)       # numbered lesson
        self.assertLess(second.index("## Your previous attempt"), second.index("## Lessons from earlier attempts"))

    def test_every_lesson_is_carried_forward_in_order(self):
        lessons = ["Lesson about rule 2.", "Lesson about rule 6.", "Lesson about rule 7."]
        fake = FakeLLM(WRONG_RS01, WRONG_RS01, WRONG_RS01, GOOD_RS01, lesson=lessons)
        final = run_graph("RS-01", fake)
        self.assertEqual(final["lessons"], lessons)
        third, fourth = fake.prompts[2], fake.prompts[3]
        self.assertIn("1. Lesson about rule 2.\n2. Lesson about rule 6.", third)
        self.assertNotIn("Lesson about rule 7.", third)                           # not written yet
        self.assertIn("1. Lesson about rule 2.\n2. Lesson about rule 6.\n3. Lesson about rule 7.", fourth)

    def test_load_error_reaches_the_next_prompt(self):
        fake = FakeLLM(BROKEN_RS01, GOOD_RS01)
        run_graph("RS-01", fake)
        self.assertIn("could not be loaded or run", fake.prompts[1])
        self.assertIn("SyntaxError", fake.prompts[1])


if __name__ == "__main__":
    unittest.main()
