#!/usr/bin/env python3
"""Change a CLAUDE.md and its on-demand skills without half-written files.

Standard library only, plus git for merges. Python 3.8 or later. Every command
but `start` works on a stage: a folder with a copy of the CLAUDE.md and of the
ai-rules skills next to it. Nothing real changes until `apply`.

    python3 stage.py start <path-to-CLAUDE.md> --out <new folder>
    python3 stage.py prepare <stage> [--set key=value ...] [--modules id=a,b ...]
    python3 stage.py put <stage> <section-id> [--modules a,b] [--set key=value ...] [--body FILE] [--keep-loaded]
    python3 stage.py keep <stage> <section-id>
    python3 stage.py move <stage> (--all | <section-id> ...)
    python3 stage.py pin <stage> <section-id> ...
    python3 stage.py remove <stage> <section-id> ...
    python3 stage.py check <stage>
    python3 stage.py apply <stage>

`prepare` renders every section that can upgrade and says how to apply it: `new`
when the user didn't edit it, `merge` when the edits merge cleanly, `conflicts`
when they don't, and `rewritten` when most of the old text is gone, so a merge
would bring it back. It writes base.md, mine.md, new.md and merged.md for each
one, and changes nothing on the stage.
`put` adds a section, or replaces the one that is there. It keeps the stored
modules and options, and --modules and --set change them. The text is the
library's, or --body.
`keep` leaves the user's text as it is and skips the current version.
`move` takes on-demand sections out of CLAUDE.md, `pin` puts them back for good.
`check` prints the files that would change, the size before and after, and every
problem. `apply` refuses to run while there is one.
`apply` backs up each file it replaces, writes the stage, and scans the result.
If anything fails, it puts every file back. After a write it deletes the stage.
"""

import argparse
import difflib
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

import rules
from rules import RulesError

CONFLICT = re.compile(r"^(<{7}|\|{7}|>{7}) ")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read(path):
    """Text with LF line endings, whatever the file has."""
    return Path(path).read_bytes().decode("utf-8-sig").replace("\r\n", "\n")


def save(path, text):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(text.encode("utf-8"))


