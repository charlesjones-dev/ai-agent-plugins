#!/usr/bin/env python3
"""Render ai-rules library sections and report what a CLAUDE.md has installed.

Standard library only. Python 3.8 or later. The skill also works without this
script by following the same rules by hand, so keep the two in step: the
rendering rules here are the ones SKILL.md describes under "Rendering".

    python3 rules.py render <section-id> [--version X] [--modules a,b] [--set key=value ...]
                            [--markers | --skill [--project]] [--keep-loaded]
    python3 rules.py index <path-to-CLAUDE.md> [--sections a,b]
    python3 rules.py status <path-to-CLAUDE.md>
    python3 rules.py hash <section-id> <version>

`render` prints one section. Options left out take their catalog default. A
default of "detect" has no value until the skill picks one, so pass --set for it.
An option whose `since` is later than the rendered version doesn't exist in that
version, so it is left out.
A section with "load": "on-demand" in the catalog is installed as a small skill
next to the CLAUDE.md, in skills/ai-rules-<id>/SKILL.md, so Claude loads it only
for the work it covers. In a project the folder is skills/ai-rules-project-<id>,
because Claude Code prefers a personal skill over a project skill with the same
name. `render --skill` prints that whole file. `render
--markers --keep-loaded` prints the block for a user who wants such a section
in CLAUDE.md anyway.
`index` prints the block for CLAUDE.md that says when to load each installed
on-demand section. --sections names them before their files exist.
`status` prints JSON that describes each managed block in the CLAUDE.md and in
those skills, the index, the size against the catalog's budget, each library
section that sits in the file without markers, each retired section, and each
legacy /workflow-rules marker. It also lists the user's own lines that quote a
heading the library no longer has.
stage.py changes files: it stages, checks and writes them.
`hash` prints the sha256 that catalog.json records for a released version file.
"""

import argparse
import hashlib
import json
import os
import re
import sys
from pathlib import Path

LIBRARY = Path(__file__).resolve().parent.parent / "library"
CATALOG = LIBRARY / "catalog.json"

TAG = re.compile(r"\{\{([#^/]?)([a-z0-9-]+)\}\}")
STANDALONE = re.compile(r"^[ \t]*(\{\{[#^/][a-z0-9-]+\}\})[ \t]*(?:\n|\Z)", re.M)
BEGIN = re.compile(r"<!--\s*ai-rules:begin\s+(.*?)\s*-->")
END = re.compile(r"<!--\s*ai-rules:end\s+id=([a-z0-9-]+)\s*-->")
ATTR = re.compile(r'([a-z][a-z0-9-]*)=(?:"([^"]*)"|(\S+))')
LEGACY = re.compile(r"<!--\s*workflow-rules:id=([a-z0-9-]+)\s*-->")

SKILL_PREFIX = "ai-rules-"
PROJECT_PREFIX = "ai-rules-project-"
INDEX_ID = "on-demand-rules"
INDEX_HEADING = "## Rules to load when they apply"
# Attributes in a begin marker that aren't options.
MARKER_ATTRS = ("id", "v", "modules", "skip", "load")

TRUE = {"yes", "true", "on", "1"}
FALSE = {"no", "false", "off", "0", ""}


class RulesError(Exception):
    pass


def load_catalog():
    return json.loads(CATALOG.read_text(encoding="utf-8"))


def section(catalog, sid):
    for s in catalog["sections"]:
        if s["id"] == sid:
            return s
    raise RulesError(f"no section '{sid}' in the library")


def vkey(version):
    return tuple(int(p) for p in version.split("."))


def read_template(sid, version):
    path = LIBRARY / sid / f"{version}.md"
    if not path.exists():
        raise RulesError(f"library has no file for {sid} {version}")
    return path.read_text(encoding="utf-8").replace("\r\n", "\n")


def template_hash(sid, version):
    return hashlib.sha256(read_template(sid, version).encode("utf-8")).hexdigest()


def truthy(name, modules, options):
    if name in modules:
        return True
    if name in options:
        value = options[name].strip().lower()
        if value in TRUE:
            return True
        if value in FALSE:
            return False
        return True
    return False


