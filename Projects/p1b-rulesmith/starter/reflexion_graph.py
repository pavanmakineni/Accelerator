"""RuleSmith: Reflexion graph skeleton. Fill in the TODOs.

    python starter/reflexion_graph.py RS-09        # one task, prints every attempt
    python starter/reflexion_graph.py              # all tasks -> runs/reflexion/
    SELFTEST=1 python starter/reflexion_graph.py   # also write + trust-filter self-tests (starter/selftests.py)

Graph:   write_tests -> generate -> evaluate -> (all pass or out of attempts?) -> END
                                                      \\-> reflect -> generate ...
         write_tests does nothing unless SELFTEST=1, so SELFTEST=0 is exactly basic Reflexion.
"""
import json, operator, os, sys
from typing import Annotated, TypedDict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from harness.runner import TASKS, run_tests
from langgraph.graph import StateGraph, END
from starter.oneshot import MODEL, USAGE, ask_llm, extract_code
from starter import selftests

# Stop rule. 4 attempts matches the mentors' "basic Reflexion" baseline; re-tuned from trace data in PLAN.md Task 15.
MAX_ATTEMPTS = int(os.environ.get("MAX_ATTEMPTS", 4))
# Cost guard: LLM calls one task may use. Basic Reflexion needs at most 2 per attempt (generate + reflect) = 8;
# 12 leaves room for the self-test calls added later.
MAX_CALLS_PER_TASK = int(os.environ.get("MAX_CALLS_PER_TASK", 12))
# Self-tests (PLAN.md Tasks 11-13): off by default, so the basic agent stays reproducible.
SELFTEST = os.environ.get("SELFTEST", "0") == "1"
CALLS_PER_RETRY = 2   # reflect + generate: a retry starts only if it fits in the budget, so the budget is never exceeded

# Fixed first line of every reflect prompt (tests use it to tell reflect calls from generate calls).
REFLECT_HEADER = "You are reviewing a failed attempt at implementing a bank business rule in Python."
SELF_CRASH = "self-tests"   # failure name used when the self-test run itself crashes or hangs (never distrusted)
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
    self_tests: list                                  # trusted self-written tests, set once by write_tests
    self_tests_dropped: list                          # proposed self-tests the trust filter rejected (for the trace)
    distrusted: Annotated[list, operator.add]         # self-test names reflect judged wrong; evaluate skips them


def visible_cases(task_id: str) -> list:
    """The task's visible CASES, read as plain values (the file is a CASES = [...] literal)."""
    path = os.path.join(ROOT, "tasks", TASKS[task_id]["folder"], "tests_visible.py")
    with open(path) as fh:
        return selftests.parse_list(fh.read(), "CASES") or []


def write_self_tests(state: State) -> dict:
    """Entry node `write_tests`: once per task, propose edge-case tests and keep only the trusted ones.

    Off (SELFTEST=0): no LLM calls and no self-tests. On: 1 call to write them, plus 1 to recompute their answers
    if any were well-formed."""
    if not SELFTEST:
        return {"self_tests": [], "self_tests_dropped": []}
    task_id, spec = state["task_id"], state["spec"]
    visible = visible_cases(task_id)
    cases = selftests.write_tests(spec, visible, ask=ask_llm)
    kept, dropped = selftests.trusted(spec, TASKS[task_id]["func"], cases, visible, ask=ask_llm)
    return {"self_tests": kept, "self_tests_dropped": dropped, "llm_calls": 1 + (1 if cases else 0)}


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
    """Run the visible tests (ground truth) and, if there are any, the trusted self-tests."""
    report = run_tests(state["task_id"], state["code"], suite="visible")
    attempt = {"n": len(state["attempts"]) + 1, "code": state["code"], "passed": report["passed"],
               "total": report["total"], "failures": report["failures"], "error": report["error"]}
    distrusted = set(state.get("distrusted") or [])
    active = [c for c in state.get("self_tests") or [] if c["name"] not in distrusted]
    if active and not report["error"]:   # code that cannot load fails self-tests the same way
        own = selftests.run_cases(state["task_id"], state["code"], active)
        report = merge_reports(report, own, len(active))
        attempt.update(failures=report["failures"], self_passed=report["self_passed"], self_total=report["self_total"])
    update = {"test_report": report, "attempts": [attempt]}
    if rank(attempt) >= rank(state.get("best")):   # ties go to the later attempt: it has seen more lessons
        update["best"] = {k: attempt[k] for k in ("n", "code", "passed", "total", "self_passed", "self_total")
                          if k in attempt}
    return update


