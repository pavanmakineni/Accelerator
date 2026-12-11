# RuleSmith (P1B-RULESMITH)

Reflexion agent in LangGraph: turns 20 plain-English banking rules (`tasks/`) into Python functions,
tests them, reflects on failures, retries. Must beat a one-shot baseline (target: >17/20 on check tests)
with the same small model. Due Sun 13 Dec 2026. Brief: `PROBLEM_STATEMENT.md`, deliverables: `docs/SUBMISSION.md`.

## Hard rules
- **Never read, open, grep, or print anything in `eval/check/`** (or `_private/`), and never let the agent's
  prompts include them. They are the honest measuring stick. Only `harness/score.py --suite check` may use them.
- The agent may use only `tasks/<folder>/spec.md` and `tests_visible.py`.
- One small model for everything (default `gpt-4o-mini` via `MODEL`), same for one-shot and Reflexion.
- Never hand-edit files in `runs/`: they must be exactly what the agent generated.
- Generated solutions: Python 3.9+, standard library only.
- The user writes the `generate`, `evaluate` and `reflect` node logic themselves (learning goal). Explain,
  review, and suggest; don't fill in those TODOs unless explicitly asked.

## Domain rules (for generated code and prompts)
- Money is always `Decimal`, never float. Construct from strings: `Decimal("0.03")`.
- "Round half up" means `quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)`, not `round()` (banker's rounding).
- Return exactly two decimal places for money: the harness compares `Decimal`s as strings, so `3.0 != 3.00`.
- Types must match exactly (`_child.py:same`): `int` vs `Decimal`, `list` vs `tuple` all fail.
- String comparisons in specs are often case-insensitive (country codes, card tiers): read each numbered rule.
- Time zones: use `zoneinfo.ZoneInfo("America/New_York")` for DST-correct NY time.

## Setup
```bash
python3 -m venv .venv && source .venv/bin/activate
pip install openai langgraph langchain-openai
export OPENAI_API_KEY=...   # not loaded from .env; .env holds only a GitHub token
```
No requirements file or pytest. Run everything from the repo root.

## Commands
```bash
python starter/oneshot.py [RS-01 ...]              # baseline -> runs/oneshot/RS-xx.py
python starter/reflexion_graph.py [RS-09 ...]      # agent -> runs/reflexion/RS-xx.py + traces/RS-xx.json
python harness/score.py runs/<approach> --suite check     # score folder -> score_check.json
python harness/runner.py RS-01 path/to/sol.py --suite visible   # one file, full JSON report
```
Each run overwrites its `runs/` folder: copy it (e.g. `runs/oneshot_1/`) before re-running. Runs cost API
calls (20 for one-shot; up to ~2×MAX_ATTEMPTS per task for Reflexion). Average 3 runs per approach.

## Layout
- `tasks/`: `index.json` (id -> func, folder), per task `spec.md`, `stub.py`, `tests_visible.py` (`CASES` list).
- `harness/runner.py`: `run_tests(task_id, code, suite)` runs code in a sandboxed subprocess (10s timeout),
  returns `{passed, total, all_passed, error, failures:[{name, call, message}]}`. `_child.py` executes cases.
- `harness/score.py`: scores a folder of `RS-xx.py` files.
- `starter/oneshot.py`: `ask_llm`, `extract_code`, baseline `main`.
- `starter/reflexion_graph.py`: `State` (append reducers on `lessons`, `attempts`), nodes
  `generate`/`evaluate`/`reflect`, `should_continue`, `build_graph`, `solve`. TODOs: lessons in prompt,
  reflect prompt, stop rule, `MAX_ATTEMPTS` justification, cost guard (count calls/tokens).

## Deliverables
`runs/oneshot/`, `runs/reflexion/` (+ `score_check.json`), `submission/REPORT.md` (graph diagram, before/after
table, 5 lessons that fixed a task, 3 still failing), `submission/traces/` (3 tasks), 5-min demo video.