def render_template(text, modules, options, known):
    """Mustache-style sections: {{#x}}..{{/x}} when x is on, {{^x}}..{{/x}} when off, {{x}} for a value."""
    text = text.replace("\r\n", "\n")
    # A line that holds only a section tag disappears with its newline.
    text = STANDALONE.sub(r"\1", text)

    out, stack, pos = [], [], 0
    emitting = lambda: all(stack_item[2] for stack_item in stack)
    for m in TAG.finditer(text):
        if emitting():
            out.append(text[pos:m.start()])
        pos = m.end()
        kind, name = m.groups()
        if name not in known:
            raise RulesError(f"unknown name '{name}' in template")
        if kind in ("#", "^"):
            on = truthy(name, modules, options)
            stack.append((kind, name, on if kind == "#" else not on))
        elif kind == "/":
            if not stack or stack[-1][1] != name:
                raise RulesError(f"'{{{{/{name}}}}}' closes nothing")
            stack.pop()
        elif emitting():
            if name not in options:
                raise RulesError(f"'{{{{{name}}}}}' is not an option with a value")
            out.append(options[name])
    if stack:
        raise RulesError(f"'{{{{{stack[-1][0]}{stack[-1][1]}}}}}' is never closed")
    out.append(text[pos:])
    result = "".join(out)
    result = "\n".join(line.rstrip() for line in result.split("\n"))
    result = re.sub(r"\n{3,}", "\n\n", result).strip("\n")
    return result + "\n"


def added_after(item, version):
    """True when a module or option was added in a version later than this one."""
    return vkey(item.get("since", "1.0.0")) > vkey(version)


def has(item, version):
    """True when this version has the module or option: released by then, and not dropped yet."""
    return not added_after(item, version) and not (
        "until" in item and vkey(version) > vkey(item["until"]))


def on_demand(sec):
    return sec.get("load") == "on-demand"


def resolve(sec, modules, options, version=None):
    """Check the modules and options against the catalog and fill in defaults."""
    version = version or sec["current"]
    known_modules = {m["id"]: m for m in sec.get("modules", [])}
    for mid in modules:
        if mid not in known_modules:
            raise RulesError(f"{sec['id']} has no module '{mid}'")
    opts = {}
    for o in sec.get("options", []):
        if o["id"] in options:
            opts[o["id"]] = options[o["id"]]
        elif not has(o, version):
            # This version has no such option, so a block on it stores no value.
            continue
        elif o["default"] != "detect":
            opts[o["id"]] = o["default"]
        else:
            raise RulesError(f"option '{o['id']}' has no default, pass --set {o['id']}=<value>")
    for key in options:
        if key not in opts:
            raise RulesError(f"{sec['id']} has no option '{key}'")
    # A module that needs an option that is off can't be on. Nor can a module
    # that this version doesn't have.
    active = [m for m in modules
              if has(known_modules[m], version)
              and all(truthy(r, set(), opts) for r in known_modules[m].get("requires", []))]
    return active, opts


def known_names(sec):
    return {m["id"] for m in sec.get("modules", [])} | {o["id"] for o in sec.get("options", [])}


def render(catalog, sid, version=None, modules=(), options=None, markers=False, keep_loaded=False):
    sec = section(catalog, sid)
    version = version or sec["current"]
    active, opts = resolve(sec, list(modules), dict(options or {}), version)
    body = render_template(read_template(sid, version), set(active), opts, known_names(sec))
    if not markers:
        return body
    if keep_loaded and not on_demand(sec):
        raise RulesError(f"{sid} always sits in CLAUDE.md, so it needs no --keep-loaded")
    load = "always" if keep_loaded else None
    return begin_marker(sec, version, active, opts, load=load) + "\n" + body + end_marker(sid) + "\n"


def heading_text(sec):
    return sec["heading"].lstrip("#").strip()


def skill_name(sid, project=False):
    return (PROJECT_PREFIX if project else SKILL_PREFIX) + sid


