"""Offline tests for starter/summarize.py (PLAN.md Task 15): made-up run folders in a temp directory.

    python -m unittest tests.test_summarize -v
"""
import json, os, sys, tempfile, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from starter import summarize


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(data, fh)


def score(solved_by_task):
    return {"suite": "x", "solved": sum(solved_by_task.values()), "total": len(solved_by_task),
            "tasks": [{"task_id": t, "solved": s, "passed": 0, "total": 3, "note": "not used"}
                      for t, s in solved_by_task.items()]}


def trace(tid, n_attempts, stop):
    return {"task_id": tid, "max_attempts": 4, "stop_reason": stop, "attempts": [{"n": i} for i in range(n_attempts)]}


class SummarizeTest(unittest.TestCase):

    def setUp(self):
        self.dir = tempfile.mkdtemp()
        # one-shot: 2 runs scored, no usage.json (like Task 2), no traces
        for n, check in ((1, {"RS-01": True, "RS-02": False}), (2, {"RS-01": True, "RS-02": True})):
            write(os.path.join(self.dir, f"oneshot_{n}", "score_check.json"), score(check))
            write(os.path.join(self.dir, f"oneshot_{n}", "score_visible.json"), score(check))
        # basic Reflexion: 1 run with usage and traces; run 2 exists but was never scored
        run = os.path.join(self.dir, "reflexion_basic_1")
        write(os.path.join(run, "score_check.json"), score({"RS-01": True, "RS-02": True}))
        write(os.path.join(run, "score_visible.json"), score({"RS-01": True, "RS-02": False}))
        write(os.path.join(run, "usage.json"), {"calls": 8, "prompt_tokens": 900, "completion_tokens": 100})
        write(os.path.join(run, "traces", "RS-01.json"), trace("RS-01", 1, "passed"))
        write(os.path.join(run, "traces", "RS-02.json"), trace("RS-02", 4, "max_attempts"))
        os.makedirs(os.path.join(self.dir, "reflexion_basic_2"))

    def test_rows(self):
        one = summarize.summary_row("one-shot", summarize.load_approach(self.dir, "oneshot"))
        self.assertEqual((one["runs"], one["check"], one["check_avg"]), (2, [1, 2], 1.5))
        self.assertEqual((one["calls_avg"], one["tokens_avg"], one["attempts_avg"]), (2, None, 1.0))  # 1 call/task
        basic = summarize.summary_row("basic", summarize.load_approach(self.dir, "reflexion_basic"))
        self.assertEqual(basic["runs"], 1)                                   # the unscored run is left out
        self.assertEqual((basic["check_avg"], basic["visible_avg"]), (2, 1))
        self.assertEqual((basic["calls_avg"], basic["tokens_avg"], basic["attempts_avg"]), (8, 1000, 2.5))

    def test_attempt_profile(self):
        p = summarize.attempt_profile(summarize.load_approach(self.dir, "reflexion_basic"))
        self.assertEqual(p, {"task_runs": 2, "passed_at": {1: 1}, "capped": 1, "capped_but_check_solved": 1,
                             "call_budget": 0, "max_attempts": 4})

    def test_render(self):
        text = summarize.render(self.dir)
        self.assertIn("| one-shot | 2 | 1 / 2 | **1.5/20** |", text)
        self.assertIn("| basic Reflexion | 1 | 2 | **2.0/20** |", text)   # 2.0 is a float average
        self.assertIn("| RS-02 | ·✓ | ✓ |", text)
        self.assertIn("Hit the attempt cap: 1 (of which solved on check anyway: 1)", text)
        self.assertNotIn("self-tests", text)                                # approach with no runs is skipped
        self.assertNotIn("not used", text)                                  # only solved flags are read

    def test_missing_runs_folder(self):
        self.assertNotIn("| one-shot", summarize.render(tempfile.mkdtemp()))


if __name__ == "__main__":
    unittest.main()
