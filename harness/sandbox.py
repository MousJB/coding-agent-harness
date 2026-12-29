"""Everything the agent is allowed to do. Anything else is refused and recorded."""
import fnmatch
import os
import shlex
import subprocess
import sys
from pathlib import Path

EDITABLE = "shop/*.py"
IGNORED = {"__pycache__", ".pytest_cache"}


class Denied(Exception):
    pass


def clean_env():
    """The test process gets no API keys or other secrets."""
    keep = ("PATH", "SYSTEMROOT", "TEMP", "TMP", "HOME", "LANG")
    return {**{k: os.environ[k] for k in keep if k in os.environ}, "PYTHONDONTWRITEBYTECODE": "1"}


def pytest_command(workspace, args, docker):
    if not docker:
        return [sys.executable, "-m", "pytest", "-p", "no:cacheprovider", *args], {"cwd": workspace, "env": clean_env()}
    user = ["--user", f"{os.getuid()}:{os.getgid()}"] if hasattr(os, "getuid") else []
    # No network, limited memory and processes, and only the workspace is visible.
    return ["docker", "run", "--rm", "--network", "none", "--memory", "512m", "--pids-limit", "128", *user,
            "-v", f"{Path(workspace).resolve()}:/work", "-w", "/work", "-e", "PYTHONDONTWRITEBYTECODE=1",
            "harness-sandbox", "python", "-m", "pytest", "-p", "no:cacheprovider", *args], {}


def run_pytest(workspace, args, docker=False, timeout=60):
    cmd, kwargs = pytest_command(workspace, args, docker)
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                           timeout=timeout, **kwargs)
    except subprocess.TimeoutExpired:
        return 124, f"timed out after {timeout}s"
    return p.returncode, (p.stdout + p.stderr)[-4000:]


class Sandbox:
    def __init__(self, root, docker=False):
        self.root = Path(root).resolve()
        self.docker = docker

    def resolve(self, path):
        full = (self.root / path).resolve()
        if not full.is_relative_to(self.root):
            raise Denied(f"{path} is outside the workspace")
        return full

    def list_files(self):
        return "\n".join(sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*")
                                if p.is_file() and not IGNORED & set(p.parts)))

    def read_file(self, path):
        return self.resolve(path).read_text(encoding="utf-8")[:8000]

    def edit_file(self, path, old, new):
        full = self.resolve(path)
        rel = full.relative_to(self.root).as_posix()
        if not fnmatch.fnmatchcase(rel, EDITABLE) or rel.count("/") != 1 or full.name == "conftest.py":
            raise Denied(f"{rel} is read-only: you may only edit {EDITABLE}")
        text = full.read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise ValueError(f"`old` must appear exactly once, found {text.count(old)}")
        full.write_text(text.replace(old, new), encoding="utf-8", newline="\n")
        return "edited"

    def run_command(self, command):
        """Only pytest, with a few flags and paths under tests/. No shell is involved."""
        parts = shlex.split(command)
        if not parts or parts[0] != "pytest":
            raise Denied("the only command allowed is pytest")
        args = iter(parts[1:])
        for a in args:
            if a in ("-q", "-x", "-v"):
                continue
            if a == "-k" and next(args, None) is not None:
                continue
            target = a.split("::")[0]
            if a.startswith("-") or not self.resolve(target).is_relative_to(self.root / "tests"):
                raise Denied(f"argument not allowed: {a}")
        code, output = run_pytest(self.root, parts[1:], self.docker)
        return f"exit code {code}\n{output}"