def skill_header(sec, project=False):
    """The frontmatter of an on-demand section's SKILL.md. It needs none of the section's options."""
    owner = "This project's" if project else "The user's"
    return (f"---\nname: {skill_name(sec['id'], project)}\n"
            f'description: "{owner} standing rules: {heading_text(sec)}. Load {sec["when"]}."\n'
            f"user-invocable: false\n---\n\n")


def render_skill(catalog, sid, version=None, modules=(), options=None, project=False):
    """The whole SKILL.md for an on-demand section."""
    sec = section(catalog, sid)
    if not on_demand(sec):
        raise RulesError(f"{sid} isn't an on-demand section, so it belongs in CLAUDE.md")
    return skill_header(sec, project) + render(catalog, sid, version, modules, options, markers=True)


def render_index(catalog, ids, project=False):
    """The block in CLAUDE.md that says when to load each on-demand section. Empty without any."""
    lines = [f"- **{heading_text(sec)}** (`{skill_name(sec['id'], project)}`): {sec['when']}."
             for sec in catalog["sections"] if sec["id"] in ids and on_demand(sec)]
    if not lines:
        return ""
    return "\n".join([
        f"<!-- ai-rules:begin id={INDEX_ID} v=1.0.0 -->",
        INDEX_HEADING,
        "",
        f"Each skill below holds {'this project' if project else 'the user'}'s standing rules for one kind of work. "
        "Load the skill at the time given, and load it again after the conversation is compacted.",
        "",
        *lines,
        end_marker(INDEX_ID),
    ]) + "\n"


def begin_marker(sec, version, modules, options, skip=None, load=None):
    order = [m["id"] for m in sec.get("modules", [])]
    mods = ",".join(m for m in order if m in modules)
    parts = [f"id={sec['id']}", f"v={version}", f'modules="{mods}"']
    for o in sec.get("options", []):
        if o["id"] in options:
            parts.append(f'{o["id"]}="{options[o["id"]]}"')
    if load:
        parts.append(f'load="{load}"')
    if skip:
        parts.append(f'skip="{skip}"')
    return "<!-- ai-rules:begin " + " ".join(parts) + " -->"


def end_marker(sid):
    return f"<!-- ai-rules:end id={sid} -->"


def normalize(text):
    """What counts as the same text: ignore line endings, trailing spaces and blank lines."""
    return [line.rstrip() for line in text.replace("\r\n", "\n").split("\n") if line.strip()]


def fenced_lines(lines):
    """Indexes of lines inside fenced code blocks (``` or ~~~), fence lines included."""
    inside, fence, result = False, "", set()
    for n, line in enumerate(lines):
        m = re.match(r"^\s*(`{3,}|~{3,})", line)
        if not inside and m:
            inside, fence = True, m.group(1)
            result.add(n)
        elif inside:
            result.add(n)
            if line.strip().startswith(fence[0] * len(fence)) and line.strip().strip(fence[0]) == "":
                inside = False
    return result


def config_folder():
    return Path(os.environ.get("CLAUDE_CONFIG_DIR") or Path.home() / ".claude").expanduser().resolve()


def is_project(path):
    """False for the user's own CLAUDE.md, and True for every other one.

    The file itself can be a symlink, such as one into a dotfiles repo. Its folder decides.
    """
    return Path(os.path.abspath(path)).parent.resolve() != config_folder()


def skills_folder(path):
    """The skills folder that Claude Code loads together with this CLAUDE.md."""
    folder = Path(os.path.abspath(path)).parent.resolve()
    if folder.name == ".claude" or folder == config_folder():
        return folder / "skills"
    return folder / ".claude" / "skills"


def dropped_headings(catalog):
    """Headings that some released version has and no current version has."""
    headings = lambda text: {m.group(1).strip() for m in re.finditer(r"^#{2,4} ([^{}\n]+)$", text, re.M)}
    now, before = set(), set()
    for sec in catalog["sections"]:
        for v in sec["versions"]:
            found = headings(read_template(sec["id"], v["version"]))
            before |= found
            if v["version"] == sec["current"]:
                now |= found
    return before - now


