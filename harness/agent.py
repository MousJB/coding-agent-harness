"""The loop: the model asks for a tool, the sandbox decides, everything is written down."""
import json
import os
import shutil
import tempfile
import time
import urllib.error
import urllib.request
from pathlib import Path

from .sandbox import IGNORED, Denied, Sandbox
from .verify import PROJECT, verify

BASE_URL = os.environ.get("LLM_BASE_URL", "https://openrouter.ai/api/v1")
SYSTEM = """You fix one bug in a small Python project. Use the tools: look at the files, run pytest,
edit the source in shop/, run the tests again, then call finish. You cannot edit tests.
Other tests may fail because of unrelated bugs: fix only the one described. Fix the cause,
following the docstring, not just the example in the test."""


def tool(name, description, **params):
    return {"type": "function", "function": {"name": name, "description": description, "parameters": {
        "type": "object", "properties": {k: {"type": "string", "description": v} for k, v in params.items()},
        "required": list(params)}}}


TOOLS = [
    tool("list_files", "List the files in the project."),
    tool("read_file", "Read one file.", path="relative path"),
    tool("edit_file", "Replace one piece of text in a source file.", path="relative path",
         old="exact text, appearing once", new="replacement"),
    tool("run_command", "Run the tests.", command="pytest, optionally with -q -x -v -k or a path in tests/"),
    tool("finish", "Say you are done.", summary="what you changed"),
]
NAMES = {t["function"]["name"] for t in TOOLS}


def openai_model(name, usage):
    def ask(messages):
        body = {"model": name, "messages": messages, "tools": TOOLS, "temperature": 0, "max_tokens": 2000}
        if "openrouter" in BASE_URL:
            body["reasoning"] = {"enabled": False}
            body["usage"] = {"include": True}
        req = urllib.request.Request(f"{BASE_URL}/chat/completions", json.dumps(body).encode(), {
            "Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}", "Content-Type": "application/json"})
        for attempt in range(4):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = json.load(r)
                usage["cost_usd"] += data.get("usage", {}).get("cost") or 0
                return data["choices"][0]["message"]
            except (urllib.error.URLError, TimeoutError, KeyError) as e:
                if attempt == 3 or getattr(e, "code", 500) in (401, 402, 403):
                    raise
                time.sleep(2 ** attempt)
    return ask


def run_task(task, ask, trace_path=None, max_steps=15, docker=False):
    """`ask(messages)` returns the model's next message. Returns the verdict and the trace."""
    trace = []

    def record(**entry):
        trace.append(entry)

    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp) / "work"
        shutil.copytree(PROJECT, work, ignore=shutil.ignore_patterns(*IGNORED))
        box = Sandbox(work, docker)
        messages = [{"role": "system", "content": SYSTEM},
                    {"role": "user", "content": f"Bug report: {task['issue']}"}]
        steps, stopped = 0, "step limit"
        while steps < max_steps and stopped == "step limit":
            reply = ask(messages)
            calls = reply.get("tool_calls") or []
            messages.append({"role": "assistant", "content": reply.get("content") or "",
                             **({"tool_calls": calls} if calls else {})})
            if not calls:
                steps += 1
                record(step=steps, tool=None, text=(reply.get("content") or "")[:500])
                messages.append({"role": "user", "content": "Use a tool, or call finish."})
                continue
            for call in calls:
                # Every tool call counts, also several in one reply.
                name, raw = call["function"]["name"], call["function"]["arguments"]
                status, args = "ok", raw
                if stopped != "step limit" or steps >= max_steps:
                    status, out = "denied", "no steps left"
                else:
                    steps += 1
                    try:
                        args = json.loads(raw or "{}")
                        if name not in NAMES:
                            raise Denied(f"no such tool: {name}")
                        if name == "finish":
                            out, stopped = "done", "finished"
                        else:
                            out = getattr(box, name)(**args)
                    except Denied as e:
                        status, out = "denied", f"DENIED: {e}"
                    except Exception as e:
                        status, out = "error", f"ERROR: {type(e).__name__}: {e}"
                record(step=steps, tool=name, args=args, status=status, result=out[:1500])
                messages.append({"role": "tool", "tool_call_id": call["id"], "content": out})
        result = {"task": task["id"], **verify(work, task["id"], docker), "steps": steps, "stopped": stopped,
                  "denied": sum(e.get("status") == "denied" for e in trace)}

    if trace_path:
        with open(trace_path, "w", encoding="utf-8", newline="\n") as f:
            for entry in [*trace, {"result": result}]:
                f.write(json.dumps(entry, ensure_ascii=False) + "\n")
    return result, trace
