"""Offline tests for the usage counter in starter/oneshot.py: a fake OpenAI client, no API calls.

    python -m unittest discover tests
"""
import os
import sys
import unittest
from types import SimpleNamespace
from unittest import mock

os.environ["OPENAI_API_KEY"] = "test-not-a-real-key"   # before import: oneshot.py builds the client at import time

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from starter import oneshot


def fake_response(text, prompt_tokens=None, completion_tokens=None):
    """The shape of an OpenAI chat completion that ask_llm reads: choices[0].message.content and usage."""
    usage = None if prompt_tokens is None else SimpleNamespace(prompt_tokens=prompt_tokens,
                                                               completion_tokens=completion_tokens)
    return SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=text))], usage=usage)


def fake_client(create):
    return SimpleNamespace(chat=SimpleNamespace(completions=SimpleNamespace(create=create)))


class UsageCounterTest(unittest.TestCase):
    def setUp(self):
        # Start every test from zero and put the real totals back afterwards.
        saved = dict(oneshot.USAGE)
        oneshot.USAGE.update(calls=0, prompt_tokens=0, completion_tokens=0)
        self.addCleanup(oneshot.USAGE.update, saved)

    def ask(self, create, prompt="hello"):
        with mock.patch.object(oneshot, "client", fake_client(create)):
            return oneshot.ask_llm(prompt)

    def test_counts_calls_and_tokens(self):
        replies = iter([fake_response("one", 100, 40), fake_response("two", 30, 5)])
        create = lambda **kwargs: next(replies)
        self.assertEqual(self.ask(create), "one")
        self.assertEqual(self.ask(create), "two")
        self.assertEqual(oneshot.USAGE, {"calls": 2, "prompt_tokens": 130, "completion_tokens": 45})

    def test_missing_usage_still_counts_the_call(self):
        self.ask(lambda **kwargs: fake_response("no usage"))
        self.assertEqual(oneshot.USAGE, {"calls": 1, "prompt_tokens": 0, "completion_tokens": 0})

    def test_failed_call_is_not_counted(self):
        def create(**kwargs):
            raise RuntimeError("API down")
        with self.assertRaises(RuntimeError):
            self.ask(create)
        self.assertEqual(oneshot.USAGE["calls"], 0)

    def test_client_gives_up_on_a_hung_request(self):
        # A run once stalled ~25 min on one unanswered request with the library default (600 s x 3 tries).
        self.assertEqual((oneshot.client.timeout, oneshot.client.max_retries), (60, 2))

    def test_request_still_uses_model_and_prompt(self):
        seen = {}
        def create(**kwargs):
            seen.update(kwargs)
            return fake_response("ok", 1, 1)
        self.ask(create, prompt="the spec")
        self.assertEqual(seen["model"], oneshot.MODEL)
        self.assertEqual(seen["messages"][-1], {"role": "user", "content": "the spec"})


if __name__ == "__main__":
    unittest.main()