def read_lines(path):
    text = Path(path).read_bytes().decode("utf-8-sig")
    return text, text.replace("\r\n", "\n").split("\n")


def measure(lines):
    """Lines, words and characters that Claude Code loads. It strips HTML comments outside code first."""
    fenced = fenced_lines(lines)
    kept, comment = [], False
    for n, line in enumerate(lines):
        if n not in fenced:
            if not comment and line.lstrip().startswith("<!--"):
                comment = True
            if comment:
                comment = "-->" not in line
                continue
        kept.append(line)
    text = "\n".join(kept).strip("\n")
    return {"lines": len(text.split("\n")) if text else 0, "words": len(text.split()), "characters": len(text)}


def scan_blocks(catalog, lines, fenced, seen, problems, where=""):
    """Every marked block in one file, and the set of lines the blocks cover."""
    by_id = {s["id"]: s for s in catalog["sections"]}
    retired_sections = {r["id"]: r for r in catalog.get("retired", [])}
    blocks, managed_lines = [], set()

    i = 0
    while i < len(lines):
        m = BEGIN.search(lines[i]) if i not in fenced else None
        if not m:
            i += 1
            continue
        attrs = {a.group(1): a.group(2) if a.group(2) is not None else a.group(3)
                 for a in ATTR.finditer(m.group(1))}
        sid = attrs.get("id", "")
        j = i + 1
        while j < len(lines) and not END.search(lines[j]):
            if BEGIN.search(lines[j]):
                break
            j += 1
        if j >= len(lines) or not END.search(lines[j]) or END.search(lines[j]).group(1) != sid:
            problems.append(f"{where}line {i + 1}: begin marker for '{sid}' has no matching end marker")
            i += 1
            continue
        managed_lines.update(range(i, j + 1))
        body = "\n".join(lines[i + 1:j]) + "\n"
        block = {
            "id": sid,
            "version": attrs.get("v"),
            "modules": [x for x in attrs.get("modules", "").split(",") if x],
            "options": {k: v for k, v in attrs.items() if k not in MARKER_ATTRS},
            "skip": attrs.get("skip"),
            "begin_line": i + 1,
            "end_line": j + 1,
            "words": measure(lines[i:j + 1])["words"],
        }
        if attrs.get("load"):
            block["load"] = attrs["load"]
        if sid == INDEX_ID:
            block["state"] = "duplicate" if INDEX_ID in seen else "index"
            block["body"] = body
            if INDEX_ID in seen:
                problems.append(f"{where}line {i + 1}: the list of on-demand rules is in the file twice")
            seen.setdefault(INDEX_ID, f"{where}line {i + 1}")
        elif sid in seen:
            block["state"] = "duplicate"
            problems.append(f"{where}line {i + 1}: '{sid}' is installed twice (first at {seen[sid]})")
        elif sid in retired_sections:
            seen[sid] = f"{where}line {i + 1}"
            block["state"] = "retired"
            block["reason"] = retired_sections[sid]["reason"]
        elif sid not in by_id:
            block["state"] = "unknown"
        elif not re.match(r"^\d+\.\d+\.\d+$", block["version"] or ""):
            seen[sid] = f"{where}line {i + 1}"
            block["state"] = "broken"
            problems.append(f"{where}line {i + 1}: '{sid}' has no valid v= version")
        elif vkey(block["version"]) > vkey(by_id[sid]["current"]):
            seen[sid] = f"{where}line {i + 1}"
            block["current"] = by_id[sid]["current"]
            block["state"] = "newer"
        else:
            seen[sid] = f"{where}line {i + 1}"
            sec = by_id[sid]
            block["current"] = sec["current"]
            try:
                expected = render(catalog, sid, block["version"], block["modules"], block["options"])
                edited = normalize(expected) != normalize(body)
            except RulesError as e:
                block["error"] = str(e)
                edited = True
            outdated = vkey(block["version"]) < vkey(sec["current"])
            block["edited"] = edited
            if outdated and block["skip"] and vkey(block["skip"]) >= vkey(sec["current"]):
                block["state"] = "kept"
            elif outdated:
                block["state"] = "edited-upgrade" if edited else "upgrade"
            else:
                block["state"] = "edited" if edited else "current"
            if outdated:
                installed = vkey(block["version"])
                new = lambda item: added_after(item, block["version"]) and has(item, sec["current"])
                block["changes"] = [v for v in sec["versions"] if vkey(v["version"]) > installed]
                block["new_modules"] = [m["id"] for m in sec.get("modules", []) if new(m)]
                block["new_options"] = [o["id"] for o in sec.get("options", [])
                                        if new(o) and o["id"] not in block["options"]]
                block["dropped_modules"] = [
                    {"id": m["id"], "moved_to": m.get("moved_to")} for m in sec.get("modules", [])
                    if m["id"] in block["modules"] and not has(m, sec["current"])]
        if sid in by_id:
            block["title"] = by_id[sid]["title"]
        blocks.append(block)
        i = j + 1
    return blocks, managed_lines


