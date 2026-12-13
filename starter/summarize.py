"""RuleSmith: results table for the report, from files the runs already wrote (no LLM calls, no new test runs).

    python starter/summarize.py                 # reads runs/<approach>_{1,2,3}/
    python starter/summarize.py --runs DIR      # another runs folder (the unit tests use a temp one)

For each approach it reads, per run folder: score_check.json / score_visible.json (written by harness/score.py;
only each task's solved flag is used), usage.json (calls and tokens) and traces/ (attempts, stop reasons).
"""
import argparse, json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
APPROACHES = [("one-shot", "oneshot"), ("basic Reflexion", "reflexion_basic"),
              ("Reflexion + self-tests", "reflexion_selftest")]
RUNS = (1, 2, 3)


def read_json(path):
    if not os.path.exists(path):
        return None
    with open(path) as fh:
        return json.load(fh)


def load_run(folder: str) -> dict:
    """One run folder -> solved flags per suite, usage and traces (whatever exists)."""
    run = {"folder": folder, "usage": read_json(os.path.join(folder, "usage.json")), "traces": {}}
    for suite in ("check", "visible"):
        score = read_json(os.path.join(folder, f"score_{suite}.json"))
        run[suite] = None if score is None else {t["task_id"]: bool(t["solved"]) for t in score["tasks"]}
    tdir = os.path.join(folder, "traces")
    if os.path.isdir(tdir):
        for name in sorted(os.listdir(tdir)):
            if name.endswith(".json"):
                trace = read_json(os.path.join(tdir, name))
                run["traces"][trace["task_id"]] = trace
    return run


def load_approach(runs_dir: str, prefix: str) -> list:
    """The scored runs of one approach (runs that were not scored on check are left out)."""
    runs = [load_run(os.path.join(runs_dir, f"{prefix}_{n}")) for n in RUNS]
    return [r for r in runs if r["check"] is not None]


def solved(run: dict, suite: str):
    flags = run.get(suite)
    return None if flags is None else sum(flags.values())


def run_cost(run: dict) -> dict:
    """Calls and tokens for one run. One-shot is 1 call per task even where usage.json predates the counter."""
    if run["usage"]:
        u = run["usage"]
        return {"calls": u["calls"], "tokens": u["prompt_tokens"] + u["completion_tokens"]}
    if not run["traces"] and run["check"]:
        return {"calls": len(run["check"]), "tokens": None}
    return {"calls": None, "tokens": None}


def mean(values):
    values = [v for v in values if v is not None]
    return sum(values) / len(values) if values else None


def summary_row(name: str, runs: list) -> dict:
    attempts = [len(t["attempts"]) for r in runs for t in r["traces"].values()]
    costs = [run_cost(r) for r in runs]
    return {"approach": name, "runs": len(runs),
            "check": [solved(r, "check") for r in runs], "check_avg": mean(solved(r, "check") for r in runs),
            "visible": [solved(r, "visible") for r in runs], "visible_avg": mean(solved(r, "visible") for r in runs),
            "calls_avg": mean(c["calls"] for c in costs), "tokens_avg": mean(c["tokens"] for c in costs),
            "attempts_avg": mean(attempts) if attempts else 1.0}


def attempt_profile(runs: list) -> dict:
    """Evidence for MAX_ATTEMPTS: on which attempt each task run stopped, and why."""
    passed_at, capped, budget, capped_check_ok = {}, 0, 0, 0
    for r in runs:
        for tid, t in r["traces"].items():
            n, why = len(t["attempts"]), t["stop_reason"]
            if why == "passed":
                passed_at[n] = passed_at.get(n, 0) + 1
            elif why == "max_attempts":
                capped += 1
                capped_check_ok += bool(r["check"] and r["check"].get(tid))
            else:
                budget += 1
    total = sum(passed_at.values()) + capped + budget
    return {"task_runs": total, "passed_at": dict(sorted(passed_at.items())), "capped": capped,
            "capped_but_check_solved": capped_check_ok, "call_budget": budget,
            "max_attempts": max((t["max_attempts"] for r in runs for t in r["traces"].values()), default=None)}


def fmt(x, digits=1):
    if x is None:
        return "n/a"
    return f"{x:.{digits}f}" if isinstance(x, float) else str(x)


def render(runs_dir: str) -> str:
    loaded = [(name, load_approach(runs_dir, prefix)) for name, prefix in APPROACHES]
    loaded = [(name, runs) for name, runs in loaded if runs]
    out = ["## Results (check suite = hidden tests; visible = the 3 tests the agent sees)", "",
           "| Approach | Runs | Check per run | Check avg | Visible avg | LLM calls/run | Tokens/run | Attempts/task |",
           "|:--|:--|:--|:--|:--|:--|:--|:--|"]
    for name, runs in loaded:
        row = summary_row(name, runs)
        tokens = "n/a" if row["tokens_avg"] is None else f"{row['tokens_avg'] / 1000:.1f}k"
        out.append(f"| {name} | {row['runs']} | {' / '.join(map(str, row['check']))} | "
                   f"**{fmt(row['check_avg'])}/20** | {fmt(row['visible_avg'])} | {fmt(row['calls_avg'])} | "
                   f"{tokens} | {fmt(row['attempts_avg'], 2)} |")
    task_ids = sorted({tid for _, runs in loaded for r in runs for tid in r["check"]})
    out += ["", "## Check suite per task (✓ = solved in that run)", "",
            "| Task | " + " | ".join(name for name, _ in loaded) + " |", "|:--|" + ":--|" * len(loaded)]
    for tid in task_ids:
        cells = ["".join("✓" if r["check"].get(tid) else "·" for r in runs) for _, runs in loaded]
        out.append(f"| {tid} | " + " | ".join(cells) + " |")
    for name, runs in loaded:
        if not any(r["traces"] for r in runs):
            continue
        p = attempt_profile(runs)
        cumulative, line = 0, []
        for n, count in p["passed_at"].items():
            cumulative += count
            line.append(f"by attempt {n}: {cumulative}")
        out += ["", f"## Attempts ({name}, MAX_ATTEMPTS={p['max_attempts']}, {p['task_runs']} task runs)", "",
                "- Stopped passing " + ", ".join(line) + f" of {p['task_runs']}",
                f"- Hit the attempt cap: {p['capped']} (of which solved on check anyway: "
                f"{p['capped_but_check_solved']}); stopped by the call budget: {p['call_budget']}"]
    return "\n".join(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", default=os.path.join(ROOT, "runs"))
    print(render(ap.parse_args().runs))
