# RuleSmith report

Reflexion agent in LangGraph that writes Python for 20 plain-English banking rules, tests it, writes a lesson
about each failure and retries with every lesson in the prompt. Model: `gpt-4o-mini` for every approach.
Scores are on the check suite (`eval/check/`), which the agent never sees; each approach was run 3 times.

## 1. The graph

```mermaid
flowchart LR
    S([start]) --> W[write_tests]
    W --> G[generate]
    G --> E[evaluate]
    E -->|all tests pass, 4 attempts, or call budget| D([done])
    E -->|failures| R[reflect]
    R -->|only distrusted self-tests still fail| D
    R --> M[("lessons<br/>(memory)")]
    M --> G
```

| Node / edge | What it does |
|:--|:--|
| `write_tests` | Off by default. With `SELFTEST=1`: the model writes ~6 edge-case tests from the spec, and a second, independent call recomputes their answers; only tests it agrees with are kept (and none if it gets a visible test wrong). |
| `generate` | Attempt 1 is the exact one-shot prompt. From attempt 2: previous code, its test results and **all** lessons so far, numbered. |
| `evaluate` | Runs the visible tests in the harness sandbox (plus trusted self-tests if on), records the attempt and keeps the **best-so-far** code (loads > visible passed > self-tests passed). |
| `should_continue` | Stops when everything passes, after `MAX_ATTEMPTS = 4`, or if another retry would exceed `MAX_CALLS_PER_TASK = 12`; otherwise goes to `reflect`. |
| `reflect` | One call: spec + failed code + test results → one paragraph naming the broken rule and the fix. With self-tests it can also mark self-tests it thinks are wrong (`distrusted`). |
| memory | `lessons` is an append-only list in the graph state, so every later `generate` sees all of them. |

Every LLM call goes through `ask_llm`, which counts calls and tokens (`usage` in each trace and `runs/*/usage.json`).

## 2. Results

| Approach | Check per run | **Check avg (of 20)** | Visible avg | Avg attempts/task | LLM calls/run | Tokens/run |
|:--|:--|:--|:--|:--|:--|:--|
| One-shot | 13 / 13 / 15 | **13.7** | 13.3 | 1.00 | 20 | n/a* |
| **Reflexion** (submitted) | 14 / 16 / 16 | **15.3** | 18.0 | 1.63 | 45 | 51k |
| Reflexion + self-tests | 15 / 17 / 13 | **15.0** | 18.3 | 1.82 | 90 | 128k |

\* The one-shot baseline runs were made before the token counter existed (Task 4); it makes exactly 1 call per task.

- **Reflexion beats one-shot by +1.6 tasks** on average, for 2.3× the calls. It fixed RS-05, RS-11 and RS-16 in
  every run (one-shot failed them in at least 2 of 3 runs), and RS-06 in every run (one-shot: 2 of 3).
- **The gap between visible and check is the main problem:** Reflexion passes 18/20 visible but only 15.3 check.
  Three examples per task are easy to overfit.
- `runs/reflexion/` is **run 1** of the chosen variant (14/20), chosen by rule before the runs, not the best run.
- `MAX_ATTEMPTS = 4`: 40 of 60 task runs passed visible on attempt 1, 50 by 2, 52 by 3, 54 by 4. Attempt 4 still
  added 2; only 6 hit the cap, and the call budget never stopped a run.
- Reproduce: `python starter/summarize.py` rebuilds this table from `runs/*_{1,2,3}/`.

## 3. Five lessons that fixed a task

Each lesson is copied unchanged from a trace. In each case the next attempt passed all visible tests and the final
code passed the check suite.

**1. RS-06** (`runs/reflexion_basic_1/traces/RS-06.json`, attempt 1: 2/3 visible → attempt 2: 3/3, check ✓). Card masking: the lesson names Rule 5 (keep spaces and hyphens in place).

> The code broke Rule 5, which states that spaces and hyphens must stay exactly where they were. The issue arose because the masked card number was constructed without properly managing the index for the original masked_pan list after stripping whitespace, resulting in leading spaces being added to the output. To fix this, ensure the masked digits are inserted into the masked_pan correctly without altering the order or quantity of non-digit characters from the original input.

**2. RS-11** (`runs/reflexion_basic_1/traces/RS-11.json`, attempt 1: could not load → attempt 2: 3/3, check ✓). Wire cutoff: the first attempt could not even load (`pytz`).

> The code broke due to the error "ModuleNotFoundError: No module named 'pytz'" because it relied on an external library to handle time zone conversions, which is not available in the standard library. Instead, use the built-in `datetime.timezone` and `datetime.timedelta` functionality to manually account for New York's UTC offset, handling daylight saving time appropriately within the function. Additionally, consider converting time calculations using fixed offsets (e.g., -5 or -4 hours relative to UTC, depending on the season) to determine the cutoff time without relying on external libraries.

**3. RS-16** (`runs/reflexion_basic_1/traces/RS-16.json`, attempt 2: 2/3 visible → attempt 3: 3/3, check ✓). Payment allocation: the second lesson, after two failed attempts (1/3, then 2/3).

