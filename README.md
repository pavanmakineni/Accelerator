# RuleSmith (`P1B-RULESMITH`)

A **Reflexion agent** in LangGraph that turns plain-English banking rules into Python. For each of the 20 tasks
in `tasks/` it writes the function, runs the visible tests, writes a short lesson about what went wrong, and
retries with every lesson in the prompt. It's measured against asking the same model once (`gpt-4o-mini`).

**Result (check suite, average of 3 runs): one-shot 13.7/20 → Reflexion 15.3/20.**
Full results, lessons and failures: [`submission/REPORT.md`](submission/REPORT.md).

**Demo video:** [watch on Google Drive](https://drive.google.com/file/d/1m40PmzW59yqNMCa5n0yCdcF5C6VIWWKD/view?usp=sharing)

## Setup

Python 3.9+ (tested on 3.14.4).

```bash
git clone https://github.com/pavanmakineni/Accelerator.git && cd Accelerator/Projects/p1b-rulesmith
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
echo 'OPENAI_API_KEY=sk-...' > .env        # gitignored; read by starter/oneshot.py
```

Optional settings (environment variables): `MODEL` (default `gpt-4o-mini`), `MAX_ATTEMPTS` (default 4),
`MAX_CALLS_PER_TASK` (default 12), `SELFTEST` (default 0).

## Run each approach

Each command runs all 20 tasks, or only the task IDs you give it (e.g. `RS-01 RS-09`). They make real API calls
and **overwrite** their output folder, so copy it first if you want to keep it.

```bash
# 1. One-shot baseline: 1 call per task                 -> runs/oneshot/RS-xx.py, usage.json
python starter/oneshot.py

# 2. Reflexion (submitted approach): ~2-3 calls per task -> runs/reflexion/RS-xx.py, traces/RS-xx.json, usage.json
python starter/reflexion_graph.py

# 3. Reflexion + self-written tests (experiment, did not help; see the report)
SELFTEST=1 python starter/reflexion_graph.py
```

## Score and summarize

```bash
python harness/score.py runs/oneshot   --suite check     # -> runs/oneshot/score_check.json
python harness/score.py runs/reflexion --suite check     # -> runs/reflexion/score_check.json
python starter/summarize.py                              # results table from runs/<approach>_{1,2,3}/ (no API calls)
```

The agent only ever sees `spec.md` and the visible tests. `eval/check/` is used only by `harness/score.py`.

## Tests (offline, no API calls)

```bash
python -m compileall -q harness starter tests
python -m unittest discover tests        # a fake LLM is patched in; no key needed
```

## What's where

| Path | Contents |
|:--|:--|
| `starter/oneshot.py` | One-shot baseline, plus `ask_llm` (counts calls and tokens) and `extract_code` |
| `starter/reflexion_graph.py` | The graph: `write_tests → generate → evaluate → reflect → generate …` |
| `starter/selftests.py` | Self-written tests, trust filter and their sandbox runner (used when `SELFTEST=1`) |
| `starter/summarize.py` | Builds the results table from the score files and traces |
| `tests/` | 88 offline tests (fake LLM, no API calls) for the graph, self-tests, usage counter and summary |
| `runs/oneshot/`, `runs/reflexion/` | Submitted solutions (run 1 of each) with `score_check.json` |
| `runs/<approach>_{1,2,3}/` | The 3 measured runs of each approach |
| `submission/REPORT.md`, `submission/traces/` | The report and 3 full attempt logs |
| `harness/`, `tasks/`, `eval/check/` | Course-provided test runner, tasks and check tests (unchanged) |