class Stage:
    def __init__(self, folder):
        self.dir = Path(folder).resolve()
        info = self.dir / "stage.json"
        if not info.exists():
            raise RulesError(f"{folder} isn't a stage. Run start first")
        self.info = json.loads(info.read_text(encoding="utf-8"))
        self.catalog = rules.load_catalog()
        self.file = self.dir / "CLAUDE.md"
        self.skills = self.dir / "skills"
        self.project = self.info["project"]

    @staticmethod
    def start(path, out):
        path, out = Path(path).expanduser(), Path(out)
        if out.exists() and any(out.iterdir()):
            raise RulesError(f"{out} isn't empty")
        path = Path(os.path.abspath(path))
        folder = rules.skills_folder(path)
        raw = path.read_bytes() if path.exists() else b""
        info = {"target": str(path), "skills_folder": str(folder), "project": rules.is_project(path),
                "crlf": b"\r\n" in raw, "bom": raw.startswith(b"\xef\xbb\xbf"), "files": {}}
        out.mkdir(parents=True, exist_ok=True)
        save(out / "CLAUDE.md", read(path) if raw else "")
        if raw:
            info["files"]["CLAUDE.md"] = sha(path)
        for skill in sorted(folder.glob(rules.SKILL_PREFIX + "*/SKILL.md")):
            name = f"skills/{skill.parent.name}/SKILL.md"
            others = [p.name for p in skill.parent.iterdir() if p.name not in ("SKILL.md", ".DS_Store")]
            if "<!-- ai-rules:begin " not in read(skill) or others:
                raise RulesError(f"{skill.parent} holds something that ai-rules didn't write. Move it away first")
            save(out / name, read(skill))
            info["files"][name] = sha(skill)
        save(out / "stage.json", json.dumps(info, indent=2))
        return Stage(out)

    def status(self):
        return rules.status(self.catalog, self.file, self.skills, self.project)

    def blocks(self):
        return {b["id"]: b for b in self.status()["blocks"]}

    def block(self, sid):
        found = self.blocks().get(sid)
        if not found:
            raise RulesError(f"{sid} isn't installed")
        return found

    def text_of(self, block):
        """The block with its markers, and the text between them."""
        lines = read(block["file"]).split("\n")
        whole = lines[block["begin_line"] - 1:block["end_line"]]
        return "\n".join(whole) + "\n", "\n".join(whole[1:-1]) + "\n"

    def cut(self, block):
        path = Path(block["file"])
        if path != self.file:
            shutil.rmtree(path.parent)
            return
        lines = read(path).split("\n")
        self.join(lines[:block["begin_line"] - 1], [], lines[block["end_line"]:])

    def join(self, before, middle, after):
        """Write CLAUDE.md with one blank line around the middle part."""
        while before and not before[-1].strip():
            before.pop()
        while after and not after[0].strip():
            after.pop(0)
        parts = [part for part in (before, middle, after) if part]
        save(self.file, "\n\n".join("\n".join(part).rstrip("\n") for part in parts) + ("\n" if parts else ""))

    def place(self, sid, whole):
        """Put a block into CLAUDE.md: where it was, or in catalog order among the other blocks."""
        lines = read(self.file).split("\n")
        here = [b for b in self.status()["blocks"] if b["file"] == str(self.file)]
        block = whole.rstrip("\n").split("\n")
        old = next((b for b in here if b["id"] == sid), None)
        if old:
            lines[old["begin_line"] - 1:old["end_line"]] = block
            save(self.file, "\n".join(lines))
            return
        order = [s["id"] for s in self.catalog["sections"]]
        rank = lambda i: order.index(i) if i in order else len(order)
        later = [b for b in here if rank(b["id"]) > rank(sid)]
        if later:
            at = min(b["begin_line"] for b in later) - 1
        elif here:
            at = max(b["end_line"] for b in here)
        else:
            at = len(lines)
        self.join(lines[:at], block, lines[at:])

    def write_skill(self, sid, whole):
        sec = rules.section(self.catalog, sid)
        save(self.skills / rules.skill_name(sid, self.project) / "SKILL.md",
             rules.skill_header(sec, self.project) + whole)

    def index(self):
        """Write the list of on-demand skills again, just before the first managed block."""
        status = self.status()
        lines = read(self.file).split("\n")
        found = status["index"] if status["index"] and "begin_line" in status["index"] else None
        ids = {b["id"] for b in status["blocks"] if b["file"] != str(self.file)}
        text = rules.render_index(self.catalog, ids, self.project)
        if found:
            if text:
                lines[found["begin_line"] - 1:found["end_line"]] = text.rstrip("\n").split("\n")
                save(self.file, "\n".join(lines))
            else:
                self.join(lines[:found["begin_line"] - 1], [], lines[found["end_line"]:])
        elif text:
            here = [b["begin_line"] for b in status["blocks"] if b["file"] == str(self.file)]
            at = min(here) - 1 if here else len(lines)
            self.join(lines[:at], text.rstrip("\n").split("\n"), lines[at:])

    def choices(self, sid, modules=None, options=None):
        """The stored modules and options, with the changes, as the current version knows them."""
        sec = rules.section(self.catalog, sid)
        old = self.blocks().get(sid, {})
        if modules is None:
            modules = old["modules"] if old else [m["id"] for m in sec.get("modules", []) if m["default"]]
        mods = {m["id"]: m for m in sec.get("modules", [])}
        unknown = [m for m in modules if m not in mods]
        if unknown:
            raise RulesError(f"{sid} has no module '{unknown[0]}'")
        modules = [m for m in modules if rules.has(mods[m], sec["current"])]
        known = {o["id"] for o in sec.get("options", [])}
        stored = {k: v for k, v in old.get("options", {}).items() if k in known}
        stored.update({k: v for k, v in (options or {}).items() if k in known})
        return modules, stored

    def put(self, sid, modules=None, options=None, body=None, keep_loaded=False):
        sec = rules.section(self.catalog, sid)
        old = self.blocks().get(sid)
        if old and old["state"] in ("newer", "duplicate", "broken"):
            raise RulesError(f"{sid} is {old['state']}, so leave it alone")
        modules, options = self.choices(sid, modules, options)
        active, opts = rules.resolve(sec, modules, options)
        if body is None:
            body = rules.render(self.catalog, sid, None, modules, options)
        if any(CONFLICT.match(line) for line in body.split("\n")):
            raise RulesError(f"the text for {sid} still has conflict markers")
        pinned = keep_loaded or bool(old and old.get("load") == "always")
        in_skill = rules.on_demand(sec) and not pinned and not (old and old["file"] == str(self.file))
        whole = (rules.begin_marker(sec, sec["current"], active, opts,
                                    load="always" if pinned and rules.on_demand(sec) else None)
                 + "\n" + body.strip("\n") + "\n" + rules.end_marker(sid) + "\n")
        if in_skill:
            if old and Path(old["file"]).parent.name != rules.skill_name(sid, self.project):
                self.cut(old)
            self.write_skill(sid, whole)
        else:
            self.place(sid, whole)
        self.index()

    def edit_marker(self, sid, change):
        block = self.block(sid)
        lines = read(block["file"]).split("\n")
        n = block["begin_line"] - 1
        lines[n] = change(lines[n])
        save(block["file"], "\n".join(lines))

    def keep(self, sid):
        current = rules.section(self.catalog, sid)["current"]
        self.edit_marker(sid, lambda m: re.sub(r'\s+skip="[^"]*"', "", m).replace(" -->", f' skip="{current}" -->'))

    def move(self, ids):
        for sid in ids:
            if not rules.on_demand(rules.section(self.catalog, sid)):
                raise RulesError(f"{sid} always sits in CLAUDE.md")
            block = self.block(sid)
            right = self.skills / rules.skill_name(sid, self.project) / "SKILL.md"
            if Path(block["file"]) == right:
                continue
            whole, _ = self.text_of(block)
            first, rest = whole.split("\n", 1)
            self.cut(block)
            self.write_skill(sid, first.replace(' load="always"', "") + "\n" + rest)
        self.index()

    def pin(self, ids):
        for sid in ids:
            if not rules.on_demand(rules.section(self.catalog, sid)):
                raise RulesError(f"{sid} always sits in CLAUDE.md")
            block = self.block(sid)
            whole, _ = self.text_of(block)
            first, rest = whole.split("\n", 1)
            if ' load="always"' not in first:
                first = first.replace(" -->", ' load="always" -->')
            if block["file"] != str(self.file):
                self.cut(block)
            self.place(sid, first + "\n" + rest)
        self.index()

    def remove(self, ids):
        for sid in ids:
            self.cut(self.block(sid))
        self.index()

    @staticmethod
    def word_edits(base, mine):
        """The user's changes, word by word: [-the library's words-] {+the user's words+}."""
        run = subprocess.run(["git", "diff", "--no-index", "--no-color", "--no-ext-diff", "--word-diff=plain", "-U0",
                              str(base), str(mine)], capture_output=True)
        lines = run.stdout.decode("utf-8").split("\n")
        start = next((n for n, line in enumerate(lines) if line.startswith("@@")), len(lines))
        edits = []
        for line in lines[start:]:
            if line.startswith("@@") or not re.search(r"\[-|\{\+", line):
                continue
            # Long library text around a small change only hides it.
            parts = re.split(r"(\[-.*?-\]|\{\+.*?\+\})", line)
            edits.append("".join(part if n % 2 or len(part) <= 80 else part[:35] + " … " + part[-35:]
                                 for n, part in enumerate(parts)).strip())
        return edits

    def prepare(self, modules, options):
        result = []
        for block in self.status()["blocks"]:
            if block["state"] not in ("upgrade", "edited-upgrade"):
                continue
            sid = block["id"]
            sec = rules.section(self.catalog, sid)
            mods, opts = self.choices(sid, modules.get(sid), options)
            work = self.dir / "work" / sid
            base = rules.render(self.catalog, sid, block["version"], block["modules"], block["options"])
            new = rules.render(self.catalog, sid, None, mods, opts)
            mine = self.text_of(block)[1]
            for name, text in (("base", base), ("mine", mine), ("new", new)):
                save(work / f"{name}.md", text)
            item = {"id": sid, "title": sec["title"], "from": block["version"], "to": sec["current"],
                    "words": [len(mine.split()), len(new.split())], "changes": [v["changes"] for v in block["changes"]],
                    "dropped_modules": block["dropped_modules"], "folder": str(work)}
            old, now = rules.normalize(base), set(rules.normalize(new))
            kept = sum(1 for line in old if line in now) / max(len(old), 1)
            if not block["edited"]:
                item["how"] = "new"
            else:
                item["your_edits"] = self.word_edits(work / "base.md", work / "mine.md")
                run = subprocess.run(["git", "merge-file", "-p", "--diff3", str(work / "mine.md"), str(work / "base.md"),
                                      str(work / "new.md")], capture_output=True)
                if run.returncode < 0 or run.returncode > 127:
                    raise RulesError(f"git merge-file failed for {sid}: {run.stderr.decode()}")
                save(work / "merged.md", run.stdout.decode("utf-8"))
                item["conflicts"] = run.returncode
                item["how"] = "rewritten" if kept < 0.5 else "conflicts" if run.returncode else "merge"
            result.append(item)
        return result

    def staged(self):
        files = {"CLAUDE.md": self.file}
        files.update({f"skills/{p.parent.name}/SKILL.md": p for p in sorted(self.skills.glob("*/SKILL.md"))})
        return files

    def real(self, name):
        if name == "CLAUDE.md":
            return Path(self.info["target"])
        return Path(self.info["skills_folder"]) / name.split("/", 1)[1]

    @staticmethod
    def part(real):
        """The file that is written first, next to the real one, so a symlink stays a symlink."""
        real = real.resolve()
        return real.with_name(real.name + ".ai-rules-new")

    def bytes_for(self, name, text):
        if name == "CLAUDE.md" and self.info["crlf"]:
            text = text.replace("\n", "\r\n")
        data = text.encode("utf-8")
        return b"\xef\xbb\xbf" + data if name == "CLAUDE.md" and self.info["bom"] else data

    @staticmethod
    def own_text(catalog, path):
        """The user's own lines: everything outside the markers, without blank lines."""
        lines = read(path).split("\n") if Path(path).exists() else []
        _, managed = rules.scan_blocks(catalog, lines, rules.fenced_lines(lines), {}, [])
        return [line.rstrip() for n, line in enumerate(lines) if n not in managed and line.strip()]

    def check(self):
        status = self.status()
        problems = list(status["problems"])
        old, new = self.info["files"], self.staged()
        added, changed, diff = [], [], []
        for name, path in new.items():
            text, real = read(path), self.real(name)
            before = read(real) if real.exists() else ""
            if any(CONFLICT.match(line) for line in text.split("\n")):
                problems.append(f"{name}: conflict markers are left in the text")
            if name not in old:
                added.append(name)
                if real.exists():
                    problems.append(f"{real} exists already")
            elif sha(real) != old[name] if real.exists() else True:
                problems.append(f"{real} changed after the stage was made. Start again")
            elif before != text:
                changed.append(name)
            if before != text:
                diff += difflib.unified_diff(before.splitlines(), text.splitlines(), f"now/{name}", f"new/{name}",
                                             lineterm="")
        deleted = [name for name in old if name not in new]
        for name in deleted:
            diff += difflib.unified_diff(read(self.real(name)).splitlines(), [], f"now/{name}", "deleted", lineterm="")
        if status["index"] and status["index"]["state"] != "current":
            problems.append(f"the list of on-demand rules is {status['index']['state']}")
        target = Path(self.info["target"])
        was, now = self.own_text(self.catalog, target), self.own_text(self.catalog, self.file)
        own = [line for line in difflib.ndiff(was, now) if line[:2] in ("+ ", "- ")]
        save(self.dir / "changes.diff", "\n".join(diff) + "\n")
        size = lambda path: rules.measure(read(path).split("\n")) if Path(path).exists() else rules.measure([])
        return {"added": added, "changed": changed, "deleted": deleted, "size": {"before": size(target),
                "after": size(self.file), "over": status["size"]["over"], "on_demand_words": status["size"]["on_demand_words"]},
                "sections": {b["id"]: b["state"] for b in status["blocks"]}, "your_own_text_changed": own,
                "outdated_mentions": status["outdated_mentions"], "diff": str(self.dir / "changes.diff"),
                "problems": problems}

    def apply(self):
        report = self.check()
        if report["problems"]:
            raise RulesError("nothing written: " + "; ".join(report["problems"]))
        names = report["added"] + report["changed"]
        if not names and not report["deleted"]:
            return {"written": [], "backups": []}
        target, stamp = Path(self.info["target"]), time.strftime("%Y%m%d-%H%M%S")
        owner = "user-CLAUDE" if not self.project else (
            target.parent.parent if target.parent.name == ".claude" else target.parent).name + "-CLAUDE"
        backups_folder = rules.config_folder() / "backups" / "ai-rules"
        before = {name: self.real(name).read_bytes() for name in report["changed"] + report["deleted"]}
        backups = []
        for name, data in before.items():
            label = owner if name == "CLAUDE.md" else f"{owner}-{name.split('/')[1]}"
            backups_folder.mkdir(parents=True, exist_ok=True)
            backup, n = backups_folder / f"{label}-{stamp}.md", 1
            while backup.exists():
                n += 1
                backup = backups_folder / f"{label}-{stamp}-{n}.md"
            with open(backup, "xb") as f:
                f.write(data)
            backups.append(str(backup))
        # Skills first, so CLAUDE.md never names a skill that isn't there yet.
        names.sort(key=lambda name: name == "CLAUDE.md")
        done = []
        try:
            staged = self.staged()
            for name in names:
                real, data = self.real(name), self.bytes_for(name, read(staged[name]))
                done.append(name)
                real.parent.mkdir(parents=True, exist_ok=True)
                part = self.part(real)
                part.write_bytes(data)
                if real.exists():
                    shutil.copymode(real, part)
                os.replace(part, real.resolve())
            for name in report["deleted"]:
                done.append(name)
                self.real(name).unlink()
                (self.real(name).parent / ".DS_Store").unlink(missing_ok=True)
                self.real(name).parent.rmdir()
            result = rules.status(self.catalog, target)
            wrong = result["problems"] or [b["id"] for b in result["blocks"] if report["sections"].get(b["id"]) != b["state"]]
            if wrong or len(result["blocks"]) != len(report["sections"]):
                raise RulesError(f"the result doesn't match the stage: {wrong}")
        except BaseException as error:
            for name in done:
                real = self.real(name)
                self.part(real).unlink(missing_ok=True)
                if name in before:
                    real.parent.mkdir(parents=True, exist_ok=True)
                    real.write_bytes(before[name])
                elif real.exists():
                    real.unlink()
                if name != "CLAUDE.md" and real.parent.is_dir() and not any(real.parent.iterdir()):
                    real.parent.rmdir()
            raise RulesError(f"nothing changed, every file is back as it was: {error}")
        # The stage holds a copy of the user's rules, so don't leave it behind.
        shutil.rmtree(self.dir, ignore_errors=True)
        return {"written": names, "deleted": report["deleted"], "backups": backups, "size": report["size"],
                "sections": report["sections"]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("start")
    p.add_argument("path")
    p.add_argument("--out", required=True)
    for name in ("prepare", "put", "keep", "move", "pin", "remove", "check", "apply"):
        p = sub.add_parser(name)
        p.add_argument("stage")
        if name in ("put", "keep"):
            p.add_argument("section")
        if name in ("move", "pin", "remove"):
            p.add_argument("sections", nargs="*")
        if name == "move":
            p.add_argument("--all", action="store_true")
        if name in ("prepare", "put"):
            p.add_argument("--set", action="append", dest="sets")
        if name == "prepare":
            p.add_argument("--modules", action="append", default=[])
        if name == "put":
            p.add_argument("--modules")
            p.add_argument("--body")
            p.add_argument("--keep-loaded", action="store_true")
    args = parser.parse_args(argv)
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    split = lambda text: [m for m in text.split(",") if m]
    try:
        out = None
        if args.cmd == "start":
            out = Stage.start(args.path, args.out).status()
        else:
            stage = Stage(args.stage)
            if args.cmd == "prepare":
                out = stage.prepare({k: split(v) for k, v in rules.parse_sets(args.modules).items()},
                                    rules.parse_sets(args.sets))
            elif args.cmd == "put":
                stage.put(args.section, None if args.modules is None else split(args.modules),
                          rules.parse_sets(args.sets), read(args.body) if args.body else None, args.keep_loaded)
            elif args.cmd == "keep":
                stage.keep(args.section)
            elif args.cmd == "move":
                stage.move([b["id"] for b in stage.status()["movable"]] if args.all else args.sections)
            elif args.cmd in ("pin", "remove"):
                getattr(stage, args.cmd)(args.sections)
            elif args.cmd == "check":
                out = stage.check()
            elif args.cmd == "apply":
                out = stage.apply()
        print(json.dumps(out, indent=2, ensure_ascii=False) if out is not None else "ok")
    except (RulesError, OSError, json.JSONDecodeError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
