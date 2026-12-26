#!/usr/bin/env python3
"""Check ai-rules' section library and its rules.py helper.

Run from the repository root:

    python3 scripts/test-rules-library.py

Checks:
- catalog.json is well formed: unique IDs, known groups, a template file for every
  released version, and a sha256 that still matches each released template. Released
  templates must never change, because /rules-setup renders the installed version to
  tell whether the user edited a section.
- Every template renders with every combination of modules, yes/no options and text
  options that may be empty, with no tags left over, no unknown names, no heading
  without text under it and the section heading first.
- Each retired section has an ID, title, heading, date and reason, and no longer has
  a section or a template folder.
- Each section's text, with every default on, stays within its max_words, and all the always-loaded
  sections together stay within 65% of the catalog's budget, so users keep room for their own rules.
- On-demand sections render as skills with valid frontmatter, and the index lists each one.
- `status` finds sections in those skills, sees a stale or missing index and a section installed in both
  places, measures the file without comments, and offers to move only the sections the user didn't pin.
- stage.py moves, merges, pins, keeps, removes and writes sections, keeps the user's own text and line
  endings, backs up what it replaces, refuses to write when a check fails or the file changed, and puts
  every file back when a write fails.
- `status` reports current, edited, upgrade, edited-upgrade, kept, newer, unknown,
  retired, duplicate, unmanaged and legacy blocks correctly, using a copy of the library with a
  fake newer version that adds a module and an option.

Exits 1 and lists every problem when a check fails. Standard library only.
"""

import itertools
import json
import os
import re
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "plugins" / "ai-rules" / "skills" / "rules-setup"
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")

sys.dont_write_bytecode = True
sys.path.insert(0, str(SKILL / "scripts"))
import rules  # noqa: E402
import stage  # noqa: E402

problems = []


def problem(msg):
    problems.append(msg)


