# RuleSmith architecture (beginner guide)

How the Reflexion agent in `starter/reflexion_graph.py` works. Line numbers refer to that file unless another
file is named (checked on 13 Dec 2026; re-check after code changes).

## 1. The graph

Built in `build_graph()` (lines 215–226): **4 nodes**, **2 routers**, and `END`.

```
            START
              │
              ▼
        ┌────────────┐
        │ write_tests│   (does nothing unless SELFTEST=1)
        └─────┬──────┘
              ▼
        ┌────────────┐◄──────────────────────────┐
        │  generate  │                           │ "generate"
        └─────┬──────┘                           │
              ▼                                  │
        ┌────────────┐   should_continue   ┌─────┴──────┐
        │  evaluate  │ ───── "reflect" ──► │  reflect   │
        └─────┬──────┘                     └─────┬──────┘
              │ "done"                           │ after_reflect: "done"
              ▼                                  ▼
             END ◄───────────────────────────────┘
```

| Line | Edge |
|:--|:--|
| 221 | Entry point: `write_tests` |
| 222 | `write_tests → generate` (always) |
| 223 | `generate → evaluate` (always) |
| 224 | `evaluate →` router `should_continue`: `"reflect"` → `reflect`, `"done"` → `END` |
| 225 | `reflect →` router `after_reflect`: `"generate"` → `generate`, `"done"` → `END` |

A **node** changes the state. A **router** only reads the state and returns the name of the next step.

## 2. Nodes and routers

**`write_tests`** (function `write_self_tests`, lines 57–68)
- Reads: `task_id`, `spec`.
- Does:
  - With `SELFTEST` off (line 62): returns empty lists, makes no LLM call.
  - With it on:
    1. reads the visible tests (`visible_cases`, lines 50–54);
    2. asks the LLM for about 6 edge-case tests (`selftests.write_tests`);
    3. keeps only the trusted ones (`selftests.trusted`; see section 4).
- Writes: `self_tests`, `self_tests_dropped`, `llm_calls` (+1 or +2).
- Why: three visible tests are too few. It runs once per task, before the loop.

**`generate`** (lines 71–87)
- Reads: `spec`, `lessons`, `code`, `test_report`.
- Does:
  - Attempt 1 is exactly the one-shot prompt (lines 74–75), so any gain comes from retries.
  - From attempt 2 (line 76), it adds the previous code, its results (`describe_results`, lines 131–144) and **all lessons, numbered** (lines 79–85).
  - Extracts the code from the reply (line 86).
- Writes: `code`, `llm_calls` +1.
- Why: this is where the memory is used.

**`evaluate`** (lines 90–105)
- Reads: `task_id`, `code`, `attempts`, `self_tests`, `distrusted`, `best`.
- Does:
  1. Runs the **visible** tests in a sandbox (line 92) and records the attempt (lines 93–94).
  2. Runs the self-tests that aren't distrusted (lines 96–100). `merge_reports` (lines 108–119) tags every failure `source: visible|self`, and `all_passed` needs both suites to pass.
  3. **Best-so-far** (lines 102–104): `rank` (lines 122–128) compares, in order: loads > visible passed > self passed.
- Writes: `test_report`, `attempts` (+1), sometimes `best`.
- Why: it **grounds** the loop in real test results, and the saved code is never worse than an earlier attempt.

**Router `should_continue`** (lines 204–212), after `evaluate`: `"done"` if
- all passed (line 206), or
- `MAX_ATTEMPTS` (4) is reached (line 208), or
- another retry (2 calls) would exceed `MAX_CALLS_PER_TASK` (12) (line 210).

Otherwise `"reflect"`.

**`reflect`** (lines 147–175)
- Reads: `spec`, `code`, `test_report`.
- Does:
  1. Prompt (lines 150–159): spec + code + results, asking for one paragraph that names the numbered rule broken, why, and the fix. Constraints: standard library only, same signature.
  2. If self-tests failed (lines 160–169), it also asks the LLM to end with `DISTRUST: names`. `split_distrust` (lines 178–187) separates that line from the lesson.
  3. An empty lesson falls back to the raw results (lines 171–172).
  4. Only currently failing self-tests can be distrusted (line 174).
- Writes: `lessons` (+1), `llm_calls` (+1), `distrusted` (+0 or more).
- Why: it turns "test X failed" into a reusable explanation. That's the memory in Reflexion.

**Router `after_reflect`** (lines 199–201): `"done"` if `nothing_left_to_fix` (lines 190–196), otherwise `"generate"`. `nothing_left_to_fix` needs all of these:
- the code loads;
- every visible test passes;
- every remaining failure is a self-test reflect has distrusted (never the crash entry).

So good code isn't rewritten to satisfy a wrong test. With `SELFTEST=0` it always returns `"generate"`.

## 3. State (`class State`, lines 36–47)

Nodes return small dicts, and LangGraph merges them into the state:
- **Plain field:** the new value **replaces** the old one.
- **`Annotated[list, operator.add]`:** the new list is **appended**. `{"lessons": [x]}` adds one lesson.
- **`Annotated[int, operator.add]`:** values are **summed**. `{"llm_calls": 1}` adds 1.

Without the reducer on `lessons`, each reflect would overwrite the last lesson and the memory would be lost.

