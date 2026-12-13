"""RuleSmith: Reflexion graph skeleton. Fill in the TODOs.

    python starter/reflexion_graph.py RS-09        # one task, prints every attempt
    python starter/reflexion_graph.py              # all tasks -> runs/reflexion/

Graph:   generate -> evaluate -> (all pass or out of attempts?) -> END
                                        \\-> reflect -> generate ...
"""
import json, operator, os, sys
from typing import Annotated, TypedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from harness.runner import TASKS, run_tests
from langgraph.graph import StateGraph, END
from starter.oneshot import MODEL, USAGE, ask_llm, extract_code

# Stop rule. 4 attempts matches the mentors' "basic Reflexion" baseline; re-tuned from trace data in PLAN.md Task 15.
MAX_ATTEMPTS = int(os.environ.get("MAX_ATTEMPTS", 4))
# Cost guard: LLM calls one task may use. Basic Reflexion needs at most 2 per attempt (generate + reflect) = 8;
# 12 leaves room for the self-test calls added later.
MAX_CALLS_PER_TASK = int(os.environ.get("MAX_CALLS_PER_TASK", 12))
CALLS_PER_RETRY = 2   # reflect + generate: a retry starts only if it fits in the budget, so the budget is never exceeded

# Fixed first line of every reflect prompt (tests use it to tell reflect calls from generate calls).
REFLECT_HEADER = "You are reviewing a failed attempt at implementing a bank business rule in Python."
MAX_ERROR_CHARS = 1500   # a traceback's useful part is at the end; keep prompts short


class State(TypedDict):
    task_id: str
    spec: str
    code: str                                         # latest attempt (replaced each loop)
    test_report: dict                                 # latest run_tests() result (replaced)
    lessons: Annotated[list, operator.add]            # memory: every reflection so far (appended)
    attempts: Annotated[list, operator.add]           # trace: one dict per attempt (appended)
    llm_calls: Annotated[int, operator.add]           # cost guard: LLM calls made for this task (summed)
    best: dict                                        # best attempt so far {n, code, passed, total} (replaced)


def generate(state: State) -> dict:
    """Write (or rewrite) the function. On attempt 2+ the prompt must include the lessons."""
    # Attempt 1 is the exact one-shot prompt, so any gain over one-shot comes from the retries.
    prompt = ("Implement this function in Python 3.9 using only the standard library. "
              "Return one python code block with the full module, imports included.\n\n" + state["spec"])
    if state["lessons"]:
        # Memory: the last attempt and its results, then EVERY lesson so far (numbered, oldest first) last,
        # so they are the freshest thing the model reads before writing code.
        lessons = "\n".join(f"{i}. {lesson}" for i, lesson in enumerate(state["lessons"], 1))
        prompt += (f"\n\n## Your previous attempt\n```python\n{state['code']}\n```\n\n"
                   f"## Its test results\n{describe_results(state['test_report'])}\n\n"
                   f"## Lessons from earlier attempts (apply all of them)\n{lessons}\n\n"
                   "Write a corrected version. Fix every problem the lessons describe, keep what already works, "
                   "use only the Python 3.9 standard library, and keep the exact function name and signature. "
                   "Return one python code block with the full module.")
    code = extract_code(ask_llm(prompt))
    return {"code": code, "llm_calls": 1}


def evaluate(state: State) -> dict:
    """Run the visible tests. (Stretch: also run tests your agent wrote itself.)"""
    report = run_tests(state["task_id"], state["code"], suite="visible")
    attempt = {"n": len(state["attempts"]) + 1, "code": state["code"], "passed": report["passed"],
               "total": report["total"], "failures": report["failures"], "error": report["error"]}
    update = {"test_report": report, "attempts": [attempt]}
    if rank(attempt) >= rank(state.get("best")):   # ties go to the later attempt: it has seen more lessons
        update["best"] = {k: attempt[k] for k in ("n", "code", "passed", "total")}
    return update


def rank(attempt) -> tuple:
    """How good an attempt is on the visible tests: more passed is better; code that cannot load is worst."""
    if not attempt:
        return (-1, 0)                                  # no attempt yet: anything beats it
    loaded = 0 if attempt.get("error") else 1
    return (loaded, attempt.get("passed") or 0)


def describe_results(report: dict) -> str:
    """The test report as plain text for a prompt: the load/run error, or one line per failing test."""
    if report.get("error"):
        return "The code could not be loaded or run:\n" + report["error"].strip()[-MAX_ERROR_CHARS:]
    lines = [f"Passed {report.get('passed')} of {report.get('total')} tests. Failures:"]
    lines += [f"- {f['name']}: {f['call']} -> {f['message']}" for f in report.get("failures", [])]
    return "\n".join(lines)