> Rule 2 was broken because the implementation does not correctly allocate payments up to the `min_payment` to the balances in order of the lowest APR first, leading to incorrect allocations. Specifically, after sorting the balances, the allocation calculations should ensure that the total amount allocated does not exceed `min_payment` before proceeding to the next step. To fix this, adjust the logic within the allocation loop to allocate only up to `min_payment` across the sorted balances while ensuring that allocations do not exceed the individual balance limits.

**4. RS-18** (`runs/reflexion_basic_2/traces/RS-18.json`, attempt 3: 2/3 visible → attempt 4: 3/3, check ✓). Indian number grouping: fixed on the last allowed attempt.

> The code broke Rule 3, which specifies the Indian grouping for formatting the whole part of amounts; it incorrectly handled the grouping of digits. Instead of grouping the digits in the Indian format (last three digits followed by groups of two), it reversed the order when creating the grouped string. To fix this, the grouping logic needs to first separate the last three digits and then correctly reverse the order of the preceding groups of two digits before joining them together.

**5. RS-20** (`runs/reflexion_basic_2/traces/RS-20.json`, attempt 1: 1/3 visible → attempt 2: 3/3, check ✓). Interest: `Decimal` mixed with `float`.

> The code broke Rule 3 as it attempted to multiply a `Decimal` type with a `float`, which caused a TypeError. This error occurred because the division `(days / 365)` results in a float instead of a `Decimal`. To fix this, explicitly convert the `days` integer to a `Decimal` before performing the division, ensuring that all arithmetic operations involve `Decimal` types.

## 4. Three tasks it still fails

**RS-09 overdraft fees: fails check in all 9 runs (every approach), while passing visible every time.**
Rule 5 says fees are posted at the end of the day and are subtracted from the balance before the next day. The
submitted code (`runs/reflexion/RS-09.py`) never subtracts fees from `current_balance` at all. All three visible
examples happen on a single day, where that rule makes no difference, so the agent never sees a failure and never
reflects. *Why:* a rule that only matters across days is invisible to single-day tests; Reflexion can only fix
what its tests reveal.

**RS-13 round-up savings: 4 attempts at 2/3, never fixed in basic Reflexion** (trace: `traces/RS-13.json`).
The code computes `amount // 1 + 1`, so a whole-dollar debit of $4.00 saves $1.00, which is exactly what Rule 4
forbids. The failing test shows `expected 1.74, got 2.74`, and the $1.00 difference points straight at Rule 4.
But all three lessons blamed **Rule 3** ("use `abs(amount)` instead of `amount_abs`", "use floor division"), and
the code kept the same line; attempt 4 then crashed on a wrong `quantize` argument. *Why:* the lesson is only as
good as the diagnosis. The model explained a number it didn't check, and lessons stacked on top of a wrong
diagnosis repeat it rather than correct it.

**RS-10 ATM daily limit (New York day): passes visible, fails check in 2 of 3 runs.**
The rule needs the New York calendar day with daylight saving time. The first attempt imports `pytz` (not
installed). The lesson correctly says "use the standard library", and the next attempt passes, but it replaces
`pytz` with a hand-written DST guess (run 1: `is_dst()` from approximate dates; run 3: a fixed UTC-5 offset).
The standard library's `zoneinfo.ZoneInfo("America/New_York")` was never mentioned. *Why:* the visible tests
don't cross a DST boundary, so the guess passes; the lesson removed the error but didn't point to the right tool.

## 5. What did not help

- **Self-written tests with a trust filter (`SELFTEST=1`): 15.0 vs 15.3, for 2× the calls and 2.5× the tokens.**
  The filter is strict: over 60 task runs it kept 145 tests and dropped 143, and in 14 runs it dropped every
  test because the independent recompute got a *visible* test wrong. Only 36 of 60 task runs had any trusted
  test. Where they existed they helped some tasks (RS-12 3/3 vs 2/3, RS-13 2/3 vs 0/3, RS-15 3/3 vs 2/3) and hurt
  others (RS-16 and RS-18 fell from 3/3 to 1/3): extra failing tests kept the loop going, and later attempts
  drifted away from code that was already right. The 13–17 spread across runs means the difference is noise; the
  cost is not.
- **The "distrust" step barely fired, partly because of a parsing bug found while writing this report.** The
  reflect prompt asks for a final `DISTRUST: ...` line. In 25 of 50 lessons the model put it at the end of the
  paragraph instead, and `split_distrust` only recognises a separate line, so those verdicts were ignored (and
  stayed inside the lesson text). Only 1 test was ever distrusted. Not fixed: it would need 3 new runs.
- **Best-so-far code:** a correct guard, but in the 60 basic Reflexion task runs the last attempt was never worse
  than an earlier one, so it changed no output.
- **More attempts would not fix the capped tasks:** RS-13 and RS-18 repeated the same diagnosis for 4 attempts.
  The bottleneck is the quality of the lesson, not the number of retries.

**What I learned about why models fail on business rules:** the model reads the rules but implements the common
case, then explains failures by the nearest rule rather than by the numbers in the test. The bugs that survive
are the rules no visible test exercises (end-of-day postings, DST, whole-dollar edge cases).
