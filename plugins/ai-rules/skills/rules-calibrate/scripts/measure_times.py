#!/usr/bin/env python3
"""Measure how long Claude Code takes, from this machine's transcripts and git history.

Standard library only. Python 3.8 or later. Reads local files and runs `git log`. Sends
nothing, changes nothing, and prints only totals: no prompts, paths, repo names or messages.

    python3 measure_times.py [--days 60] [--model TEXT] [--repos FOLDER ...] [--json]

A task runs from a typed prompt to the next one. Automatic wake-ups from background work
belong to the task that started it. Its time leaves out the waits between a reply and a
wake-up, and the time a question or a plan waited for the user. Time spent on edits without
a commit carries over to the session's next task that commits. The size of a task is the
added plus removed lines of its commits, without lockfiles and generated files.
"""

import argparse
import collections
import datetime
import json
import math
import os
import re
import statistics
import subprocess
import sys
import time
from pathlib import Path

SIZES = [(50, "Code, up to 50 lines"), (200, "Code, 51-200 lines"), (600, "Code, 201-600 lines"),
         (1500, "Code, 601-1,500 lines"), (4000, "Code, 1,501-4,000 lines"), (None, "Code, over 4,000 lines")]
DOC_SIZES = [(200, "Docs, up to 200 lines"), (None, "Docs, over 200 lines")]
DOCS = {".md", ".mdx", ".txt", ".rst", ".adoc"}
GENERATED = re.compile(
    r"(^|/)(package-lock\.json|pnpm-lock\.yaml|npm-shrinkwrap\.json|go\.sum|[^/]*\.lock|[^/]*\.lockb)$"
    r"|\.snap$|\.min\.(js|css)$|\.pbxproj$|\.svg$|\.csv$|(^|/)(dist|generated|vendor|node_modules)/", re.I)
COMMIT = re.compile(r"\bgit\b[^|;&\n]*\bcommit\b")
EDIT_COMMAND = re.compile(r"\bsed\s+-i|<<|write_text|--write\b|--fix\b|\bapply\b")
WAITS = {"AskUserQuestion", "ExitPlanMode"}
SHELLS = {"Bash", "PowerShell"}
FEW = 20


def when(stamp):
    return datetime.datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()


def text_of(content):
    if isinstance(content, str):
        return content
    return "\n".join(b.get("text") or "" for b in content or [] if isinstance(b, dict))


def read_session(path):
    """Return the tasks of one transcript, oldest first."""
    tasks, task, pending, last = [], None, {}, 0.0
    with open(path, encoding="utf-8", errors="replace") as handle:
        for line in handle:
            try:
                record = json.loads(line)
                if record.get("isSidechain") or record.get("type") not in ("user", "assistant"):
                    continue
                now = when(record["timestamp"])
            except (ValueError, KeyError, AttributeError, TypeError):
                continue
            message = record.get("message") or {}
            content = message.get("content")
            blocks = [b for b in content if isinstance(b, dict)] if isinstance(content, list) else []
            results = [b for b in blocks if b.get("type") == "tool_result"]
            if record["type"] == "user" and not results and not record.get("isMeta"):
                if task and text_of(content).lstrip().startswith("<task-notification>"):
                    last = now
                    continue
                task = {"start": now, "seconds": 0.0, "edits": False, "calls": [], "cwd": set(),
                        "models": collections.Counter()}
                tasks.append(task)
                pending, last = {}, now
            if task is None:
                continue
            if record.get("cwd"):
                task["cwd"].add(record["cwd"])
            task["seconds"] += max(0.0, now - last)
            last = max(last, now)
            for block in results:
                name, began, command = pending.pop(block.get("tool_use_id"), (None, now, ""))
                if name in WAITS:
                    task["seconds"] -= now - began
                elif name in SHELLS and COMMIT.search(command):
                    task["calls"].append((began, now))
            if record["type"] == "assistant":
                model = message.get("model")
                if model and model != "<synthetic>":
                    task["models"][model] += 1
                for block in blocks:
                    if block.get("type") != "tool_use":
                        continue
                    name = block.get("name")
                    given = block.get("input")
                    command = str(given.get("command") or "") if isinstance(given, dict) else ""
                    pending[block.get("id")] = (name, now, command)
                    if name in ("Edit", "Write", "NotebookEdit") or name in SHELLS and EDIT_COMMAND.search(command):
                        task["edits"] = True
    return [t for t in tasks if t["models"]]


def git(folder, *args):
    try:
        done = subprocess.run(["git", "-C", str(folder), *args], stdout=subprocess.PIPE,
                              stderr=subprocess.DEVNULL, timeout=300)
    except (OSError, subprocess.TimeoutExpired):
        return ""
    return done.stdout.decode("utf-8", "replace") if done.returncode == 0 else ""


def find_repos(folders, roots):
    """Return the .git folders of the sessions' repos and of the repos under `roots`."""
    for root in roots:
        for here, names, _ in os.walk(str(Path(root).expanduser())):
            if ".git" in names:
                folders.add(here)
                names[:] = []
            else:
                names[:] = [n for n in names if n != "node_modules" and not n.startswith(".")]
    found = set()
    for folder in sorted(folders):
        if os.path.isdir(folder):
            common = git(folder, "rev-parse", "--git-common-dir").strip()
            if common:
                found.add(os.path.realpath(os.path.join(folder, common)))
    return found