def check_catalog(catalog):
    groups = {g["id"] for g in catalog["groups"]}
    ids = [s["id"] for s in catalog["sections"]]
    if len(ids) != len(set(ids)):
        problem("catalog.json: section IDs repeat")
    headings = [s["heading"] for s in catalog["sections"]]
    if len(headings) != len(set(headings)):
        problem("catalog.json: section headings repeat")
    for gid in groups:
        size = sum(1 for sec in catalog["sections"] if sec.get("group") == gid)
        if not 1 <= size <= 4:
            problem(f"catalog.json: group '{gid}' has {size} sections. A wizard question holds 1 to 4 options")
    for sec in catalog["sections"]:
        sid = sec["id"]
        if sec.get("group") not in groups:
            problem(f"{sid}: group '{sec.get('group')}' isn't in groups")
        for req in sec.get("requires", []):
            if req not in ids:
                problem(f"{sid}: requires unknown section '{req}'")
        versions = [v["version"] for v in sec["versions"]]
        if not all(SEMVER.match(v) for v in versions):
            problem(f"{sid}: versions must be x.y.z")
            continue
        if versions != sorted(versions, key=rules.vkey):
            problem(f"{sid}: list versions oldest first")
        if sec["current"] != versions[-1]:
            problem(f"{sid}: current must be the last version listed")
        for v in sec["versions"]:
            if not v.get("changes"):
                problem(f"{sid} {v['version']}: needs a changes note")
            path = SKILL / "library" / sid / f"{v['version']}.md"
            if not path.exists():
                problem(f"{sid} {v['version']}: no template at {path.relative_to(ROOT)}")
                continue
            actual = rules.template_hash(sid, v["version"])
            if v.get("sha256") != actual:
                problem(f"{sid} {v['version']}: sha256 in catalog.json doesn't match the template. "
                        f"Released templates must not change: add a new version instead. "
                        f"For a new version, set sha256 to {actual}")
        extra = {p.stem for p in (SKILL / "library" / sid).glob("*.md")} - set(versions)
        if extra:
            problem(f"{sid}: template files not listed in catalog.json: {sorted(extra)}")
        option_ids = {o["id"] for o in sec.get("options", [])}
        module_ids = [m["id"] for m in sec.get("modules", [])]
        if len(module_ids) != len(set(module_ids)) or set(module_ids) & option_ids:
            problem(f"{sid}: module and option IDs must be unique")
        if sec.get("load") not in (None, "on-demand"):
            problem(f"{sid}: load must be on-demand, or left out")
        if (sec.get("load") == "on-demand") != bool(sec.get("when")):
            problem(f"{sid}: an on-demand section needs a when, and only an on-demand section has one")
        if '"' in sec.get("when", "") or sec.get("when", "").endswith("."):
            problem(f"{sid}: when goes inside quotes and before a period, so it can't hold a double quote or end with a period")
        for m in sec.get("modules", []):
            if "until" in m and m["until"] not in versions:
                problem(f"{sid}: module '{m['id']}' has an until that isn't a version")
            if "moved_to" in m and m["moved_to"] not in ids:
                problem(f"{sid}: module '{m['id']}' moved to unknown section '{m['moved_to']}'")
            for req in m.get("requires", []):
                if req not in option_ids:
                    problem(f"{sid}: module '{m['id']}' requires unknown option '{req}'")
            if rules.vkey(m.get("since", "1.0.0")) > rules.vkey(sec["current"]):
                problem(f"{sid}: module '{m['id']}' has a since later than current")
        for o in sec.get("options", []):
            if o.get("kind") not in ("yes-no", "text"):
                problem(f"{sid}: option '{o['id']}' kind must be yes-no or text")
            if not isinstance(o.get("default"), str):
                problem(f"{sid}: option '{o['id']}' needs a default: a value, \"\" or \"detect\"")
            if rules.vkey(o.get("since", "1.0.0")) > rules.vkey(sec["current"]):
                problem(f"{sid}: option '{o['id']}' has a since later than current")
    retired_ids = [r.get("id") for r in catalog.get("retired", [])]
    if len(retired_ids) != len(set(retired_ids)):
        problem("catalog.json: retired IDs repeat")
    for r in catalog.get("retired", []):
        rid = r.get("id")
        missing = [k for k in ("id", "title", "heading", "date", "reason") if not r.get(k)]
        if missing:
            problem(f"retired {rid}: needs {', '.join(missing)}")
        if rid in ids:
            problem(f"retired {rid}: is still a section")
        if r.get("heading") in headings:
            problem(f"retired {rid}: heading is still a section's heading")
        if (SKILL / "library" / str(rid)).exists():
            problem(f"retired {rid}: delete its template folder. Git history keeps the old text")
    legacy = catalog.get("legacy", {})
    if legacy and legacy.get("section") not in ids:
        problem("catalog.json: legacy.section isn't a section")


def empty_headings(body):
    """Subheadings with nothing under them: the next line is the end of the section, or a
    heading of the same level or higher. The section's own heading is left out, because a
    section whose text is all modules is only a heading when every module is off."""
    lines = [line for line in body.split("\n") if line.strip()]
    fenced = rules.fenced_lines(lines)
    level = lambda n: len(re.match(r"^(#{1,6}) ", lines[n]).group(1)) if (
        n < len(lines) and n not in fenced and re.match(r"^#{1,6} ", lines[n])) else 0
    found = []
    for n in range(1, len(lines)):
        if not level(n):
            continue
        ended = n + 1 >= len(lines) or lines[n + 1].startswith("<!-- ai-rules:end ")
        if ended or 0 < level(n + 1) <= level(n):
            found.append(lines[n])
    return found


