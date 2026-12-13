# RuleSmith: implementation plan

Week-1 project (due Sun 13 Dec 2026): turn `starter/reflexion_graph.py` into a working Reflexion agent and prove it
beats one-shot. Mentor baselines (gpt-4o-mini, check suite): one-shot 15/20, visible-only Reflexion 15, naive
self-tests 17. To beat 17 (averaged over 3 runs) we need self-written tests with a trust filter.

**Decisions:** `gpt-4o-mini` everywhere · pair mode (Claude drafts one task at a time, user reviews/edits) ·
scope = must-haves + self-tests + best-so-far · code stays in `starter/` (`reflexion_graph.py` + new `selftests.py`).

## Ground rules (every task)
- Never read `eval/check/`; prompts stay generic. Only `harness/score.py` touches it.
- Only add to public interfaces (`run_tests`, `TASKS`, `ask_llm`, `extract_code`, `State` keys, node names,
  `runs/` paths). Don't edit `harness/` or `tasks/`.
- Done means: `python -m compileall -q harness starter tests` and `python -m unittest discover tests` pass, and
  `python starter/reflexion_graph.py RS-01` still runs end to end.
- Offline tests use a **fake LLM**: patch `starter.reflexion_graph.ask_llm` (nodes look it up as a module global)
  and set `OPENAI_API_KEY=test` before import. No API cost, deterministic.

## Tasks

- [x] **Task 1: Environment + smoke check**
  - Done (13 Dec): `.venv` on Python 3.14.4 with pinned `requirements.txt` (+ `python-dotenv`); `starter/oneshot.py` now loads `OPENAI_API_KEY` from `.env`; CLAUDE.md switched to pair mode; compile + smoke test pass.
  - Goal: deps installed, starter imports, graph compiles.
  - Files: none (CLAUDE.md: switch the "user writes nodes" rule to pair mode).
  - Verify: `pip install -r requirements.txt` (python3.12 venv if 3.14 fails); compileall; smoke test
    `python -c "from starter.reflexion_graph import build_graph; build_graph()"`.

- [x] **Task 2: One-shot baseline (no code)**
  - Done (13 Dec): 3 one-shot runs in `runs/oneshot_{1,2,3}/` scored on check 13 / 13 / 15 (avg **13.7/20**) and visible 14 / 12 / 14; `runs/oneshot/` = run 1; RS-09/10/11/16 always fail check (RS-10/11 import `pytz`).
  - Goal: honest baseline numbers before touching the agent.
  - Files: `runs/oneshot/`, `runs/oneshot_{1,2,3}/` (copies + `score_check.json`).
  - Verify: 3 × (`python starter/oneshot.py` → copy → `python harness/score.py runs/oneshot_N --suite check`);
    record the average solved (expect roughly 11–15/20).

- [x] **Task 3: Offline test scaffold**
  - Done (13 Dec): `tests/test_graph.py` runs the graph with a fake LLM (8 offline tests: graph nodes, trace shape, 1 attempt on pass, prompt has spec, failures/syntax error reported); command in CLAUDE.md.
  - Goal: a test that runs the current skeleton graph with a fake LLM, as a safety net for later tasks.
  - Files: new `tests/__init__.py`, `tests/test_graph.py`; CLAUDE.md commands (`python -m unittest discover tests`).
  - Verify: test asserts `solve("RS-01")` returns 1 attempt with the expected trace keys.

- [x] **Task 4: Cost guard part 1: usage counter**
  - Done (13 Dec): `USAGE` dict in `starter/oneshot.py` counts calls + prompt/completion tokens in `ask_llm` (shared by both approaches); one-shot prints totals and writes `runs/oneshot/usage.json`; 4 offline tests in `tests/test_usage.py`.
  - Goal: count calls and tokens for every LLM call.
  - Files: `starter/oneshot.py` (module-level `USAGE` dict, `ask_llm` adds `resp.usage`; signature unchanged);
    new `tests/test_usage.py` (stub `client.chat.completions.create`).
  - Verify: unit test sees calls/tokens increment; real `python starter/oneshot.py RS-01` reports usage.

- [x] **Task 5: Stop rule + call budget**
  - Done (13 Dec): `should_continue` stops on all-pass / `MAX_ATTEMPTS`=4 / `MAX_CALLS_PER_TASK`=12 (new `llm_calls` state key, env-overridable), `recursion_limit` backstop in `solve()`; 7 new tests; real RS-10 ran 4 attempts and repeated `pytz` each time (no memory yet).
  - Goal: `should_continue` returns "done" on all-pass, `len(attempts) >= MAX_ATTEMPTS` (4), or per-task calls
    ≥ `MAX_CALLS_PER_TASK`; else "reflect".
  - Files: `starter/reflexion_graph.py`; `tests/test_graph.py`.
  - Verify: always-wrong fake code → exactly MAX_ATTEMPTS attempts; correct code → 1 attempt; tiny budget → stops early.

