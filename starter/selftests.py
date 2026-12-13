"""RuleSmith: run test cases the agent wrote itself, in the same sandbox as the harness.

    from starter.selftests import run_cases
    cases = [{"name": "self_1", "args": 'Decimal("100.00"), "voyager", True, "FR"', "expect": 'Decimal("4.00")'}]
    report = run_cases("RS-01", code_string, cases)     # same report shape as harness.runner.run_tests

Why not run_tests? It only reads test files from fixed places (tasks/, eval/), and harness/ must not change.
So this writes the cases to a temporary cases.py and runs the unchanged harness/_child.py exactly like run_tests:
separate process, `python -I`, a time limit, the same strict same() comparison.
"""
import ast, json, os, subprocess, sys, tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from harness.runner import TASKS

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
