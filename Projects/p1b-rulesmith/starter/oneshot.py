"""One-shot baseline: one LLM call per task, no feedback. Writes runs/oneshot/RS-xx.py

    python starter/oneshot.py                # all 20 tasks
    python starter/oneshot.py RS-01 RS-09    # some tasks
    MODEL=gpt-4o-mini python starter/oneshot.py
"""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
from harness.runner import TASKS
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv(os.path.join(ROOT, ".env"))   # OPENAI_API_KEY from .env; an exported variable still wins

MODEL = os.environ.get("MODEL", "gpt-4o-mini")
# reads OPENAI_API_KEY. A normal call takes seconds; the library default (10 min timeout, 2 retries) let one hung
# request stall a whole run for ~30 min, so give up on a request after 60 s (still retried twice).
client = OpenAI(timeout=60, max_retries=2)

# Cost guard: running totals for every successful ask_llm call in this process (one-shot and Reflexion).
USAGE = {"calls": 0, "prompt_tokens": 0, "completion_tokens": 0}


def ask_llm(prompt: str) -> str:
    resp = client.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "system", "content": "You are a careful Python engineer at a bank."},
            {"role": "user", "content": prompt},
        ],
    )
    USAGE["calls"] += 1
    if resp.usage:   # the API may omit usage; still count the call
        USAGE["prompt_tokens"] += resp.usage.prompt_tokens or 0
        USAGE["completion_tokens"] += resp.usage.completion_tokens or 0
    return resp.choices[0].message.content


def extract_code(text: str) -> str:
    blocks = re.findall(r"```(?:python)?\n(.*?)```", text, re.S)
    return blocks[-1] if blocks else text


def main(ids):
    out = os.path.join(ROOT, "runs", "oneshot")
    os.makedirs(out, exist_ok=True)
    for tid in ids:
        spec = open(os.path.join(ROOT, "tasks", TASKS[tid]["folder"], "spec.md")).read()
        prompt = ("Implement this function in Python 3.9 using only the standard library. "
                  "Return one python code block with the full module, imports included.\n\n" + spec)
        code = extract_code(ask_llm(prompt))
        open(os.path.join(out, f"{tid}.py"), "w").write(code)
        print("wrote", tid)
    json.dump(dict(model=MODEL, tasks=list(ids), **USAGE), open(os.path.join(out, "usage.json"), "w"), indent=2)
    print(f"usage: {USAGE['calls']} calls, {USAGE['prompt_tokens']} prompt + "
          f"{USAGE['completion_tokens']} completion tokens -> {os.path.relpath(out, ROOT)}/usage.json")


if __name__ == "__main__":
    main(sys.argv[1:] or sorted(TASKS))