def status(catalog, path, skills=None, project=None):
    text, lines = read_lines(path)
    project = is_project(path) if project is None else project
    seen, problems = {}, []
    retired_sections = {r["id"]: r for r in catalog.get("retired", [])}
    by_id = {s["id"]: s for s in catalog["sections"]}
    fenced = fenced_lines(lines)
    blocks, managed_lines = scan_blocks(catalog, lines, fenced, seen, problems)
    index = next((b for b in blocks if b["state"] == "index"), None)
    blocks = [b for b in blocks if b["id"] != INDEX_ID]
    for block in blocks:
        block["file"] = str(path)

    # On-demand sections, each in a skill of its own next to this CLAUDE.md.
    skills = Path(skills) if skills else skills_folder(path)
    loaded_on_demand = []
    for skill in sorted(skills.glob(SKILL_PREFIX + "*/SKILL.md")):
        _, skill_lines = read_lines(skill)
        found, _ = scan_blocks(catalog, skill_lines, fenced_lines(skill_lines), seen, problems, f"{skill}: ")
        if not found:
            problems.append(f"{skill}: has no ai-rules markers")
        for block in found:
            block["file"] = str(skill)
            # A project skill from ai-rules 2.7.0 has the user's name, so a personal one can hide it.
            if skill.parent.name != skill_name(block["id"], project):
                block["rename_to"] = skill_name(block["id"], project)
            loaded_on_demand.append(block)
    wanted = render_index(catalog, {b["id"] for b in loaded_on_demand}, project)
    if index:
        same = normalize("\n".join(wanted.split("\n")[1:-2])) == normalize(index.pop("body"))
        index["state"] = "current" if wanted and same else "outdated"
    elif wanted:
        index = {"state": "missing"}

    def section_end(n):
        """The last line number (1-based) of the text under the heading on line index n.

        The text runs to the next # or ## heading, the next marker or the end of the file.
        """
        end = n + 1
        while end < len(lines) and not (
                end in managed_lines
                or (end not in fenced and re.match(r"^#{1,2} ", lines[end]))
                or (end not in fenced and LEGACY.search(lines[end]))):
            end += 1
        while end > n + 1 and not lines[end - 1].strip():
            end -= 1
        return end

    unmanaged, retired = [], []
    for n, line in enumerate(lines):
        if n in managed_lines or n in fenced:
            continue
        for sec in catalog["sections"]:
            headings = [sec["heading"]] + sec.get("aliases", [])
            if line.strip() in headings and sec["id"] not in seen:
                unmanaged.append({"id": sec["id"], "heading": line.strip(), "line": n + 1,
                                  "end_line": section_end(n)})
        # A section removed from the library, pasted in without markers.
        for sec in retired_sections.values():
            if line.strip() == sec["heading"] and sec["id"] not in seen:
                retired.append({"id": sec["id"], "heading": line.strip(), "line": n + 1,
                                "end_line": section_end(n), "reason": sec["reason"]})

    legacy = []
    retired_rules = {r["id"]: r for r in catalog.get("legacy", {}).get("retired", [])}
    for n, line in enumerate(lines):
        m = LEGACY.search(line)
        if m and n not in managed_lines and n not in fenced:
            rid = m.group(1)
            entry = {"id": rid, "line": n + 1}
            if rid in retired_rules:
                entry["retired"] = True
                entry["replacement"] = retired_rules[rid]["replacement"]
            legacy.append(entry)

    budget = catalog.get("budget", {})
    size = measure(lines)
    size["library_words"] = sum(b["words"] for b in blocks) + (index or {}).get("words", 0)
    size["on_demand_words"] = sum(b["words"] for b in loaded_on_demand)
    size["limits"] = budget
    size["over"] = [k for k in ("lines", "characters") if k in budget and size[k] > budget[k]]
    # On-demand sections that still sit in CLAUDE.md, unless the user chose to keep them there.
    movable = [{"id": b["id"], "words": b["words"]} for b in blocks
               if b["id"] in by_id and on_demand(by_id[b["id"]]) and b.get("load") != "always"
               and b["state"] not in ("duplicate", "broken", "newer")]
    blocks += loaded_on_demand

    gone = {f'"{h}"': h for h in dropped_headings(catalog)}
    outdated_mentions = [{"line": n + 1, "heading": h, "text": line.strip()} for n, line in enumerate(lines)
                         if n not in managed_lines and n not in fenced for quoted, h in gone.items() if quoted in line]

    installed = {b["id"] for b in blocks}
    available = [s["id"] for s in catalog["sections"]
                 if s["id"] not in installed and s["id"] not in {u["id"] for u in unmanaged}]
    return {
        "file": str(path),
        "line_endings": "crlf" if "\r\n" in text else "lf",
        "project": project,
        "skills_folder": str(skills),
        "size": size,
        "blocks": blocks,
        "index": index,
        "movable": movable,
        "outdated_mentions": outdated_mentions,
        "unmanaged": unmanaged,
        "retired": retired,
        "legacy": legacy,
        "available": available,
        "problems": problems,
    }


