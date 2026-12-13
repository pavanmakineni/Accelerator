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

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from starter import reflexion_graph  # noqa: E402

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

BROKEN_RS01 = '''```python
def foreign_transaction_fee(amount, card_tier, is_atm, merchant_country)
    return 0
```'''

ATTEMPT_KEYS = {"n", "code", "passed", "total", "failures", "error"}


class FakeLLM:
    """Replaces ask_llm: returns canned replies in order (repeating the last) and records every prompt."""

    def __init__(self, *replies):
        self.replies = list(replies)
        self.prompts = []

    def __call__(self, prompt):
        self.prompts.append(prompt)
        return self.replies[min(len(self.prompts), len(self.replies)) - 1]


def run_graph(task_id, fake):
    with mock.patch.object(reflexion_graph, "ask_llm", fake):
        return reflexion_graph.solve(task_id)


class GraphStructureTest(unittest.TestCase):
    def test_graph_has_the_three_nodes(self):
        nodes = set(reflexion_graph.build_graph().get_graph().nodes)
        self.assertTrue({"generate", "evaluate", "reflect"} <= nodes)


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
        json.dumps({"task_id": "RS-01", "lessons": self.final["lessons"], "attempts": self.final["attempts"]})


class StopRuleTest(unittest.TestCase):
    """PLAN.md Task 5: the loop stops on all-pass, on MAX_ATTEMPTS, or when the task's call budget is spent."""

    def test_always_wrong_code_stops_at_max_attempts(self):
        fake = FakeLLM(WRONG_RS01)
        final = run_graph("RS-01", fake)
        n = reflexion_graph.MAX_ATTEMPTS
        self.assertEqual(len(final["attempts"]), n)
        self.assertEqual([a["n"] for a in final["attempts"]], list(range(1, n + 1)))
        self.assertEqual(len(final["lessons"]), n - 1)       # reflect runs between attempts, not after the last
        self.assertEqual(final["llm_calls"], len(fake.prompts))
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

    def test_call_budget_stops_early(self):
        with mock.patch.object(reflexion_graph, "MAX_CALLS_PER_TASK", 2):
            final = run_graph("RS-01", FakeLLM(WRONG_RS01))
        self.assertEqual(final["llm_calls"], 2)
        self.assertEqual(len(final["attempts"]), 2)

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


if __name__ == "__main__":
    unittest.main()
