"""RuleSmith: tests the agent writes itself, a trust filter for them, and a runner in the harness sandbox.

    from starter.selftests import run_cases, trusted, write_tests
    cases = write_tests(spec, visible_cases)               # LLM call 1: ~6 edge cases from the spec
    kept, dropped = trusted(spec, cases, visible_cases)    # LLM call 2: independent recompute; keep agreements
    report = run_cases("RS-01", code_string, kept)         # same report shape as harness.runner.run_tests

`ask` (optional) replaces starter.oneshot.ask_llm for the LLM calls: the graph passes its own, so offline tests
patch one place.

Why not run_tests? It only reads test files from fixed places (tasks/, eval/), and harness/ must not change.
So this writes the cases to a temporary cases.py and runs the unchanged harness/_child.py exactly like run_tests:
separate process, `python -I`, a time limit, the same strict same() comparison.
"""
import ast, json, os, subprocess, sys, tempfile
from datetime import date, datetime, timedelta, timezone
from decimal import Decimal

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from harness.runner import TASKS
from starter.oneshot import ask_llm, extract_code

# The names harness/_child.py puts in scope when it evals `args` and `expect` (its NS dict).
SANDBOX_NAMES = {"Decimal", "date", "datetime", "timezone", "timedelta"}
# Expression parts a test case needs: values, containers, calls like Decimal("1.00"), timezone.utc, -1, True.
ALLOWED_NODES = (ast.Expression, ast.Constant, ast.Tuple, ast.List, ast.Dict, ast.Call, ast.keyword, ast.Name,
                 ast.Load, ast.Attribute, ast.UnaryOp, ast.USub, ast.UAdd)


def is_safe_expr(text: str) -> bool:
    """True if `text` parses as a plain test value that only uses the sandbox's names. Nothing is run."""
    try:
        tree = ast.parse(text, mode="eval")
    except SyntaxError:
        return False
    for node in ast.walk(tree):
        if not isinstance(node, ALLOWED_NODES):
            return False
        if isinstance(node, ast.Name) and node.id not in SANDBOX_NAMES:
            return False
        if isinstance(node, ast.Attribute) and node.attr.startswith("_"):
            return False                                    # blocks things like Decimal.__class__
    return True


def valid_case(case) -> bool:
    """A case _child.py can run without crashing the whole batch: string name/args/expect that parse safely.

    _child.py evals `args` outside its try block, so one malformed case would lose every result in the run.
    `expect` is either "RAISES:<ExceptionName>" or a value expression.
    """
    if not isinstance(case, dict) or not all(isinstance(case.get(k), str) for k in ("name", "args", "expect")):
        return False
    if not case["name"].strip() or not is_safe_expr("(" + case["args"] + ",)"):
        return False
    expect = case["expect"]
    if expect.startswith("RAISES:"):
        return expect[7:].isidentifier()
    return is_safe_expr(expect)


def run_cases(task_id: str, code: str, cases: list, timeout: int = 10) -> dict:
    """Run `cases` against `code`. Returns run_tests' report shape (suite "self") plus `skipped`: names of
    cases left out because they were malformed or unsafe."""
    func = TASKS[task_id]["func"]
    good = [{k: c[k] for k in ("name", "args", "expect")} for c in cases if valid_case(c)]
    skipped = [c.get("name") if isinstance(c, dict) else repr(c) for c in cases if not valid_case(c)]

    def report(**kw):
        return dict(task_id=task_id, suite="self", skipped=skipped, **kw)

    with tempfile.TemporaryDirectory() as tmp:
        sol, cases_file = os.path.join(tmp, "solution.py"), os.path.join(tmp, "cases.py")
        with open(sol, "w") as fh:
            fh.write(code)
        with open(cases_file, "w") as fh:
            fh.write("CASES = " + repr(good) + "\n")     # repr of plain strings: a safe Python literal
        cmd = [sys.executable, "-I", os.path.join(ROOT, "harness", "_child.py"), sol, cases_file, func]
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout, cwd=tmp)
        except subprocess.TimeoutExpired:
            return report(passed=0, total=None, all_passed=False, error=f"timed out after {timeout}s", failures=[])
    # From here on: the same parsing as harness/runner.py run_tests.
    try:
        out = json.loads(p.stdout.strip().splitlines()[-1])
    except Exception:
        return report(passed=0, total=None, all_passed=False, error=(p.stderr or p.stdout)[-2000:], failures=[])
    if out["load_error"]:
        return report(passed=0, total=None, all_passed=False, error=out["load_error"], failures=[])
    res = out["results"]
    passed = sum(r["ok"] for r in res)
    return report(passed=passed, total=len(res), all_passed=passed == len(res), error=None,
                  failures=[{k: r.get(k) for k in ("name", "call", "message")} for r in res if not r["ok"]])


# ---------------------------------------------------------------------------------------------------------------
# Task 12: the model writes edge-case tests; a second, independent opinion decides which ones to trust.

N_SELF_TESTS = 6
WRITE_HEADER = "You are writing extra unit tests for a bank business rule implemented in Python."
RECOMPUTE_HEADER = "You are checking by hand what a bank business rule returns for some inputs."
NS = {"Decimal": Decimal, "date": date, "datetime": datetime, "timezone": timezone, "timedelta": timedelta}


def parse_list(text: str, name: str):
    """Read `NAME = [...]` from the model's reply (last python block). Values only: ast.literal_eval runs no code."""
    code = extract_code(text or "")
    try:
        tree = ast.parse(code)
    except SyntaxError:
        return None
    for node in reversed(tree.body):
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            try:
                value = ast.literal_eval(node.value)
            except ValueError:
                return None
            return value if isinstance(value, list) else None
    return None