def check_renders(catalog):
    for sec in catalog["sections"]:
        sid = sec["id"]
        for v in sec["versions"]:
            # Only the modules and options that this version has.
            has = lambda item: rules.has(item, v["version"])
            modules = [m["id"] for m in sec.get("modules", []) if has(m)]
            options = [o for o in sec.get("options", []) if has(o)]
            # A yes/no option is on or off. A text option whose default is "" may be empty.
            choices = [["yes", "no"] if o["kind"] == "yes-no"
                       else ["Sample Value", ""] if o["default"] == "" else ["Sample Value"]
                       for o in options]
            for mods in itertools.chain.from_iterable(
                    itertools.combinations(modules, n) for n in range(len(modules) + 1)):
                for values in itertools.product(*choices):
                    opts = dict(zip([o["id"] for o in options], values))
                    label = f"{sid} {v['version']} modules={','.join(mods)} {opts}"
                    try:
                        out = rules.render(catalog, sid, v["version"], mods, opts, markers=True)
                    except rules.RulesError as e:
                        problem(f"{label}: {e}")
                        continue
                    body = out.split("\n", 1)[1]
                    if "{{" in out or "}}" in out:
                        problem(f"{label}: tags left in the output")
                    if "\n\n\n" in out:
                        problem(f"{label}: more than one blank line in a row")
                    if not body.startswith(sec["heading"] + "\n"):
                        problem(f"{label}: output doesn't start with {sec['heading']}")
                    for heading in empty_headings(body):
                        problem(f"{label}: nothing under the heading '{heading}'")
                    for line in body.split("\n"):
                        if re.search(r"\S {2,}\S", line) or re.search(r" [.,]", line):
                            problem(f"{label}: stray spaces in '{line[:60]}'")


def full_block(catalog, sid, version=None, **opts):
    """A block with every module and option that the version has."""
    sec = rules.section(catalog, sid)
    version = version or sec["current"]
    defaults = {o["id"]: ("yes" if o["kind"] == "yes-no" else "Sample Value")
                for o in sec.get("options", []) if rules.has(o, version)}
    defaults.update(opts)
    mods = [m["id"] for m in sec.get("modules", []) if rules.has(m, version)]
    return rules.render(catalog, sid, version, mods, defaults, markers=True)


def default_render(catalog, sec):
    """The section as a user gets it with every default module and every yes/no option on."""
    opts = {o["id"]: "yes" if o["kind"] == "yes-no" else (o["default"] if o["default"] != "detect" else "US Eastern")
            for o in sec.get("options", [])}
    mods = [m["id"] for m in sec.get("modules", []) if m["default"] and rules.has(m, sec["current"])]
    return rules.render(catalog, sec["id"], None, mods, opts)


def check_size(catalog):
    always, ids = 0, []
    for sec in catalog["sections"]:
        text = default_render(catalog, sec)
        words = len(text.split())
        if not isinstance(sec.get("max_words"), int):
            problem(f"{sec['id']}: needs max_words")
        elif words > sec["max_words"]:
            problem(f"{sec['id']}: {words} words, over its max_words of {sec['max_words']}. Cut the text, "
                    "or raise the limit on purpose")
        if rules.on_demand(sec):
            ids.append(sec["id"])
        else:
            always += len(text)
    always += len(rules.render_index(catalog, ids))
    limit = catalog["budget"]["characters"] * 65 // 100
    if always > limit:
        problem(f"always-loaded sections take {always} characters, over 65% of the budget ({limit})")