def read_commits(repos, since):
    """Return commits by commit second. Merges and commits with only generated files are left out."""
    commits, seen = collections.defaultdict(list), set()
    for repo in sorted(repos):
        log = git(repo, "-c", "core.quotePath=false", "log", "--all", "--reflog", "--no-merges", "--no-renames",
                  "--no-ext-diff", "--no-textconv", "--no-show-signature", "--no-color", "--numstat",
                  f"--since=@{int(since)}", "--format=@@%ct %H")
        commit = None
        for line in log.splitlines():
            if line.startswith("@@"):
                second, sha = line[2:].split()
                commit = None
                if sha not in seen:
                    seen.add(sha)
                    commit = {"lines": 0, "files": set(), "repo": repo}
                    commits[int(second)].append(commit)
            elif commit is not None and line.count("\t") >= 2:
                added, removed, name = line.split("\t", 2)
                if added != "-" and not GENERATED.search(name):
                    commit["lines"] += int(added) + int(removed)
                    commit["files"].add(name)
    return commits


def match(sessions, commits):
    """Return one row per task that edited files and committed them."""
    rows = []
    for tasks in sessions:
        carried = 0.0
        for task in tasks:
            mine = []
            for began, ended in task["calls"]:
                for second in range(int(began), int(ended) + 1):
                    mine += commits.pop(second, [])
            mine = [c for c in mine if c["files"]]
            if not mine:
                if task["edits"]:
                    carried += task["seconds"]
                continue
            files = {(c["repo"], f) for c in mine for f in c["files"]}
            if task["edits"]:
                rows.append({"minutes": (task["seconds"] + carried) / 60, "lines": sum(c["lines"] for c in mine),
                             "files": len(files), "repos": {c["repo"] for c in mine},
                             "docs": all(os.path.splitext(f)[1].lower() in DOCS for _, f in files),
                             "model": task["models"].most_common(1)[0][0]})
            carried = 0.0
    return rows


def at(values, share):
    return values[min(len(values) - 1, int(len(values) * share))]


def summarize(rows):
    table = []
    for docs, sizes in ((False, SIZES), (True, DOC_SIZES)):
        low = -1
        for high, label in sizes:
            group = [r for r in rows if r["docs"] == docs and r["lines"] > low and (high is None or r["lines"] <= high)]
            low = high
            if group:
                minutes = sorted(r["minutes"] for r in group)
                table.append({"work": label, "tasks": len(group), "files": round(statistics.median(r["files"] for r in group)),
                              "low": max(1, round(at(minutes, .25))), "high": max(1, math.ceil(at(minutes, .75))),
                              "slow": max(1, math.ceil(at(minutes, .9))), "few": len(group) < FEW})
    return table


def main():
    parser = argparse.ArgumentParser(description="Measure Claude Code task times by diff size.")
    parser.add_argument("--days", type=int, default=60, help="how far back to look (default 60)")
    parser.add_argument("--model", default="", help="count only tasks run mostly on a model whose ID has this text, such as opus-5-6")
    parser.add_argument("--repos", nargs="*", default=[], help="folders to search for more repos, such as those of deleted worktrees")
    parser.add_argument("--json", action="store_true", help="print JSON")
    args = parser.parse_args()
    if args.days < 1:
        parser.error("--days must be 1 or more")

    projects = Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude") / "projects"
    since = time.time() - args.days * 86400
    sessions, folders = [], set()
    for path in sorted(projects.glob("*/*.jsonl")):
        if path.stat().st_mtime < since:
            continue
        tasks = [t for t in read_session(path) if t["start"] >= since]
        if tasks:
            sessions.append(tasks)
            for task in tasks:
                if task["calls"]:
                    folders |= task["cwd"]
    gone = sum(1 for folder in folders if not os.path.isdir(folder))
    if gone and not args.repos:
        print(f"Skipped {gone} session folders that no longer exist, such as deleted worktrees. "
              "Use --repos with the folder that holds your repos to find their commits.", file=sys.stderr)
    rows = match(sessions, read_commits(find_repos(folders, args.repos), since))
    models = collections.Counter(r["model"] for r in rows)
    rows = [r for r in rows if args.model in r["model"]]
    result = {"days": args.days, "model": args.model or None, "tasks": len(rows),
              "repos": len(set().union(*(r["repos"] for r in rows))) if rows else 0,
              "models": dict(models.most_common()), "table": summarize(rows)}
    if args.json:
        print(json.dumps(result, indent=2))
        return 0
    if not rows:
        print("No tasks matched. Try more --days, another --model, or --repos with the folder that holds your repos.")
        return 1
    print(f"{result['tasks']} tasks in {result['repos']} repos over the last {args.days} days")
    print("Tasks by model: " + ", ".join(f"{name} {count}" for name, count in models.most_common()) + "\n")
    print("| Work | Tasks | Median files | Typical | Slow |\n|------|-------|--------------|---------|------|")
    for row in result["table"]:
        note = " (few)" if row["few"] else ""
        print(f"| {row['work']} | {row['tasks']}{note} | {row['files']} | {row['low']}-{row['high']} min | {row['slow']} min |")
    return 0


if __name__ == "__main__":
    sys.exit(main())