- [x] **Task 6: Reflect node**
  - Done (13 Dec): `reflect` prompts with spec + tested code + failures/error (`describe_results`) for a one-paragraph lesson naming the broken rule, under stdlib/signature constraints; counts 1 call; budget check now stops if a retry (2 calls) would exceed it; 6 new tests; real RS-10 lessons name Rule 3 + `pytz` (not used by generate yet).
  - Goal: a 2–4 sentence lesson naming the numbered rule broken and the fix, from spec + code + failures/`error`.
  - Files: `starter/reflexion_graph.py`; tests.
  - Verify: fake LLM captures the prompt (contains spec, code, failure message); lesson appended to `lessons`.
    Manual: `python starter/reflexion_graph.py RS-01` shows a sensible lesson in the trace.

- [x] **Task 7: Generate uses memory**
  - Done (13 Dec): attempt 1 = exact one-shot prompt; attempt 2+ adds previous code, its test results and all lessons numbered (last); 4 new tests; real runs: RS-10 fixed on attempt 2 (pytz lesson), RS-11 fixed on attempt 4 (one lesson per bug), RS-01/RS-09 pass on attempt 1.
  - Goal: attempt 2+ prompt includes all numbered lessons, the previous code and the last failures.
  - Files: `starter/reflexion_graph.py`; tests.
  - Verify: fake LLM captures the attempt-2 prompt (contains lesson 1 and previous code). Manual: run RS-01, RS-09,
    RS-11 and read the traces.

- [x] **Task 8: Traces + per-task usage**
  - Done (13 Dec): `build_trace` pairs each attempt with the lesson written after it and adds model, max_attempts, solved_visible, stop_reason and per-task usage (calls from `llm_calls`, tokens as a `USAGE` delta in `solve()`); run totals in `runs/reflexion/usage.json`; 4 new tests.
  - Goal: each attempt records its lesson; each trace records calls/tokens for the task.
  - Files: `starter/reflexion_graph.py` (`solve` / `__main__`); tests.
  - Verify: trace JSON has `attempts[*].lesson` and `usage.{calls,prompt_tokens,completion_tokens}`.

- [x] **Task 9: Checkpoint: basic Reflexion measured (no code)**
  - Done (13 Dec): 3 full runs in `runs/reflexion_basic_{1,2,3}/` scored on check 14 / 16 / 16 (avg **15.3/20**, vs one-shot 13.7) and visible 18 / 19 / 17; 42–50 calls/run (one-shot 20); `runs/reflexion/` = run 1; fixed RS-05/06/11/16, but 7 tasks pass visible yet fail check (RS-09 always), and RS-08/12 regressed.
  - Goal: must-haves complete and measured.
  - Files: `runs/reflexion_basic_{1,2,3}/`.
  - Verify: 3 full runs scored on check; compare with Task 2. Commit.

