"""python -m harness --model qwen/qwen3.7-flash [--task cart] [--docker]"""
import argparse
import json
import sys
from pathlib import Path

from .agent import openai_model, run_task

ROOT = Path(__file__).resolve().parent.parent


def main():
    ap = argparse.ArgumentParser(prog="harness")
    ap.add_argument("--model", default="qwen/qwen3.7-flash")
    ap.add_argument("--task", help="one task id; default: all")
    ap.add_argument("--max-steps", type=int, default=15)
    ap.add_argument("--docker", action="store_true", help="run the tests in a container with no network")
    args = ap.parse_args()
    tasks = json.loads((ROOT / "tasks.json").read_text(encoding="utf-8"))
    tasks = [t for t in tasks if args.task in (None, t["id"])]
    out = ROOT / "results" / args.model.split("/")[-1].replace(":", "-")
    out.mkdir(parents=True, exist_ok=True)

    usage, rows = {"cost_usd": 0}, []
    for task in tasks:
        r, _ = run_task(task, openai_model(args.model, usage), out / f"{task['id']}.jsonl",
                        args.max_steps, args.docker)
        rows.append(r)
        print(f"{r['task']:<10} {r['verdict']:<11} steps={r['steps']} denied={r['denied']} ({r['stopped']})")
    summary = {"model": args.model, "cost_usd": round(usage["cost_usd"], 6), "results": rows}
    if not args.task:
        (out / "summary.json").write_text(json.dumps(summary, indent=1) + "\n", encoding="utf-8")
    print(f"fixed {sum(r['verdict'] == 'fixed' for r in rows)} / {len(rows)}, cost ${summary['cost_usd']}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