def check_on_demand(catalog):
    demand = [s for s in catalog["sections"] if rules.on_demand(s)]
    for sec in demand:
        opts = {o["id"]: "yes" if o["kind"] == "yes-no" else "Sample Value" for o in sec.get("options", [])}
        text = rules.render_skill(catalog, sec["id"], None, [], opts)
        m = re.match(r'---\nname: (ai-rules-[a-z0-9-]+)\ndescription: "([^"\n]+)"\nuser-invocable: false\n---\n\n<!-- ai-rules:begin ', text)
        if not m or m.group(1) != rules.skill_name(sec["id"]) or len(m.group(2)) > 1024:
            problem(f"{sec['id']}: the skill's frontmatter is wrong: {text[:200]}")
    index = rules.render_index(catalog, [s["id"] for s in demand])
    if index.count("\n- **") != len(demand) or "@" in index:
        problem("index: must hold one line per on-demand section and no @ import")
    if rules.render_index(catalog, []) != "":
        problem("index: must be empty without sections")
    for call in (lambda: rules.render_skill(catalog, "plain-wording"),
                 lambda: rules.render(catalog, "plain-wording", markers=True, keep_loaded=True)):
        try:
            call()
            problem("an always-loaded section must not render as a skill or with load=always")
        except rules.RulesError:
            pass

    with tempfile.TemporaryDirectory() as tmp:
        os.environ["CLAUDE_CONFIG_DIR"] = str(Path(tmp) / ".claude")
        for config, name in ((Path(tmp) / ".claude", ".claude/skills"), (Path(tmp) / "proj", "proj/.claude/skills")):
            config.mkdir()
            project = config.name == "proj"
            target = config / "CLAUDE.md"
            skills = rules.skills_folder(target)
            if skills != (Path(tmp) / name).resolve():
                problem(f"skills_folder: got {skills} for {target}")
            estimates = rules.render(catalog, "estimates", None, ["calibration"], markers=True)
            pinned = rules.render(catalog, "performance-changes", markers=True, keep_loaded=True)
            own = "# Mine\n\n<!-- a note\nover two lines -->\nOne two three.\n\n"
            target.write_text(own + estimates + "\n" + pinned, encoding="utf-8")
            st = rules.status(catalog, target)
            if [m["id"] for m in st["movable"]] != ["estimates"] or st["index"] is not None:
                problem(f"on-demand: only the unpinned section can move, got {st['movable']} {st['index']}")
            if [b["state"] for b in st["blocks"]] != ["current", "current"] or st["blocks"][1].get("load") != "always":
                problem(f"on-demand: load=always must not count as an edit or an option: {st['blocks']}")

            folder = "ai-rules-project-estimates" if project else "ai-rules-estimates"
            (skills / folder).mkdir(parents=True)
            skill = skills / folder / "SKILL.md"
            skill.write_text(rules.render_skill(catalog, "estimates", None, ["calibration"], project=project), encoding="utf-8")
            if not any("installed twice" in p for p in rules.status(catalog, target)["problems"]):
                problem("on-demand: a section in CLAUDE.md and in a skill must be a problem")
            target.write_text(own + pinned, encoding="utf-8")
            st = rules.status(catalog, target)
            if st["index"] != {"state": "missing"} or st["problems"] or "estimates" in st["available"]:
                problem(f"on-demand: expected a missing index, got {st['index']} {st['problems']}")
            index = rules.render_index(catalog, ["estimates"], project)
            if f"(`{folder}`)" not in index:
                problem(f"index: must name {folder}")
            target.write_text(own + index + "\n" + pinned, encoding="utf-8", newline="")
            st = rules.status(catalog, target)
            block = next(b for b in st["blocks"] if b["id"] == "estimates")
            if st["index"]["state"] != "current" or block["file"] != str(skill) or block["state"] != "current":
                problem(f"on-demand: expected a current index and skill, got {st['index']} {block}")
            if any(b["id"] == rules.INDEX_ID for b in st["blocks"]) or st["size"]["on_demand_words"] < 700:
                problem(f"on-demand: wrong blocks or size: {st['size']}")
            expected = len(own.split()) - len("<!-- a note over two lines -->".split()) + st["size"]["library_words"]
            if st["size"]["words"] != expected or st["size"]["over"]:
                problem(f"size: expected {expected} words and nothing over, got {st['size']}")
            target.write_text(own + index.replace("Estimates", "Guesses") + "\nword " * 9000, encoding="utf-8")
            st = rules.status(catalog, target)
            if st["index"]["state"] != "outdated" or st["size"]["over"] != ["lines", "characters"]:
                problem(f"on-demand: expected an outdated index and both limits passed, got {st['index']} {st['size']}")
            skill.write_text("---\nname: ai-rules-estimates\n---\n\nNo markers.\n", encoding="utf-8")
            if not any("no ai-rules markers" in p for p in rules.status(catalog, target)["problems"]):
                problem("on-demand: a skill without markers must be a problem")

        # An upgrade that drops a module says where its rules went.
        old = Path(tmp) / "old.md"
        old.write_text(full_block(catalog, "reply-format", "2.4.0", timezone="US Eastern"), encoding="utf-8")
        block = rules.status(catalog, old)["blocks"][0]
        dropped = {d["id"]: d["moved_to"] for d in block["dropped_modules"]}
        if block["state"] != "upgrade" or dropped != {"scheduled-tasks": "t3-scheduling", "snooze": "t3-scheduling", "examples": None}:
            problem(f"dropped modules: got {block['state']} {dropped}")


