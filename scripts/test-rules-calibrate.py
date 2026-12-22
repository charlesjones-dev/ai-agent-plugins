#!/usr/bin/env python3
"""Check ai-rules' measure_times.py on made-up transcripts and a made-up git repo.

Run from the repository root:

    python3 scripts/test-rules-calibrate.py

Checks that a task's time leaves out waits for the user and for background work, that
edits without a commit carry over to the next commit, that generated files don't count,
that tasks are split into code and docs by size, that --model filters, and that the
output holds no prompt, path or commit message. Standard library and git only.
"""

import datetime
import json
import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SCRIPT = ROOT / "plugins/ai-rules/skills/rules-calibrate/scripts/measure_times.py"
SECRET = "secret-project"
problems = []


def expect(label, got, want):
    if got != want:
        problems.append(f"{label}: expected {want!r}, got {got!r}")


def main():
    with tempfile.TemporaryDirectory() as tmp:
        base = int(time.time()) - 86400
        repo = Path(tmp) / SECRET
        repo.mkdir()
        records = []

        def commit(second, files):
            for name, count in files.items():
                (repo / name).write_text("".join(f"line {i} {second}\n" for i in range(count)), encoding="utf-8")
            stamp = f"@{base + second} +0000"
            env = dict(os.environ, GIT_AUTHOR_DATE=stamp, GIT_COMMITTER_DATE=stamp, GIT_AUTHOR_NAME="t",
                       GIT_COMMITTER_NAME="t", GIT_AUTHOR_EMAIL="t@example.com", GIT_COMMITTER_EMAIL="t@example.com",
                       GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_SYSTEM=os.devnull)
            for args in (["add", "-A"], ["commit", "-q", "-m", f"{SECRET} change"]):
                subprocess.run(["git", "-C", str(repo), *args], check=True, env=env)

        def add(second, kind, content, model="model-a"):
            stamp = datetime.datetime.fromtimestamp(base + second, datetime.timezone.utc).isoformat().replace("+00:00", "Z")
            message = {"content": content}
            if kind == "assistant":
                message["model"] = model
            records.append(json.dumps({"type": kind, "timestamp": stamp, "cwd": str(repo), "message": message}))

        def tool(start, end, name, model="model-a", **given):
            add(start, "assistant", [{"type": "tool_use", "id": f"t{start}", "name": name, "input": given}], model)
            add(end, "user", [{"type": "tool_result", "tool_use_id": f"t{start}", "content": "ok"}])

        subprocess.run(["git", "init", "-q", str(repo)], check=True)
        # Task 1: 4 minutes of work around a 10-minute question and a 20-minute background wait.
        add(0, "user", f"{SECRET} prompt")
        tool(60, 660, "AskUserQuestion")
        tool(700, 710, "Edit", file_path="a.py")
        add(720, "assistant", [{"type": "text", "text": "waiting"}])
        add(1920, "user", "<task-notification>done</task-notification>")
        commit(1985, {"a.py": 30, "package-lock.json": 9000})
        tool(1980, 1990, "Bash", command="git commit -q -m x")
        add(2040, "assistant", [{"type": "text", "text": "done"}])
        # Task 2 edits for 5 minutes without a commit. Task 3 commits it after 1 more minute.
        add(3000, "user", "edit")
        tool(3010, 3300, "Edit", file_path="b.py")
        add(4000, "user", "finish")
        tool(4005, 4010, "Edit", file_path="b.py")
        commit(4050, {"b.py": 300})
        tool(4040, 4060, "Bash", command="git add -A && git commit -q -m x")
        # Task 4: docs, on another model. Task 5 only commits, so it isn't a measure of work.
        add(5000, "user", "docs")
        tool(5010, 5020, "Write", model="model-b", file_path="n.md")
        commit(5110, {"n.md": 40})
        tool(5100, 5120, "Bash", model="model-b", command="git commit -q -m x")
        add(6000, "user", "commit it")
        commit(6005, {"c.py": 10})
        tool(6002, 6010, "Bash", command="git commit -q -m x")

        folder = Path(tmp) / "config" / "projects" / "p"
        folder.mkdir(parents=True)
        (folder / "s.jsonl").write_text("\n".join(records + ["not json", "[]"]) + "\n", encoding="utf-8")

        def run(*args):
            done = subprocess.run([sys.executable, str(SCRIPT), *args], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  env=dict(os.environ, CLAUDE_CONFIG_DIR=str(Path(tmp) / "config")))
            out = done.stdout.decode("utf-8", "replace")
            if SECRET in out or tmp in out:
                problems.append(f"{args}: the output names the project or a path")
            return done.returncode, out

        code, out = run("--json")
        expect("exit code", code, 0)
        result = json.loads(out)
        rows = {r["work"]: (r["tasks"], r["files"], r["high"]) for r in result["table"]}
        expect("tasks and repos", (result["tasks"], result["repos"]), (3, 1))
        expect("models", result["models"], {"model-a": 2, "model-b": 1})
        expect("rows", rows, {"Code, up to 50 lines": (1, 1, 4), "Code, 201-600 lines": (1, 1, 6),
                              "Docs, up to 200 lines": (1, 1, 2)})
        expect("few", [r["few"] for r in result["table"]], [True] * 3)
        expect("--model", json.loads(run("--json", "--model", "model-b")[1])["tasks"], 1)
        code, out = run()
        expect("table output", (code, "| Code, up to 50 lines | 1 (few) |" in out), (0, True))
        expect("no match", run("--model", "none")[0], 1)
    for text in problems:
        print("PROBLEM:", text)
    if not problems:
        print("OK: measure_times.py")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