def merge_reports(visible: dict, own: dict, n_self: int) -> dict:
    """One report for the prompts and the stop rule. all_passed needs BOTH suites; every failure says its source.

    The visible run loaded the code, so an error here comes from the self-test inputs (say, a hang on one of them):
    it is reported as a self-test failure, not as "the code could not be loaded"."""
    failures = ([dict(f, source="visible") for f in visible["failures"]] +
                [dict(f, source="self") for f in own["failures"]])
    if own["error"]:
        failures.append({"name": SELF_CRASH, "call": "(all self-tests)", "source": "self",
                         "message": own["error"].strip()[-MAX_ERROR_CHARS:]})
    return dict(visible, all_passed=visible["all_passed"] and own["all_passed"], failures=failures,
                self_passed=own["passed"], self_total=own["total"] if own["total"] is not None else n_self)


def rank(attempt) -> tuple:
    """How good an attempt is: code that loads beats code that cannot; then more VISIBLE tests passed (ground
    truth); only then more self-tests passed."""
    if not attempt:
        return (-1, 0, 0)                               # no attempt yet: anything beats it
    loaded = 0 if attempt.get("error") else 1
    return (loaded, attempt.get("passed") or 0, attempt.get("self_passed") or 0)


def describe_results(report: dict) -> str:
    """The test report as plain text for a prompt: the load/run error, or one line per failing test."""
    if report.get("error"):
        return "The code could not be loaded or run:\n" + report["error"].strip()[-MAX_ERROR_CHARS:]
    if "self_total" not in report:
        lines = [f"Passed {report.get('passed')} of {report.get('total')} tests. Failures:"]
        lines += [f"- {f['name']}: {f['call']} -> {f['message']}" for f in report.get("failures", [])]
        return "\n".join(lines)
    lines = [f"Visible tests (given with the task, always correct): passed {report['passed']} of {report['total']}.",
             f"Self-tests (written from the spec and double-checked, very likely correct): passed "
             f"{report['self_passed']} of {report['self_total']}.", "Failures:"]
    lines += [f"- [{'visible' if f['source'] == 'visible' else 'self-test'}] {f['name']}: {f['call']} -> {f['message']}"
              for f in report["failures"]]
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
    failing_self = [f["name"] for f in report.get("failures", [])
                    if f.get("source") == "self" and f["name"] != SELF_CRASH]   # a crash or hang is the code's fault
    if failing_self:   # only then: with no self-test failures the prompt is exactly as before
        prompt += ("\n\nSome failures above are [self-test] failures. Self-tests were written by the agent and can "
                   "occasionally be wrong; [visible] tests are always right. For each failing self-test, check its "
                   "expected value against the numbered rules. A self-test is wrong ONLY if a specific rule clearly "
                   "gives a different result than its expected value; if the code is what disagrees with the rules, "
                   "the test is right and the code must change. Do not ask the next attempt to satisfy a test you "
                   "judge wrong.\nAfter the lesson, end with one line:\nDISTRUST: <names of wrong self-tests, "
                   "comma-separated> or DISTRUST: none")
    lesson, names = split_distrust(ask_llm(prompt) or "")
    if not lesson:   # never store an empty lesson: fall back to the raw test results
        lesson = "The previous attempt failed. " + describe_results(report)[:300]
    # Only a currently failing self-test can be distrusted: never a visible test, a passing one, or a made-up name.
    names = [n for n in dict.fromkeys(names) if n in failing_self]
    return {"lessons": [lesson], "llm_calls": 1, "distrusted": names}


def split_distrust(reply: str) -> tuple:
    """Separate the lesson from its final `DISTRUST: a, b` line. Returns (lesson, [names])."""
    lines = reply.strip().splitlines()
    for i in range(len(lines) - 1, -1, -1):
        head, _, rest = lines[i].strip().partition(":")
        if head.strip().upper() == "DISTRUST":
            names = [n.strip(" `'\"") for n in rest.replace(";", ",").split(",")]
            names = [n for n in names if n and n.lower() != "none"]
            return "\n".join(lines[:i] + lines[i + 1:]).strip(), names
    return reply.strip(), []


def nothing_left_to_fix(state: dict) -> bool:
    """True if the code loads, passes every visible test, and every failure left is a distrusted self-test."""
    report, distrusted = state["test_report"], set(state.get("distrusted") or [])
    if report.get("error") or not report.get("total") or report.get("passed") != report.get("total"):
        return False
    return all(f.get("source") == "self" and f["name"] != SELF_CRASH and f["name"] in distrusted
               for f in report.get("failures", []))