def parse_sets(pairs):
    options = {}
    for pair in pairs or []:
        if "=" not in pair:
            raise RulesError(f"--set needs key=value, not '{pair}'")
        key, value = pair.split("=", 1)
        options[key.strip()] = value
    return options


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("render")
    r.add_argument("section")
    r.add_argument("--version")
    r.add_argument("--modules", default="")
    r.add_argument("--set", action="append", dest="sets")
    form = r.add_mutually_exclusive_group()
    form.add_argument("--markers", action="store_true")
    form.add_argument("--skill", action="store_true")
    r.add_argument("--keep-loaded", action="store_true")
    r.add_argument("--project", action="store_true")
    x = sub.add_parser("index")
    x.add_argument("path")
    x.add_argument("--sections")
    x.add_argument("--skills-folder")
    s = sub.add_parser("status")
    s.add_argument("path")
    s.add_argument("--skills-folder")
    h = sub.add_parser("hash")
    h.add_argument("section")
    h.add_argument("version")
    args = parser.parse_args(argv)

    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", newline="\n")
    try:
        catalog = load_catalog()
        if args.cmd == "render":
            modules = [m for m in args.modules.split(",") if m]
            options = parse_sets(args.sets)
            if args.skill:
                sys.stdout.write(render_skill(catalog, args.section, args.version, modules, options,
                                              args.project))
            else:
                sys.stdout.write(render(catalog, args.section, args.version, modules, options,
                                        args.markers, args.keep_loaded))
        elif args.cmd == "index":
            if args.sections is not None:
                ids = {i for i in args.sections.split(",") if i}
                for sid in ids:
                    if not on_demand(section(catalog, sid)):
                        raise RulesError(f"{sid} isn't an on-demand section")
            else:
                ids = {b["id"] for b in status(catalog, args.path, args.skills_folder)["blocks"]
                       if b["file"] != str(args.path)}
            sys.stdout.write(render_index(catalog, ids, is_project(args.path)))
        elif args.cmd == "status":
            print(json.dumps(status(catalog, args.path, args.skills_folder), indent=2, ensure_ascii=False))
        elif args.cmd == "hash":
            print(template_hash(args.section, args.version))
    except (RulesError, OSError, json.JSONDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
