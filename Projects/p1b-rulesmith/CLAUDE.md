# RuleSmith (P1B-RULESMITH)

## Summary
RuleSmith is a Reflexion agent built with LangGraph. For each of 20 plain-English banking rules in `tasks/`
(fees, Reg E deadlines, wire cutoffs, rounding), it writes a Python function, runs the visible tests,
reflects on failures as a short written lesson, and retries with every lesson in the prompt. Success means
beating the one-shot baseline (target: more than 17/20 on the check tests, averaged over 3 runs) with the same small
model (`gpt-4o-mini`). Deliverables are listed in `docs/SUBMISSION.md`, due Sun 13 Dec 2026.

## Current Goal
Implementation plan and progress are tracked in PLAN.md.

Implement the agent reflection challenge described in `PROBLEM_STATEMENT.md` by filling in the TODOs in
`starter/reflexion_graph.py`: lessons in the `generate` prompt, the `reflect` prompt, the `should_continue` stop rule,
a justified `MAX_ATTEMPTS` and a cost guard (count LLM calls/tokens). Stretch goals: self-written tests with a trust
check, best-so-far code, cross-task lessons.

## Rules
- **Never read, grep or print `eval/check/` or `_private/`**, and never put them in agent prompts. Only
  `harness/score.py --suite check` may use them. The agent sees only `spec.md` and `tests_visible.py`.
- Pair mode (learning goal): Claude drafts one PLAN.md task at a time, including the `generate`/`evaluate`/`reflect`
  logic, explains it, and stops; the user reviews and edits before the next task starts.
- Make small, incremental changes. After each change, run the smoke test, then one task (see Commands).
- Don't change the starter's public interfaces unless the challenge requires it: `run_tests()` signature and
  report shape, `TASKS`, `ask_llm`, `extract_code`, `State` keys, node names, output paths in `runs/`.
  Add new keys/helpers rather than renaming existing ones. Don't edit `harness/` or `tasks/`.
- One model for one-shot and Reflexion. Never hand-edit generated files in `runs/`.
- Generated solutions: Python 3.9+, standard library only.

## Commands
Run from the repo root. Dependencies are pinned in `requirements.txt`; no linter; tests use stdlib `unittest`.
```bash
# install
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# OPENAI_API_KEY=... in .env (gitignored), loaded by starter/oneshot.py via python-dotenv; required even at import time

# lint (no linter configured: stdlib syntax check)
python -m compileall -q harness starter tests

# unit tests (offline: fake LLM patched over starter.reflexion_graph.ask_llm; no API calls)
python -m unittest discover tests

# smoke test (graph compiles; no LLM calls)
python -c "from starter.reflexion_graph import build_graph; build_graph(); print('ok')"

# run (each costs API calls)
python starter/oneshot.py [RS-01 ...]          # -> runs/oneshot/RS-xx.py + usage.json (calls/tokens)
python starter/reflexion_graph.py RS-09        # one task, quick check after a change
python starter/reflexion_graph.py              # all 20 -> runs/reflexion/RS-xx.py + traces/RS-xx.json

# test
python harness/runner.py RS-01 runs/reflexion/RS-01.py --suite visible   # one file, full JSON report
python harness/score.py runs/reflexion --suite check                      # all tasks -> score_check.json
python starter/summarize.py      # results table from runs/<approach>_{1,2,3}/ score files + traces (no LLM calls)
```
Each run overwrites its `runs/` folder: copy it (e.g. `runs/reflexion_1/`) before re-running. Average 3 runs.

## Architecture
```
tasks/index.json ──> harness/runner.py: TASKS, run_tests(task_id, code, suite)
                          └─ subprocess: harness/_child.py (loads solution, runs CASES, same() compare)
starter/oneshot.py: ask_llm(prompt), extract_code(text), main(ids) ──> runs/oneshot/
starter/reflexion_graph.py: solve(task_id) ─> build_graph():
    generate ─> evaluate ─> should_continue ─"done"─> END
                                 └─"reflect"─> reflect ─> generate
    ──> runs/reflexion/RS-xx.py + traces/RS-xx.json
harness/score.py: score(folder, suite) ─> run_tests() per task ─> <folder>/score_<suite>.json
starter/selftests.py: run_cases(task_id, code, cases) ─> same sandbox (_child.py) for agent-written CASES
```
- `tasks/<id>_<name>/`: `spec.md` (numbered rules + 3 examples), `stub.py`, `tests_visible.py`.
- `run_tests` returns `{task_id, suite, passed, total, all_passed, error, failures: [{name, call, message}]}`.
- `State`: `code`, `test_report` are replaced each step; `lessons`, `attempts` append via `operator.add`.
- Beginner guide to the graph, state fields, self-tests and trace format: `docs/ARCHITECTURE.md` (local, gitignored).

## Conventions
- **Style:** short modules with a docstring showing usage; compact code; stdlib first. Paths built from
  `ROOT` with `os.path.join`; scripts do `sys.path.insert(0, ROOT)` and take task IDs as CLI args.
- **Naming:** `snake_case` functions, `UPPER_CASE` constants (`MODEL`, `MAX_ATTEMPTS`, `TASKS`), task IDs `RS-NN`.
- **Typing:** type hints on public functions; graph state is a `TypedDict` with `Annotated` reducers. Nodes take
  `state` and return only the keys they change.
- **Error handling:** the harness never raises on bad candidate code. Timeouts, load errors and crashes come back
  in the report's `error` field. Keep that contract and branch on `error`/`failures`, not exceptions.
- **Test cases:** `CASES = [{"name", "args", "expect"}]` as strings; expected exceptions are `"RAISES:ValueError"`.
- **Generated code:** money is `Decimal` built from strings; round with
  `quantize(Decimal("0.01"), ROUND_HALF_UP)`, not `round()`; return exactly 2 decimal places (Decimals are compared
  as strings, types must match exactly); read case-insensitivity rules carefully; NY time via
  `zoneinfo.ZoneInfo("America/New_York")`.