def after_reflect(state: State) -> str:
    """Router after reflect: if distrusting removed every remaining failure, the current code already passes."""
    return "done" if nothing_left_to_fix(state) else "generate"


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
    g.add_node("write_tests", write_self_tests)
    g.add_node("generate", generate)
    g.add_node("evaluate", evaluate)
    g.add_node("reflect", reflect)
    g.set_entry_point("write_tests")
    g.add_edge("write_tests", "generate")
    g.add_edge("generate", "evaluate")
    g.add_conditional_edges("evaluate", should_continue, {"reflect": "reflect", "done": END})
    g.add_conditional_edges("reflect", after_reflect, {"generate": "generate", "done": END})
    return g.compile()


def solve(task_id: str) -> dict:
    spec = open(os.path.join(ROOT, "tasks", TASKS[task_id]["folder"], "spec.md")).read()
    start = {"task_id": task_id, "spec": spec, "code": "", "test_report": {}, "lessons": [], "attempts": [], "llm_calls": 0,
             "best": None, "self_tests": [], "self_tests_dropped": [], "distrusted": []}
    # Backstop: write_tests is 1 step, then each attempt is up to 3 (generate, evaluate, reflect). LangGraph's own default limit is
    # ~10,000 steps, so if should_continue ever had a bug the loop would run (and bill) for a very long time.
    # This raises GraphRecursionError just past the planned maximum instead.
    before = dict(USAGE)   # USAGE is a running total for the whole process: the difference is this task's tokens
    final = build_graph().invoke(start, config={"recursion_limit": 3 * MAX_ATTEMPTS + 6})
    final["selftest"] = SELFTEST   # how this run was configured, for the trace
    final["usage"] = {"calls": final["llm_calls"],
                      "prompt_tokens": USAGE["prompt_tokens"] - before["prompt_tokens"],
                      "completion_tokens": USAGE["completion_tokens"] - before["completion_tokens"]}
    return final


def stop_reason(final: dict) -> str:
    """Why the loop ended, mirroring should_continue and after_reflect: passed, max_attempts or call_budget."""
    if final["test_report"].get("all_passed") or nothing_left_to_fix(final):
        return "passed"
    if len(final["attempts"]) >= MAX_ATTEMPTS:
        return "max_attempts"
    return "call_budget"


def solved_visible(final: dict) -> bool:
    """Did the saved (best) code pass every visible test? With self-tests, all_passed alone no longer says so."""
    best = final.get("best") or {}
    return bool(best.get("total")) and best.get("passed") == best.get("total")


def build_trace(task_id: str, final: dict) -> dict:
    """The trace log for one task: every attempt with its test results and the lesson written after it."""
    lessons = final["lessons"]
    # reflect runs once after each failed attempt except the last, so lessons[i] is the lesson about attempts[i].
    attempts = [dict(a, lesson=lessons[i] if i < len(lessons) else None) for i, a in enumerate(final["attempts"])]
    return {"task_id": task_id, "model": MODEL, "max_attempts": MAX_ATTEMPTS,
            "solved_visible": solved_visible(final), "stop_reason": stop_reason(final),
            "selftest": final.get("selftest", SELFTEST),
            "self_tests": final.get("self_tests", []), "self_tests_dropped": final.get("self_tests_dropped", []),
            "distrusted": final.get("distrusted", []),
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
        own = f", self {best['self_passed']}/{best['self_total']}" if "self_total" in best else ""
        print(f"{tid}: {len(final['attempts'])} attempt(s), best #{best['n']} visible {best['passed']}/{best['total']}"
              f"{own}, {trace['stop_reason']}, {u['calls']} calls, {u['prompt_tokens']}+{u['completion_tokens']} tokens"
              + (f" [{len(trace['self_tests'])} self-tests kept, {len(trace['self_tests_dropped'])} dropped]"
                 if SELFTEST else ""))
    json.dump(dict(model=MODEL, tasks=list(ids), **USAGE), open(os.path.join(out, "usage.json"), "w"), indent=2)
    print(f"usage: {USAGE['calls']} calls, {USAGE['prompt_tokens']} prompt + {USAGE['completion_tokens']} "
          f"completion tokens -> {os.path.relpath(out, ROOT)}/usage.json")