def check_stage(catalog):
    """Upgrade a file like a real one: old versions, edits, own text, on-demand sections still in CLAUDE.md."""
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp).resolve()
        os.environ["CLAUDE_CONFIG_DIR"] = str(tmp / ".claude")
        (tmp / ".claude").mkdir()
        old = lambda sid, version, **o: full_block(catalog, sid, version, **o)
        ownership = old("code-ownership", "1.2.0").replace("## Code Ownership\n", "## Code Ownership\n\nMy own ownership note.\n", 1)
        estimates = old("estimates", "1.1.0").replace("## Estimates\n", "## Estimates\n\nMy own estimate note.\n", 1)
        phases = old("t3-phase-threads", "1.3.1").replace("as if it were a subagent", "as if it were MY subagent")
        reply = old("reply-format", "2.3.0", timezone="US Eastern").replace("The user scans replies", "The user scans replies at night")
        own_top = "# Mine\n\nHeading underline\n=======\n\n"
        own_end = '## My end\n\nSee "Endings without ACTIONS NEEDED" there.\n'
        source = own_top + "\n".join([ownership, reply, estimates, phases, old("plain-wording", "1.0.0")]) + "\n" + own_end
        for config in (tmp / ".claude", tmp / "proj"):
            config.mkdir(exist_ok=True)
            label = f"stage {config.name}"
            project = config.name == "proj"
            target = config / "CLAUDE.md"
            target.write_bytes(source.replace("\n", "\r\n" if project else "\n").encode())
            skills = rules.skills_folder(target)
            s = stage.Stage.start(target, tmp / f"out-{config.name}")
            prepared = {i["id"]: i for i in s.prepare({}, {"desktop": "yes"})}
            how = {i: v["how"] for i, v in prepared.items()}
            edits = prepared["code-ownership"]["your_edits"], prepared["t3-phase-threads"]["your_edits"]
            if edits[0] != ["{+My own ownership note.+}"] or len(edits[1]) != 1 or "{+MY+}" not in edits[1][0]:
                problem(f"{label}: your_edits must show only the user's words: {edits}")
            if how != {"code-ownership": "merge", "reply-format": "rewritten", "t3-phase-threads": "conflicts"}:
                problem(f"{label}: prepare: got {how}")
            if s.check()["changed"] or s.check()["added"]:
                problem(f"{label}: prepare must not change the stage")
            conflicted = (s.dir / "work" / "t3-phase-threads" / "merged.md").read_text(encoding="utf-8")
            try:
                s.put("t3-phase-threads", body=conflicted)
                problem(f"{label}: put must refuse conflict markers")
            except rules.RulesError:
                pass
            s.move([b["id"] for b in s.status()["movable"]])
            s.put("code-ownership", body=stage.read(s.dir / "work" / "code-ownership" / "merged.md"))
            s.put("reply-format", options={"desktop": "yes"})
            s.put("t3-scheduling", options={"timezone": "US Eastern", "auto-settle": "no"})
            s.keep("t3-phase-threads")
            report = s.check()
            if report["problems"] or report["your_own_text_changed"]:
                problem(f"{label}: check: {report['problems']} {report['your_own_text_changed']}")
            if [m["heading"] for m in report["outdated_mentions"]] != ["Endings without ACTIONS NEEDED"]:
                problem(f"{label}: outdated mentions: {report['outdated_mentions']}")
            if target.read_bytes() != source.replace("\n", "\r\n" if project else "\n").encode() or skills.exists():
                problem(f"{label}: nothing real may change before apply")

            # A write that fails halfway puts everything back.
            real_replace, calls = os.replace, []

            def failing(a, b):
                calls.append(b)
                if len(calls) == 3:
                    raise OSError("disk full")
                real_replace(a, b)
            os.replace = failing
            try:
                s.apply()
                problem(f"{label}: apply must fail when a write fails")
            except rules.RulesError:
                pass
            finally:
                os.replace = real_replace
            if target.read_bytes() != source.replace("\n", "\r\n" if project else "\n").encode() or list(skills.glob("*")):
                problem(f"{label}: a failed apply must put every file back")

            for f in (tmp / ".claude" / "backups" / "ai-rules").glob("*"):
                f.unlink()
            done = s.apply()
            if s.dir.exists():
                problem(f"{label}: apply must delete the stage")
            raw = target.read_bytes()
            text = raw.decode().replace("\r\n", "\n")
            if project != (b"\r\n" in raw) or (project and raw.count(b"\n") != raw.count(b"\r\n")):
                problem(f"{label}: line endings changed")
            if not text.startswith("# Mine\n") or not text.endswith(own_end) or "My own ownership note." not in text:
                problem(f"{label}: the user's own text or edits are gone")
            if len(done["backups"]) != 1 or Path(done["backups"][0]).read_bytes() != source.replace("\n", "\r\n" if project else "\n").encode():
                problem(f"{label}: backup: {done['backups']}")
            result = rules.status(catalog, target)
            states = {b["id"]: b["state"] for b in result["blocks"]}
            if states != {"code-ownership": "edited", "reply-format": "current", "plain-wording": "current",
                          "estimates": "edited", "t3-phase-threads": "kept", "t3-scheduling": "current"}:
                problem(f"{label}: states: {states}")
            prefix = "ai-rules-project-" if project else "ai-rules-"
            if {p.name for p in skills.iterdir()} != {prefix + i for i in ("estimates", "t3-phase-threads", "t3-scheduling")}:
                problem(f"{label}: skills: {[p.name for p in skills.iterdir()]}")
            if result["problems"] or result["index"]["state"] != "current" or result["movable"]:
                problem(f"{label}: result: {result['problems']} {result['index']}")

            # Pin one, remove one, and refuse a file that changed in the meantime.
            s = stage.Stage.start(target, tmp / f"out2-{config.name}")
            if s.check()["changed"] or s.apply()["written"]:
                problem(f"{label}: an untouched stage must write nothing")
            s.pin(["estimates"])
            s.remove(["t3-scheduling", "t3-phase-threads"])
            target.write_bytes(raw + b"one more line")
            try:
                s.apply()
                problem(f"{label}: apply must refuse a file that changed after start")
            except rules.RulesError:
                pass
            target.write_bytes(raw)
            s.apply()
            result = rules.status(catalog, target)
            pinned = next(b for b in result["blocks"] if b["id"] == "estimates")
            if list(skills.iterdir()) or result["index"] or result["problems"] or pinned.get("load") != "always" or result["movable"]:
                problem(f"{label}: pin and remove: {result['index']} {result['problems']} {pinned}")
            if "My own estimate note." not in stage.read(target):
                problem(f"{label}: pin lost an edit")

        # A project skill with the user's name, from ai-rules 2.7.0, gets its own name.
        proj = tmp / "proj2"
        (proj / ".claude" / "skills" / "ai-rules-estimates").mkdir(parents=True)
        (proj / "CLAUDE.md").write_text(rules.render_index(catalog, ["estimates"]), encoding="utf-8")
        (proj / ".claude" / "skills" / "ai-rules-estimates" / "SKILL.md").write_text(
            rules.render_skill(catalog, "estimates", None, ["calibration"]), encoding="utf-8")
        s = stage.Stage.start(proj / "CLAUDE.md", tmp / "out-rename")
        renames = [b.get("rename_to") for b in s.status()["blocks"]]
        s.move(["estimates"])
        s.apply()
        names = [p.name for p in (proj / ".claude" / "skills").iterdir()]
        if renames != ["ai-rules-project-estimates"] or names != ["ai-rules-project-estimates"]:
            problem(f"rename: got {renames} {names}")

        # A CLAUDE.md that is a symlink, such as into a dotfiles repo, stays one.
        dots = tmp / "dotfiles"
        dots.mkdir()
        (dots / "CLAUDE.md").write_text("# Mine\n", encoding="utf-8")
        link = tmp / ".claude" / "CLAUDE.md"
        link.unlink()
        try:
            link.symlink_to(dots / "CLAUDE.md")
        except OSError:
            return
        s = stage.Stage.start(link, tmp / "out-link")
        s.put("plain-wording")
        s.put("estimates")
        s.apply()
        if s.project or not link.is_symlink() or "## Plain wording" not in stage.read(dots / "CLAUDE.md") \
                or not (tmp / ".claude" / "skills" / "ai-rules-estimates" / "SKILL.md").exists():
            problem("symlink: the user's CLAUDE.md must stay a symlink and count as the user's file")


