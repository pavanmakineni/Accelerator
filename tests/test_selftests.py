"""Offline tests for starter/selftests.py (PLAN.md Task 11). No LLM calls; real sandbox subprocesses.

    python -m unittest tests.test_selftests -v
"""
import os, sys, unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from harness.runner import run_tests
from starter.selftests import is_safe_expr, run_cases, valid_case

# Hand-written RS-01 solution (test fixture, follows every rule in the spec).
GOOD = '''from decimal import Decimal, ROUND_HALF_UP

def foreign_transaction_fee(amount, card_tier, is_atm, merchant_country):
    if amount <= 0 or merchant_country.upper() == "US":
        return Decimal("0.00")
    if is_atm:
        fee = Decimal("3.00") + amount * Decimal("0.01")
    elif card_tier.lower() == "voyager":
        return Decimal("0.00")
    else:
        fee = amount * Decimal("0.03")
    return fee.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
'''
# Ignores Rule 5 (ATM fee) and lets Voyager skip ATM fees too (Rule 6): always 3%.
ALMOST = '''from decimal import Decimal, ROUND_HALF_UP

def foreign_transaction_fee(amount, card_tier, is_atm, merchant_country):
    if amount <= 0 or merchant_country.upper() == "US" or card_tier.lower() == "voyager":
        return Decimal("0.00")
    return (amount * Decimal("0.03")).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
'''
RAISES_ON_REFUND = '''from decimal import Decimal

def foreign_transaction_fee(amount, card_tier, is_atm, merchant_country):
    if amount < 0:
        raise ValueError("refund")
    return Decimal("0.00")
'''
LOOPS_FOREVER = '''def foreign_transaction_fee(amount, card_tier, is_atm, merchant_country):
    while True:
        pass
'''
BROKEN = "def foreign_transaction_fee(amount, card_tier, is_atm, merchant_country)\n    return 0\n"


def case(name, args, expect):
    return {"name": name, "args": args, "expect": expect}


# Edge cases written by hand from the RS-01 rules (what Task 12's LLM tests will look like).
RS01_CASES = [
    case("self_lowercase_us", 'Decimal("50.00"), "classic", False, "us"', 'Decimal("0.00")'),          # Rule 3
    case("self_refund", 'Decimal("-20.00"), "classic", False, "FR"', 'Decimal("0.00")'),               # Rule 2
    case("self_voyager_purchase", 'Decimal("100.00"), "VOYAGER", False, "FR"', 'Decimal("0.00")'),     # Rule 6
    case("self_voyager_atm", 'Decimal("100.00"), "voyager", True, "FR"', 'Decimal("4.00")'),           # Rules 5+6
    case("self_atm", 'Decimal("200.00"), "classic", True, "MX"', 'Decimal("5.00")'),                   # Rule 5
    case("self_half_up", 'Decimal("0.50"), "classic", False, "FR"', 'Decimal("0.02")'),                # Rule 7
]
REPORT_KEYS = {"task_id", "suite", "passed", "total", "all_passed", "error", "failures"}