def format_cases(cases) -> str:
    return "\n".join(f"    {{'name': {c['name']!r}, 'args': {c['args']!r}, 'expect': {c['expect']!r}}}," for c in cases)


def write_tests(spec: str, visible_cases: list, n: int = N_SELF_TESTS, ask=None) -> list:
    """LLM call 1: propose about `n` new edge-case tests. Returns well-formed cases named self_1, self_2, ...

    Each case also keeps the `rule` it targets (run_cases ignores extra keys). Cases that are malformed, unsafe
    or that repeat a visible test's arguments are dropped here."""
    prompt = (f"{WRITE_HEADER}\n\n## Rule specification\n{spec}\n\n"
              f"## Existing visible tests (the exact format to copy)\n```python\nCASES = [\n{format_cases(visible_cases)}\n]\n```\n\n"
              f"Write {n} NEW test cases for edge cases the visible tests do not cover: each numbered rule, "
              "boundaries (exactly at a limit, just above, just below), zero and negative values, case-insensitive "
              "text, rounding of halves, and inputs that must raise an exception if the rules say so.\n"
              "- `args` is the argument list exactly as in a Python call, using only literals and Decimal, date, "
              "datetime, timezone, timedelta. Money is always Decimal(\"...\") built from a string.\n"
              "- `expect` is the exact return value written as a plain literal (no arithmetic), with the exact type "
              "and number of decimal places, or \"RAISES:ExceptionName\".\n"
              "- Add a `rule` key naming the rule tested, for example \"Rule 4\".\n"
              "Work out each expected value carefully from the rules. Reply with one python code block: CASES = [...]")
    proposed = parse_list((ask or ask_llm)(prompt), "CASES") or []
    seen = {c["args"].replace(" ", "") for c in visible_cases}
    cases = []
    for c in proposed:
        if not isinstance(c, dict) or not valid_case(dict(c, name="self")):
            continue                                          # malformed or unsafe (the model's name is replaced)
        key = c["args"].replace(" ", "")
        if key in seen:
            continue                                          # repeats a visible test (or an earlier case)
        seen.add(key)
        cases.append({"name": f"self_{len(cases) + 1}", "args": c["args"], "expect": c["expect"],
                      "rule": str(c.get("rule", ""))})
    return cases[:n]


def recompute_expected(spec: str, func: str, args_list: list, ask=None) -> list:
    """LLM call 2: an independent answer for each argument list, from the spec alone.

    It never sees the proposed expected values, so a test writer's mistake is not simply copied. Returns one
    expect-string per args (or None where the reply could not be used)."""
    calls = "\n".join(f"{i}. {func}({a})" for i, a in enumerate(args_list, 1))
    prompt = (f"{RECOMPUTE_HEADER}\n\n## Rule specification\n{spec}\n\n## Calls\n{calls}\n\n"
              "For each call, apply the numbered rules step by step and work out the exact return value. "
              "Show your working briefly, then finish with one python code block:\n"
              "ANSWERS = [\"...\", ...]\n"
              f"with exactly {len(args_list)} strings in the same order. Each string is the return value as a "
              "Python literal with the exact type and decimal places (for example \"Decimal('12.34')\", \"True\", "
              "\"date(2026, 1, 5)\") or \"RAISES:ExceptionName\".")
    answers = parse_list((ask or ask_llm)(prompt), "ANSWERS") or []
    answers = [a if isinstance(a, str) else None for a in answers]
    return answers if len(answers) == len(args_list) else [None] * len(args_list)


def same(got, exp) -> bool:
    """harness/_child.py's strict comparison: exact types, Decimals compared as strings ("4.0" != "4.00")."""
    if type(got) is not type(exp):
        return False
    if isinstance(exp, Decimal):
        return str(got) == str(exp)
    if isinstance(exp, dict):
        return got.keys() == exp.keys() and all(same(got[k], exp[k]) for k in exp)
    if isinstance(exp, list):
        return len(got) == len(exp) and all(same(a, b) for a, b in zip(got, exp))
    return got == exp


def agree(a, b) -> bool:
    """Do two expect-strings mean the same result? 'Decimal("4.00")' and "Decimal('4.00')" do."""
    if not isinstance(a, str) or not isinstance(b, str):
        return False
    if a.startswith("RAISES:") or b.startswith("RAISES:"):
        return a.strip() == b.strip()
    if not (is_safe_expr(a) and is_safe_expr(b)):
        return False
    # Safe to evaluate: is_safe_expr allows only literals and calls to the NS constructors, and no builtins.
    try:
        return same(eval(a, {"__builtins__": {}}, dict(NS)), eval(b, {"__builtins__": {}}, dict(NS)))
    except Exception:
        return False


def trusted(spec: str, func: str, cases: list, visible_cases: list, ask=None) -> tuple:
    """Keep the self-tests whose expected value an independent recompute agrees with.

    The visible tests go into the same recompute call as a calibration check: if the recompute gets one of them
    wrong, it is not reliable for this task and no self-test is trusted. Returns (kept, dropped); each dropped
    case carries a `reason`."""
    if not cases:
        return [], []
    answers = recompute_expected(spec, func, [c["args"] for c in visible_cases] + [c["args"] for c in cases], ask)
    calibration, answers = answers[:len(visible_cases)], answers[len(visible_cases):]
    if not all(agree(v["expect"], a) for v, a in zip(visible_cases, calibration)):
        return [], [dict(c, reason="recompute got a visible test wrong") for c in cases]
    kept, dropped = [], []
    for c, a in zip(cases, answers):
        if agree(c["expect"], a):
            kept.append(c)
        else:
            dropped.append(dict(c, reason=f"recompute says {a!r}"))
    return kept, dropped