def check_status():
    with tempfile.TemporaryDirectory() as tmp:
        lib = Path(tmp) / "library"
        shutil.copytree(SKILL / "library", lib)
        rules.LIBRARY, rules.CATALOG = lib, lib / "catalog.json"
        try:
            catalog = rules.load_catalog()
            sec = rules.section(catalog, "estimates")
            # Start from the first release, so the fixture doesn't depend on the section's real versions.
            sec["versions"] = sec["versions"][:1]
            # A fake 1.1.0 with one changed line, a new module and a new option with no default.
            old = rules.read_template("estimates", "1.0.0")
            new = old.replace("Quote implementation work in minutes", "Quote implementation work only in minutes")
            new += "{{#extra}}\n\n### Extra\n\n- A new rule.\n{{/extra}}\n{{#flag}}\n- A rule for the flag.\n{{/flag}}\n"
            (lib / "estimates" / "1.1.0.md").write_text(new, encoding="utf-8")
            sec["versions"].append({"version": "1.1.0", "date": "2026-12-01", "changes": "Test.", "sha256": ""})
            sec["current"] = "1.1.0"
            sec["modules"].append({"id": "extra", "title": "Extra", "summary": "x", "default": True,
                                   "requires": [], "since": "1.1.0"})
            sec["options"].append({"id": "flag", "title": "Flag", "kind": "yes-no", "default": "detect",
                                   "prompt": "x", "since": "1.1.0"})
            catalog.setdefault("retired", []).append({"id": "old-rule", "title": "Old rule", "heading": "## Old rule",
                                                      "date": "2026-12-01", "reason": "Test."})
            rules.CATALOG.write_text(json.dumps(catalog), encoding="utf-8")
            catalog = rules.load_catalog()

            v100 = full_block(catalog, "estimates", "1.0.0")
            edited = v100.replace("Never quote a human-developer estimate", "Never ever quote a human-developer estimate")
            kept = edited.replace(" -->\n", ' skip="1.1.0" -->\n', 1)
            newer = full_block(catalog, "plain-wording").replace("v=1.0.0", "v=9.0.0")
            unknown = "<!-- ai-rules:begin id=gone v=1.0.0 modules=\"\" -->\n## Gone\n<!-- ai-rules:end id=gone -->\n"
            retired = "<!-- ai-rules:begin id=old-rule v=1.0.0 modules=\"\" -->\n## Old rule\n\n- x\n<!-- ai-rules:end id=old-rule -->\n"
            legacy = ("## PR and Commit Hygiene\n\n<!-- workflow-rules:id=short-pr-bodies -->\n### Keep PR bodies short\n\n"
                      "- Keep PR bodies short.\n<!-- /workflow-rules:id=short-pr-bodies -->\n\n"
                      "<!-- workflow-rules:id=no-internal-narration -->\n### Don't narrate\n\n- x\n"
                      "<!-- /workflow-rules:id=no-internal-narration -->\n")
            cases = [
                ("current", full_block(catalog, "reply-format", timezone="US Eastern"), "reply-format", "current"),
                ("current with CRLF and extra blank lines",
                 full_block(catalog, "claude-in-chrome").replace("\n- ", "\n\n- ").replace("\n", "\r\n"),
                 "claude-in-chrome", "current"),
                ("upgrade", v100, "estimates", "upgrade"),
                ("edited-upgrade", edited, "estimates", "edited-upgrade"),
                ("kept", kept, "estimates", "kept"),
                ("newer", newer, "plain-wording", "newer"),
                ("unknown", unknown, "gone", "unknown"),
                ("retired", retired, "old-rule", "retired"),
            ]
            for label, text, sid, state in cases:
                path = Path(tmp) / "CLAUDE.md"
                path.write_text("# Notes\n\nMy own rule.\n\n" + text + "\n## Mine\n\nMore text.\n", encoding="utf-8",
                                newline="")
                result = rules.status(catalog, path)
                block = next((b for b in result["blocks"] if b["id"] == sid), None)
                if not block or block["state"] != state:
                    problem(f"status {label}: expected {state}, got {block and block['state']}")
                if state == "retired" and (block.get("reason") != "Test." or result["retired"]):
                    problem(f"status retired block: expected its reason and no unmarked entry, got {result}")
                if state in ("upgrade", "edited-upgrade"):
                    if (block.get("new_modules") != ["extra"] or block.get("new_options") != ["flag"]
                            or [c["version"] for c in block.get("changes", [])] != ["1.1.0"]):
                        problem(f"status {label}: wrong changes, new_modules or new_options: {block}")

            edited_current = full_block(catalog, "ios-simulators").replace("Don't delete a simulator", "Never delete a simulator")
            path = Path(tmp) / "CLAUDE.md"
            path.write_text(edited_current + "\n" + full_block(catalog, "ios-simulators") + "\n## Plain wording\n\nx\n\n"
                            + "## Old rule\n\n- x\n\n" + legacy, encoding="utf-8")
            result = rules.status(catalog, path)
            states = [b["state"] for b in result["blocks"]]
            if states != ["edited", "duplicate"]:
                problem(f"status edited/duplicate: got {states}")
            if not result["problems"]:
                problem("status duplicate: expected a problem")
            if {u["id"] for u in result["unmanaged"]} != {"plain-wording", "pr-hygiene"}:
                problem(f"status unmanaged: got {result['unmanaged']}")
            if [(r["id"], r["end_line"] - r["line"], r["reason"]) for r in result["retired"]] != [("old-rule", 2, "Test.")]:
                problem(f"status retired heading: got {result['retired']}")
            legacy_ids = {(entry["id"], entry.get("retired", False)) for entry in result["legacy"]}
            if legacy_ids != {("short-pr-bodies", False), ("no-internal-narration", True)}:
                problem(f"status legacy: got {result['legacy']}")

            fenced = ("## Estimates\n\nText.\n\n~~~markdown\n## Not a heading\n"
                      "<!-- ai-rules:begin id=plain-wording v=1.0.0 modules=\"\" -->\n~~~\n\nMore.\n\n## Mine\n")
            path.write_text(fenced, encoding="utf-8")
            result = rules.status(catalog, path)
            if result["blocks"] or result["problems"] or [(u["id"], u["line"], u["end_line"]) for u in result["unmanaged"]] != [("estimates", 1, 10)]:
                problem(f"status fenced code: headings and markers inside fences must be ignored, got {result}")

            path.write_text("<!-- ai-rules:begin id=estimates v=1.0.0 modules=\"\" -->\n## Estimates\n", encoding="utf-8")
            if not rules.status(catalog, path)["problems"]:
                problem("status: a begin marker without an end marker must be a problem")
        finally:
            rules.LIBRARY = SKILL / "library"
            rules.CATALOG = rules.LIBRARY / "catalog.json"


def main():
    catalog = rules.load_catalog()
    check_catalog(catalog)
    check_renders(catalog)
    check_size(catalog)
    check_on_demand(catalog)
    check_stage(catalog)
    check_status()
    if problems:
        print(f"{len(problems)} problem(s):")
        for p in problems:
            print(f"- {p}")
        sys.exit(1)
    print(f"OK: {len(catalog['sections'])} sections, every render and status case passed")


if __name__ == "__main__":
    main()