class RunCasesTest(unittest.TestCase):

    def test_correct_code_passes_every_case(self):
        r = run_cases("RS-01", GOOD, RS01_CASES)
        self.assertEqual(set(r), REPORT_KEYS | {"skipped"})                     # run_tests shape + skipped
        self.assertEqual((r["suite"], r["passed"], r["total"], r["all_passed"]), ("self", 6, 6, True))
        self.assertEqual((r["error"], r["failures"], r["skipped"]), (None, [], []))

    def test_wrong_code_fails_the_right_cases(self):
        r = run_cases("RS-01", ALMOST, RS01_CASES)
        self.assertEqual((r["passed"], r["total"], r["all_passed"]), (4, 6, False))
        self.assertEqual([f["name"] for f in r["failures"]], ["self_voyager_atm", "self_atm"])
        atm = r["failures"][1]
        self.assertEqual(atm["call"], 'foreign_transaction_fee(Decimal("200.00"), "classic", True, "MX")')
        self.assertEqual(atm["message"], "expected Decimal('5.00'), got Decimal('6.00')")

    def test_strict_comparison_like_the_harness(self):
        # same(): "3.0" is not "3.00", and a float is not a Decimal.
        r = run_cases("RS-01", GOOD, [case("s1", 'Decimal("100.00"), "classic", False, "FR"', 'Decimal("3.0")'),
                                      case("s2", 'Decimal("100.00"), "classic", False, "FR"', "3.0")])
        self.assertEqual(r["passed"], 0)

    def test_expected_exceptions(self):
        cases = [case("self_refund_raises", 'Decimal("-1.00"), "classic", False, "FR"', "RAISES:ValueError")]
        self.assertTrue(run_cases("RS-01", RAISES_ON_REFUND, cases)["all_passed"])
        r = run_cases("RS-01", GOOD, cases)                                         # returns 0.00 instead
        self.assertIn("expected ValueError to be raised", r["failures"][0]["message"])

    def test_infinite_loop_is_a_timeout_error_not_a_crash(self):
        r = run_cases("RS-01", LOOPS_FOREVER, RS01_CASES, timeout=1)
        self.assertEqual((r["passed"], r["total"], r["all_passed"]), (0, None, False))
        self.assertEqual(r["error"], "timed out after 1s")

    def test_code_that_does_not_load(self):
        r = run_cases("RS-01", BROKEN, RS01_CASES)
        self.assertIn("SyntaxError", r["error"])
        self.assertIsNone(r["total"])

    def test_malformed_cases_are_skipped_and_the_rest_still_run(self):
        bad = [case("bad_syntax", 'Decimal("1.00", "classic"', 'Decimal("0.00")'),
               case("bad_expect", 'Decimal("1.00"), "classic", False, "FR"', "Decimal(0.03 *"),
               case("bad_name", 'amount, "classic", False, "FR"', 'Decimal("0.00")'),
               {"name": "missing_expect", "args": 'Decimal("1.00"), "classic", False, "FR"'},
               "not a dict"]
        r = run_cases("RS-01", GOOD, bad + RS01_CASES)
        self.assertEqual((r["passed"], r["total"], r["error"]), (6, 6, None))
        self.assertEqual(r["skipped"], ["bad_syntax", "bad_expect", "bad_name", "missing_expect", "'not a dict'"])

    def test_unsafe_cases_are_never_run(self):
        marker = os.path.join(ROOT, "SHOULD_NOT_EXIST")
        evil = [case("evil_import", f'__import__("os").system("touch {marker}"), "c", False, "FR"', 'Decimal("0")'),
                case("evil_dunder", 'Decimal.__class__, "c", False, "FR"', 'Decimal("0.00")'),
                case("evil_lambda", '(lambda: 1)(), "c", False, "FR"', 'Decimal("0.00")')]
        r = run_cases("RS-01", GOOD, evil)
        self.assertEqual((r["total"], len(r["skipped"])), (0, 3))
        self.assertFalse(os.path.exists(marker))

    def test_no_cases(self):
        r = run_cases("RS-01", GOOD, [])
        self.assertEqual((r["passed"], r["total"], r["all_passed"]), (0, 0, True))   # as run_tests would

    def test_matches_run_tests_on_the_visible_cases(self):
        ns = {}
        exec(open(os.path.join(ROOT, "tasks", "RS-01_foreign_transaction_fee", "tests_visible.py")).read(), ns)
        for code in (GOOD, ALMOST, BROKEN):
            ours, theirs = run_cases("RS-01", code, ns["CASES"]), run_tests("RS-01", code, "visible")
            for key in ("passed", "total", "all_passed", "failures"):
                self.assertEqual(ours[key], theirs[key], (key, code[:40]))
            self.assertEqual(ours["error"] is None, theirs["error"] is None)


class ValidCaseTest(unittest.TestCase):

    def test_accepts_the_values_tasks_use(self):
        for text in ['Decimal("1.00")', '-1', 'True', 'None', '"US"', '[Decimal("1.00"), 2]', '{"a": 1}',
                     'date(2026, 1, 2)', 'datetime(2026, 1, 2, 14, 0, tzinfo=timezone.utc)', 'timedelta(days=3)']:
            self.assertTrue(is_safe_expr(text), text)

    def test_rejects_everything_else(self):
        for text in ['open("x")', 'x', '__import__("os")', 'Decimal.__class__', '(lambda: 1)()', '1 +',
                     '[i for i in range(3)]', 'Decimal("1") + Decimal("2")']:
            self.assertFalse(is_safe_expr(text), text)

    def test_raises_expectation_needs_an_exception_name(self):
        args = 'Decimal("1.00"), "classic", False, "FR"'
        self.assertTrue(valid_case(case("a", args, "RAISES:ValueError")))
        self.assertFalse(valid_case(case("b", args, "RAISES:")))
        self.assertFalse(valid_case(case("c", args, "RAISES:os.system('x')")))
        self.assertFalse(valid_case(case("", args, 'Decimal("0.00")')))              # needs a name


if __name__ == "__main__":
    unittest.main()