| Field | Stores | Written by | Read by | If removed… |
|:--|:--|:--|:--|:--|
| `task_id` | e.g. `"RS-06"` | `solve()` (line 231) | `write_tests`, `evaluate` | The harness doesn't know which tests to run |
| `spec` | Rule text from `spec.md` | `solve()` (line 230) | `write_tests`, `generate`, `reflect` | Nothing to implement or reflect on |
| `code` | **Latest** attempt (replaced) | `generate` | `evaluate`, `reflect`, `generate` | Nothing to test |
| `test_report` | **Latest** results (replaced) | `evaluate` | both routers, `reflect`, `generate` | No stop rule, no grounded lessons |
| `lessons` | **All** lessons (append) | `reflect` | `generate`, trace | No memory: blind retries |
| `attempts` | One record per attempt (append) | `evaluate` | `should_continue`, `evaluate`, trace | No attempt cap, no trace |
| `llm_calls` | Calls for this task (sum) | `write_tests`, `generate`, `reflect` | `should_continue`, usage | No cost guard |
| `best` | Best attempt so far (replaced) | `evaluate` | `evaluate`, `__main__` (line 279) | Saves the **last** attempt, even if worse |
| `self_tests` | Trusted self-tests (set once) | `write_tests` | `evaluate` | Self-test mode does nothing |
| `self_tests_dropped` | Rejected tests + reason | `write_tests` | trace only | Can't audit the trust filter |
| `distrusted` | Self-test names judged wrong (append) | `reflect` | `evaluate`, `after_reflect` | A wrong test keeps pulling good code off course |

## 4. Test suites and self-tests

| Suite | Where | Agent sees it in the loop? | Used for |
|:--|:--|:--|:--|
| `visible` | `tasks/<id>/tests_visible.py` (3 per task) | **Yes** | Grounding every attempt |
| `check` | `eval/check/` | **Never** (only `harness/score.py --suite check`) | Our scoring |
| private | Mentors | Never | Final grade |
| self-tests | Written by the agent (`SELFTEST=1`) | Yes | Extra edge cases |

**Why self-tests:** code can pass all 3 visible tests and still break a rule. Reflexion averages about 18/20 on visible but about 15/20 on check.

**Trust filter** (`starter/selftests.py`):
1. `write_tests` (line 127) writes about 6 cases. Malformed, unsafe or duplicate ones are dropped (`valid_case`, line 47, checks the syntax without running anything).
2. `recompute_expected` (line 158): a **separate call** sees only the inputs, never the proposed answers, and works out each answer from the spec.
3. `trusted` (line 204):
   - **Calibration:** the visible tests go into the same recompute call. One wrong visible answer means **no** self-test is trusted.
   - Otherwise a test is kept only if the two answers match, compared strictly by `agree` (line 189).

**Distrust:** two LLM answers can agree on the same wrong value. So reflect may mark a failing self-test as wrong, but only if a specific numbered rule contradicts it. Visible tests are always treated as right.

**Result:**
- Self-tests scored 15.0 vs 15.3 for basic Reflexion, at about 2× the calls, so `SELFTEST` is **off by default**.
- Distrust rarely took effect: the model often wrote `DISTRUST:` inside its paragraph, and `split_distrust` only reads a separate line.

## 5. Reading a trace (`runs/reflexion/traces/RS-xx.json`)

Built by `build_trace` (lines 260–270).

| Top-level key | Meaning |
|:--|:--|
| `task_id`, `model`, `max_attempts` | Which rule, which model, which attempt cap |
| `solved_visible` | Did the **saved** (best) code pass all visible tests? (line 254) |
| `stop_reason` | `passed` / `max_attempts` / `call_budget` (lines 245–251) |
| `selftest`, `self_tests`, `self_tests_dropped`, `distrusted` | Self-test settings and results (empty when off) |
| `best_attempt` | Which attempt's code was saved to `runs/reflexion/RS-xx.py` |
| `usage` | `calls`, `prompt_tokens`, `completion_tokens` for this task |
| `lessons` | All lessons, in order |
| `attempts` | One record per attempt (below) |

| Attempt key | Meaning |
|:--|:--|
| `n` | Attempt number |
| `code` | Exactly what the model wrote |
| `passed` / `total` | Visible tests passed |
| `failures` | `[{name, call, message}]`: the exact call and "expected X, got Y" |
| `error` | Set if the code couldn't load or crashed (e.g. `ModuleNotFoundError: pytz`) |
| `lesson` | What reflect wrote **about this attempt** (`null` on the last one) |
| `self_passed` / `self_total` | Only when self-tests ran |

**Example: RS-06 (card masking)**
1. Attempt 1 passed 1/3. For `mask_pan("4111 1111 1111 1111")` it expected `'4111 11** **** 1111'` and got `'4111 1*** *111 1111'`.
2. The lesson names Rule 4 and says to count digits separately from spaces and hyphens.
3. Attempt 2 passed 3/3, `stop_reason: "passed"`, `best_attempt: 2`.

**Habit:** read the `message` (expected vs got), then the `lesson`, then check whether the next attempt's `passed` went up. If it didn't, the lesson was probably a wrong diagnosis (see RS-13 in `submission/REPORT.md`).

## 6. Why it beats one-shot (same model)

- **It tests its work:** one-shot writes once. The agent runs the visible tests after every attempt, so it knows when it's wrong.
- **It explains the failure:** reflect turns "expected X, got Y" into a lesson tied to a numbered rule.
- **It remembers:** lessons are appended, and every later prompt sees all of them, plus the previous code and its results.
- **It's safe:** best-so-far code, an attempt cap and a call budget.
- **The comparison is fair:** attempt 1 *is* the one-shot prompt, so the gain comes only from retries. These fix crashes (`pytz`) and rules the visible tests touch.
- **Its limit:** rules no visible test exercises stay broken. Check average: 13.7 → 15.3, but RS-09 passes visible and fails check in every run.