- [x] **Task 10: Best-so-far**
  - Done (13 Dec): `best` state key set in `evaluate` via `rank()` (loads > can't load, then visible passed; ties → later attempt); `__main__` writes `best["code"]`, trace has `best_attempt`; 7 new tests; replaying the 60 Task 9 traces changes no output (last attempt was never worse), so it is a guard for the self-test variant.
  - Goal: never end on worse code than an earlier attempt.
  - Files: `starter/reflexion_graph.py` (state key `best`, updated in `evaluate`; `__main__` writes `best["code"]`); tests.
  - Verify: fake sequence (2/3, then 1/3) → output is attempt 1's code.

- [x] **Task 11: Self-test runner**
  - Done (13 Dec): `starter/selftests.py` `run_cases(task_id, code, cases, timeout=10)` writes a temp `cases.py`, runs the unchanged `harness/_child.py` like `run_tests` and returns its report shape (`suite: "self"` + `skipped`); `valid_case()` AST-checks args/expect (sandbox names only, nothing executed) so one bad case can't crash the batch; 13 tests in `tests/test_selftests.py`.
  - Goal: run arbitrary `CASES` against code with the same sandbox and report shape as `run_tests`.
  - Files: new `starter/selftests.py` → `run_cases(task_id, code, cases)` (temp `cases.py`, subprocess
    `harness/_child.py`, `TASKS[id]["func"]`, 10 s timeout); new `tests/test_selftests.py`.
  - Verify: hand-written cases against a hand-written RS-01 fixture → expected pass/fail counts; infinite loop →
    timeout error, not a crash.

- [x] **Task 12: Write tests + trust filter**
  - Done (13 Dec): `write_tests` (1 call: ~6 edge cases as `CASES = [...]`, parsed with `ast.literal_eval`, malformed/unsafe/duplicate dropped) + `trusted(spec, func, cases, visible)` (1 batched `recompute_expected` call that never sees the proposed answers; keeps strict agreements, visible tests as calibration); 13 new tests; real RS-01/RS-09: 8 kept, all correct by hand, 3 dropped (2 of them correct tests).
  - Goal: model proposes ~6 edge-case tests from the spec; keep only those an independent recompute agrees with.
  - Files: `starter/selftests.py` (`write_tests(spec, visible_cases)`, `recompute_expected(spec, args)`,
    `trusted(cases)`); tests.
  - Verify: fake LLM: agreeing expected → kept; disagreeing → dropped; malformed args → dropped.
    Manual: print trusted tests for RS-01 and sanity-check them against the spec.

- [x] **Task 13: Wire self-tests into the graph**
  - Done (13 Dec): entry node `write_tests` (off unless `SELFTEST=1`; on = 2 calls once per task) → `self_tests`/`self_tests_dropped`; `evaluate` adds `run_cases` (skipped if the code can't load), `merge_reports` tags failures by `source` and `all_passed` needs both suites; `rank` = loads, visible, then self; prompts label self-test failures; trace has the self-tests and `selftest`; 10 new tests; real SELFTEST=1 on RS-01/09/12/17: RS-12 retried on a self-test failure and passed, others unchanged (check score not measured yet).
  - Goal: entry `write_tests` → `generate`; `evaluate` runs visible (ground truth) + trusted self-tests with failures
    tagged by `source`; `SELFTEST=0|1` env switch (0 = exactly the Task 9 behaviour).
  - Files: `starter/reflexion_graph.py` (state key `self_tests`); tests.
  - Verify: Task 5–10 tests still pass with `SELFTEST=0`; fake run with `SELFTEST=1` shows self-test failures.

- [x] **Task 14: Distrust wrong self-tests**
  - Done (13 Dec): when self-tests fail, the same reflect call ends with `DISTRUST: names|none` (visible = truth; only if a specific rule contradicts the test); `split_distrust` + only currently failing self-tests (never the crash entry) → `distrusted` (append), skipped by `evaluate`; `after_reflect` ends the loop if only distrusted failures remain (`stop_reason` "passed"); trace has `distrusted`; 7 new tests; real SELFTEST=1 on RS-13/16/18 distrusted nothing (RS-16's failing `self_3` checked correct by hand).
  - Goal: `reflect` treats visible failures as truth; for failing self-tests it decides whether the test contradicts
    the spec and appends those names to `distrusted`, which `evaluate` then skips.
  - Files: `starter/reflexion_graph.py`; tests.
  - Verify: fake reflect flags a test → next evaluate excludes it; manual run on 3 tasks.

- [x] **Task 15: Tune + measure + summarize**
  - Done (13 Dec): `runs/reflexion_selftest_{1,2,3}/` scored on check 15 / 17 / 13 (avg **15.0/20**, below basic 15.3 and the 17 target) at ~2× calls (89.7/run); new `starter/summarize.py` (+4 tests) prints the results table, per-task table and attempt profile; chosen variant = basic Reflexion (higher check avg), so `runs/reflexion/` stays basic run 1 and `SELFTEST` stays 0; `MAX_ATTEMPTS` stays 4 (attempts 2–4 added 14 of 54 visible passes, attempt 4 still added 2); OpenAI client now times out after 60 s (a run had hung ~25 min).
  - Goal: justify `MAX_ATTEMPTS` from data; final numbers.
  - Files: new `starter/summarize.py` (average solved, attempts, calls, tokens from score files + traces);
    `runs/reflexion_selftest_{1,2,3}/`; canonical `runs/reflexion/` = run 1 of the chosen variant (not cherry-picked).
  - Verify: `python starter/summarize.py` prints the results table; self-test average vs 17/20.

- [x] **Task 16: Submission**
  - Done (13 Dec): `README.md` rewritten (setup, one command per approach, scoring, summarize, tests, demo-link placeholder); `submission/REPORT.md` (graph, results, 5 lessons copied verbatim and checked against traces, 3 failing tasks, what did not help, incl. a `DISTRUST:` parsing bug found while writing it); `submission/traces/` = unedited RS-11/RS-16/RS-13 from `runs/reflexion/`; fresh clone + every README command ran end to end; demo video still to record.
  - Goal: all deliverables.
  - Files: `README.md` (setup, one command per approach, demo link), `submission/REPORT.md`, `submission/traces/` (3).
  - Verify: fresh clone + README commands run end to end; `docs/SUBMISSION.md` checklist ticked.