def reflect(state: State) -> dict:
    """Turn the test failures into a short, specific lesson for the next attempt."""
    report = state["test_report"]
    prompt = (f"{REFLECT_HEADER}\n\n"
              f"## Rule specification\n{state['spec']}\n\n"
              f"## Code that was tested\n```python\n{state['code']}\n```\n\n"
              f"## Test results\n{describe_results(report)}\n\n"
              "Write a lesson for the next attempt as ONE short paragraph of 2-4 sentences: plain text, no list, "
              "no code block. In it: name the numbered rule from the specification that the code broke "
              "(for example \"Rule 7\"), or the error that stopped it from running; say why the code got it wrong; "
              "and say concretely what to do differently.\n"
              "Constraints the fix must respect: Python 3.9 standard library only (installing packages is not an "
              "option), and the exact function name and signature from the specification.")
    lesson = (ask_llm(prompt) or "").strip()
    if not lesson:   # never store an empty lesson: fall back to the raw test results
        lesson = "The previous attempt failed. " + describe_results(report)[:300]
    return {"lessons": [lesson], "llm_calls": 1}


def should_continue(state: State) -> str:
    """Router after evaluate: stop on success, on the attempt cap, or when the task's call budget is spent."""
    if state["test_report"].get("all_passed"):
        return "done"
    if len(state["attempts"]) >= MAX_ATTEMPTS:
        return "done"
    if state["llm_calls"] + CALLS_PER_RETRY > MAX_CALLS_PER_TASK:   # another retry would go over budget
        return "done"
    return "reflect"


def build_graph():
    g = StateGraph(State)
    g.add_node("generate", generate)
    g.add_node("evaluate", evaluate)
    g.add_node("reflect", reflect)
    g.set_entry_point("generate")
    g.add_edge("generate", "evaluate")
    g.add_conditional_edges("evaluate", should_continue, {"reflect": "reflect", "done": END})
    g.add_edge("reflect", "generate")
    return g.compile()


def solve(task_id: str) -> dict:
    spec = open(os.path.join(ROOT, "tasks", TASKS[task_id]["folder"], "spec.md")).read()
    start = {"task_id": task_id, "spec": spec, "code": "", "test_report": {}, "lessons": [], "attempts": [], "llm_calls": 0,
             "best": None}
    # Backstop: each attempt is up to 3 graph steps (generate, evaluate, reflect). LangGraph's own default limit is
    # ~10,000 steps, so if should_continue ever had a bug the loop would run (and bill) for a very long time.
    # This raises GraphRecursionError just past the planned maximum instead.
    before = dict(USAGE)   # USAGE is a running total for the whole process: the difference is this task's tokens
    final = build_graph().invoke(start, config={"recursion_limit": 3 * MAX_ATTEMPTS + 5})
    final["usage"] = {"calls": final["llm_calls"],
                      "prompt_tokens": USAGE["prompt_tokens"] - before["prompt_tokens"],
                      "completion_tokens": USAGE["completion_tokens"] - before["completion_tokens"]}
    return final


def stop_reason(final: dict) -> str:
    """Why the loop ended, mirroring should_continue: passed, max_attempts or call_budget."""
    if final["test_report"].get("all_passed"):
        return "passed"
    if len(final["attempts"]) >= MAX_ATTEMPTS:
        return "max_attempts"
    return "call_budget"


def build_trace(task_id: str, final: dict) -> dict:
    """The trace log for one task: every attempt with its test results and the lesson written after it."""
    lessons = final["lessons"]
    # reflect runs once after each failed attempt except the last, so lessons[i] is the lesson about attempts[i].
    attempts = [dict(a, lesson=lessons[i] if i < len(lessons) else None) for i, a in enumerate(final["attempts"])]
    return {"task_id": task_id, "model": MODEL, "max_attempts": MAX_ATTEMPTS,
            "solved_visible": bool(final["test_report"].get("all_passed")), "stop_reason": stop_reason(final),
            "best_attempt": final["best"]["n"], "usage": final["usage"], "lessons": lessons, "attempts": attempts}


if __name__ == "__main__":
    ids = sys.argv[1:] or sorted(TASKS)
    out = os.path.join(ROOT, "runs", "reflexion"); os.makedirs(os.path.join(out, "traces"), exist_ok=True)
    for tid in ids:
        final = solve(tid)
        trace = build_trace(tid, final)
        open(os.path.join(out, f"{tid}.py"), "w").write(final["best"]["code"])   # best-so-far, not the last
        json.dump(trace, open(os.path.join(out, "traces", f"{tid}.json"), "w"), indent=2)
        best, u = final["best"], trace["usage"]
        print(f"{tid}: {len(final['attempts'])} attempt(s), best #{best['n']} visible {best['passed']}/{best['total']}, "
              f"{trace['stop_reason']}, {u['calls']} calls, {u['prompt_tokens']}+{u['completion_tokens']} tokens")
    json.dump(dict(model=MODEL, tasks=list(ids), **USAGE), open(os.path.join(out, "usage.json"), "w"), indent=2)
    print(f"usage: {USAGE['calls']} calls, {USAGE['prompt_tokens']} prompt + {USAGE['completion_tokens']} "
          f"completion tokens -> {os.path.relpath(out, ROOT)}/usage.json")
