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

    def test_prompt_contains_the_spec(self):
        self.assertIn("Foreign transaction fee", self.fake.prompts[0])
        self.assertIn("def foreign_transaction_fee", self.fake.prompts[0])

    def test_trace_is_json_serialisable(self):
        json.dumps({"task_id": "RS-01", "lessons": self.final["lessons"], "attempts": self.final["attempts"]})


class FailingCodeTest(unittest.TestCase):
    """Attempt counts are not asserted here: Task 5 makes failing code retry."""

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
