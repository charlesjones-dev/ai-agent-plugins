#!/usr/bin/env python3
"""Find one rule written in several places, for /slop-copies and /slop-wiring.

    copies.py lists  [path|glob ...] [--all] [--limit N]
    copies.py consts [path|glob ...] [--all] [--limit N]
    copies.py functions [path|glob ...] [--all] [--limit N]
    copies.py blocks [path|glob ...] [--min-lines N] [--limit N]

lists   finds groups of string values that appear in more than one place: arrays, union
        types, enums, object keys, switch cases, <option> values and SQL IN lists. It
        shows which values each place lacks. By default only groups that differ. --all
        also lists the groups that match today, after the ones that differ. Groups that
        hold only object keys come last: most are records that share columns.
consts  finds a named constant with a literal value that several files define, and shows
        whether the values agree. By default only those that differ.
functions  finds functions with one name in several files, and says whether their code is
        the same. By default only those whose code differs a little.
blocks  finds blocks of code that occur more than once, ignoring layout and comments.

Every line is a lead, not a finding: two lists can differ on purpose. Tests are left out.
Paths narrow what is listed, and at least one copy must be inside them.

Python 3.8 or later, standard library only. Changes nothing.
"""

import argparse
import os
import re
import sys
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import srclex  # noqa: E402

DATA = {".json", ".jsonc", ".yml", ".yaml", ".toml"}
# Keys that many unrelated objects share.
COMMON = {"id", "name", "type", "value", "label", "title", "description", "key", "icon", "color", "text", "url", "href",
          "path", "to", "status", "error", "message", "data", "code", "class", "style", "children", "props", "default",
          "required", "min", "max", "width", "height", "size", "content", "method", "headers", "body", "query", "params",
          "createdAt", "updatedAt", "created_at", "updated_at", "email", "userId", "user_id", "component", "action",
          "success", "count", "total", "items", "options", "disabled", "active", "enabled", "onClick", "onChange",
          "className", "variant", "index", "start", "end", "date", "time", "details", "image", "src", "alt", "rel",
          "lang", "display", "margin", "padding", "border", "background", "position", "top", "left", "right", "bottom",
          "fontSize", "fontWeight", "font-size", "transform", "opacity", "from", "ref", "extends", "event", "target"}
STYLE_VALUE = re.compile(r"^(?:xs|sm|md|lg|xl|\dxl|null|undefined|true|false|solid|ghost|outline|"
                         r"(?:-?[a-z]+(?:-[a-z]+)*:)*-?(?:text|bg|border|ring|from|to|via|fill|stroke|shadow|rounded|flex|grid|"
                         r"p[xytblr]?|m[xytblr]?|w|h|gap|space|font|leading|tracking|opacity|z|top|left|right|bottom|inset|"
                         r"max-w|min-w|max-h|min-h|dark|hover|focus)-[\w/.\[\]-]+)$")
STRING = re.compile(r"\x01(\d+)\x03*\x02")


def ext_of(path):
    return os.path.splitext(path)[1].lower()


def load(root):
    """Yield (path, text, strings, code) with comments blanked, tests and docs left out."""
    for path in srclex.list_files(root):
        ext = ext_of(path)
        base = os.path.basename(path)
        if ext not in srclex.SOURCE and ext not in DATA:
            continue
        if srclex.is_test(path) or srclex.skip_reason(path) or re.search(
                r"(?:\.lock|-lock\.\w+|\.lockb)$|(?:^|/)(?:package|npm-shrinkwrap)\.json$|(?:^|/)(?:i18n|locales?)/", path):
            continue
        if re.search(r"(?:^|\.)(?:tsconfig|eslint|prettier)|\.schema\.json$|\.min\.|_snapshot\.json$", base):
            continue
        if re.search(r"(?:^|/)migrations?/meta/", path) or re.search(r"(?i)migrat", base) and "/migrations/" not in "/" + path:
            continue  # what a schema tool wrote down, and one-time import scripts
        text = srclex.read_text(root, path)
        if text is None or srclex.GENERATED.search(text[:2000]) or srclex.is_dense(text):
            continue
        if ext in srclex.SOURCE:
            lexed = srclex.lex(text, ext)
            yield path, text, lexed.strings, srclex.strip_comments(text, lexed)
        elif ext in (".json", ".jsonc"):
            code = srclex.strip_comments(text, srclex.lex(text, ".ts"))
            yield path, text, srclex.lex(code, ".ts").strings, code
        else:
            yield path, text, [], text


def plain(value):
    """The value inside a quoted literal, or None when it isn't a short, fixed value."""
    if len(value) < 3 or value[0] not in "'\"`" or value[-1] != value[0]:
        return None
    inner = value[1:-1]
    return inner if 0 < len(inner) <= 60 and not re.search(r"[\n{}$<>]|\s\S+\s\S+\s", inner) else None


def groups(path, text, strings, code):
    """Yield (offset, kind, values) for each group of fixed values in one file."""
    ext = ext_of(path)
    marks, out, at = [], [], 0
    for start, end in strings:
        value = plain(text[start:end])
        if start < at or value is None:
            continue
        # Same length as the literal, so offsets stay the same. The filler isn't a space,
        # because long runs of spaces make the patterns below slow.
        token = "\x01%d" % len(marks)
        if len(token) + 1 > end - start:
            continue
        out.append(code[at:start])
        out.append(token + "\x03" * (end - start - len(token) - 1) + "\x02")
        marks.append(value)
        at = end
    out.append(code[at:])
    flat = "".join(out)
    blank = {}
    for start, end in strings:  # other strings must not look like brackets
        blank[start] = end
    pieces, at = [], 0
    for start in sorted(blank):
        if start < at or flat[start:start + 1] == "\x01":
            continue
        pieces.append(flat[at:start])
        pieces.append("\x03" * (blank[start] - start))
        at = blank[start]
    pieces.append(flat[at:])
    flat = "".join(pieces)
    value = lambda m: marks[int(m[1])]  # noqa: E731

    if ext in (".vue", ".svelte", ".html", ".htm", ".astro", ".jsx", ".tsx", ".js", ".php"):
        for m in re.finditer(r"(?is)<select\b.{0,20000}?</select>", code):
            found = re.findall(r"<option\b[^>]*?\bvalue=[\"']([^\"'{}]+)[\"']", m[0])
            if len(found) > 2:
                yield m.start(), "options", found
    if ext in (".sql",):
        for m in re.finditer(r"(?i)\bIN\s*\(([^()]*)\)", flat):
            yield m.start(), "sql", [value(x) for x in STRING.finditer(m[1])]
        return
    flat = re.sub(r"[ \t]{40,}", lambda m: "\x03" * len(m[0]), flat)
    for m in re.finditer(r"\x01\d+\x03*\x02(?:\s*\|\s*\x01\d+\x03*\x02){2,}", flat):
        yield m.start(), "union", [value(x) for x in STRING.finditer(m[0])]
    if ext in (".yml", ".yaml"):
        for m in re.finditer(r"(?m)(?:^[ \t]*-[ \t]+[\"']?[\w.-]+[\"']?[ \t]*\n){3,}", text):
            yield m.start(), "list", re.findall(r"-[ \t]+[\"']?([\w.-]+)", m[0])
        return
    # Walk the brackets, and look at the direct children of each pair.
    # start, bracket, strings, keys, child values, cases, keys that have a colon
    stack = [[0, "", [], [], defaultdict(list), [], 0]]
    for m in re.finditer(r"[\[{(]|[\]})]|\bcase\s+(?:\x01(\d+)\x03*\x02|\.?([A-Za-z_]\w*))\s*:?|"
                         r"(?:\x01(\d+)\x03*\x02|(?<![\w$-])([A-Za-z_$][\w$-]*))\s*(?:\?\s*)?(?::(?!:)|=>|=(?![=>]))\s*"
                         r"(?:\x01(\d+)\x03*\x02)?|\x01(\d+)\x03*\x02|"
                         r"(?m:^)[ \t]*([A-Za-z_]\w*)[ \t]*(?:,[ \t]*)?$", flat):
        t = m[0]
        if t in "[{(":
            stack.append([m.start(), t, [], [], defaultdict(list), [], 0])
        elif t in "]})":
            if len(stack) == 1:
                continue
            start, bracket, direct, keys, children, cases, colons = stack.pop()
            if bracket in "[(" and len(direct) > 2 and (bracket == "[" or ext in (".py", ".go", ".cs", ".java", ".kt")):
                yield start, "list", direct
            if bracket == "{" and len(direct) > 2 and not keys:
                yield start, "list", direct
            # `{ a, b, c }` is a list of variables, unless it's an enum.
            if bracket == "{" and len(keys) > 2 and (colons or re.search(r"\benum\b[^{};]*$", flat[max(0, start - 80):start])):
                yield start, "keys", [k for k, _ in keys]
            if len(cases) > 2:
                yield start, "cases", cases
            for key, values in children.items():
                if len(values) > 2:
                    yield start, "values of " + key, values
            if bracket == "{":
                for key, v in keys:
                    if v is not None:
                        stack[-1][4][key].append(v)
        elif m[1] is not None or m[2] is not None:
            stack[-1][5].append(marks[int(m[1])] if m[1] is not None else m[2])
        elif m[3] is not None or m[4] is not None:
            key = marks[int(m[3])] if m[3] is not None else m[4]
            stack[-1][3].append((key, marks[int(m[5])] if m[5] is not None else None))
            stack[-1][6] += 1
        elif m[6] is not None:
            stack[-1][2].append(marks[int(m[6])])
        elif m[7] and stack[-1][1] == "{":
            stack[-1][3].append((m[7], None))


def lists(files, args):
    found = []
    for path, text, strings, code in files:
        line_of = srclex.Lines(text)
        for offset, kind, values in groups(path, text, strings, code):
            values = {v for v in values if re.search(r"[A-Za-z]", v) and v not in ("null", "undefined")}
            if sum(bool(STYLE_VALUE.match(v)) for v in values) * 2 >= len(values):
                continue  # component sizes and CSS classes
            if kind == "keys":
                if len(values - COMMON) < 3 or len(values) > 60 or ext_of(path) in srclex.STYLE:
                    continue
            if 3 <= len(values) <= 120:
                found.append(dict(file=path, line=line_of(offset), kind=kind, values=frozenset(values)))
    where = defaultdict(set)
    for i, g in enumerate(found):
        for v in g["values"]:
            where[v].add(i)
    parent = list(range(len(found)))

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    for i, g in enumerate(found):
        near = defaultdict(int)
        for v in g["values"]:
            if len(where[v]) <= 60:  # a value that is everywhere says nothing
                for j in where[v]:
                    if j > i:
                        near[j] += 1
        for j, shared in near.items():
            a, b = g["values"], found[j]["values"]
            both_keys = g["kind"] == found[j]["kind"] == "keys"
            shared = len(a & b)
            telling = len((a & b) - COMMON)
            need = 0.75 if both_keys else 0.6
            if telling >= (4 if both_keys else 3) and shared / len(a | b) >= need:
                parent[find(i)] = find(j)
    clusters = defaultdict(list)
    for i in range(len(found)):
        clusters[find(i)].append(found[i])
    rows = []
    for members in clusters.values():
        places = {(m["file"], m["line"]) for m in members}
        if len(places) < 2:
            continue
        if not any(srclex.in_scope(m["file"], args.scope or ["all"]) for m in members):
            continue
        every = frozenset().union(*(m["values"] for m in members))
        differ = any(m["values"] != every for m in members)
        if not differ and not args.all:
            continue
        across = len({m["file"] for m in members})
        # First: a form offers a value that a list, type or database rule elsewhere lacks. Last: object keys.
        fixed = [m for m in members if m["kind"] != "keys"]
        offered = frozenset().union(*(m["values"] for m in fixed if m["kind"] in ("options", "values of value", "values of id")))
        refused = any(offered - m["values"] for m in fixed if m["kind"] in ("list", "sql", "union"))
        rank = 0 if offered and refused else 1 if len(fixed) > 1 else 2
        rows.append((not differ, rank, across < 2, -len(places), sorted(places), members, every, differ))
    rows.sort(key=lambda r: r[:5])
    print("%d groups of values with copies%s. Leads, not findings: some differ on purpose."
          % (len(rows), "" if args.all else " that differ"))
    for n, (_, _, _, _, _, members, every, differ) in enumerate(rows[:args.limit], 1):
        core = frozenset.intersection(*(m["values"] for m in members))
        print("\n%d. %s, %d values: %s" % (n, "DIFFERS" if differ else "same", len(every), brief(core or every)))
        done = set()
        for m in sorted(members, key=lambda m: (m["file"], m["line"], m["kind"])):
            if (m["file"], m["line"], m["values"]) in done:
                continue
            done.add((m["file"], m["line"], m["values"]))
            lacks = every - m["values"]
            print("   %s:%d %s%s" % (m["file"], m["line"], m["kind"], ", lacks " + brief(lacks) if lacks else ""))
    if len(rows) > args.limit:
        print("\nand %d more: raise --limit" % (len(rows) - args.limit))


def brief(values, most=12):
    values = sorted(values)
    return ", ".join(values[:most]) + (" and %d more" % (len(values) - most) if len(values) > most else "")


def consts(files, args):
    found = defaultdict(list)
    pattern = re.compile(r"[ \t]*(?:export\s+|public\s+|private\s+|internal\s+|static\s+|final\s+|readonly\s+)*"
                         r"(?:const|let|var|val|final|static|#define|def)?\s*(?:[A-Za-z]\w*\s+)?"
                         r"([A-Z][A-Z0-9]*_[A-Z0-9_]+|k[A-Z]\w+)\s*(?::\s*[\w<>\[\] |]+)?\s*(?::=|=|\s)\s*"
                         r"(-?[\d][\d_.]*(?:\s*[*+/-]\s*[\d][\d_.]*)*|[\"'][^\"'\n]{1,80}[\"']|true|false)\s*[;,)]?\s*(?:as const;?)?\s*$")
    for path, text, _, code in files:
        if ext_of(path) in DATA:
            continue
        for n, line in enumerate(code.split("\n"), 1):
            line = line.rstrip()
            m = pattern.match(line) if 5 < len(line) < 300 and line[-1] not in "{([" else None
            if m:
                found[m[1]].append((path, n, re.sub(r"[\s_]", "", m[2]).strip("\"'") if m[2][0] not in "\"'" else m[2].strip("\"'")))
    rows = []
    for name, places in found.items():
        if len({p for p, _, _ in places}) < 2 or not any(srclex.in_scope(p, args.scope or ["all"]) for p, _, _ in places):
            continue
        differ = len({v for _, _, v in places}) > 1
        if differ or args.all:
            rows.append((not differ, name, places))
    rows.sort()
    print("%d constants that several files define%s" % (len(rows), "" if args.all else " with different values"))
    for same, name, places in rows[:args.limit]:
        print("\n%s %s" % ("same" if same else "DIFFERS", name))
        for path, line, v in places:
            print("   %s:%d = %s" % (path, line, v))


def functions(files, args):
    found = defaultdict(list)
    pattern = re.compile(r"(?m)^[ \t]*(?:export\s+(?:default\s+)?)?(?:async\s+)?(?:function\s+(\w+)\s*[(<]|"
                         r"const\s+(\w+)\s*=\s*(?:async\s*)?\([^()\n]{0,300}\)\s*(?::[^=\n]{1,200})?=>\s*[{(]|"
                         r"def\s+(\w+)\s*\(|func\s+(\w+)\s*[(<]|fun\s+(\w+)\s*\(|fn\s+(\w+)\s*[(<])")
    for path, text, _, code in files:
        if ext_of(path) in DATA or ext_of(path) in srclex.STYLE:
            continue
        line_of, rows = srclex.Lines(text), code.split("\n")
        for m in pattern.finditer(code):
            name = next(g for g in m.groups() if g)
            if len(name) < 5 or re.match(r"(?:handle|on|open|close|toggle|submit|setup|reset|render|main|init|load|save|cancel)", name):
                continue
            first = line_of(m.end() - 1) - 1
            indent = len(rows[first]) - len(rows[first].lstrip())
            body = []
            for line in rows[first + 1:first + 120]:
                if line.strip() and len(line) - len(line.lstrip()) <= indent:
                    break
                if line.strip():
                    body.append(re.sub(r"\s+", " ", line.strip()))
            if len(body) > 1:
                found[name].append((path, first + 1, body))
    rows = []
    for name, places in found.items():
        if len({p for p, _, _ in places}) < 2 or not any(srclex.in_scope(p, args.scope or ["all"]) for p, _, _ in places):
            continue
        alike = same = 0
        for i, a in enumerate(places):
            for b in places[i + 1:]:
                shared = len(set(a[2]) & set(b[2])) / max(1, len(set(a[2]) | set(b[2])))
                same += shared == 1
                alike += 0.4 <= shared < 1
        if alike or same and args.all:
            rows.append((not alike, -len(places), name, places))
    rows.sort()
    print("%d function names in several files%s" % (len(rows), "" if args.all else ", with code that differs a little"))
    for same, _, name, places in rows[:args.limit]:
        print("\n%s %s" % ("same code" if same else "DIFFERS", name))
        for path, line, body in places:
            print("   %s:%d, %d lines of code" % (path, line, len(body)))
    if len(rows) > args.limit:
        print("\nand %d more: raise --limit" % (len(rows) - args.limit))


def blocks(files, args):
    size, index, lines = max(6, args.min_lines), defaultdict(list), {}
    for path, text, _, code in files:
        if ext_of(path) in DATA or ext_of(path) == ".sql":
            continue
        rows = []
        for n, line in enumerate(code.split("\n"), 1):
            line = re.sub(r"\s+", " ", line.strip())
            if re.search(r"\w", line) and not re.match(r"(?:import|from|use|using|#include|package)\b", line):
                rows.append((n, line))
        lines[path] = rows
        hashes = [hash(line) for _, line in rows]
        for i in range(len(rows) - size + 1):
            index[tuple(hashes[i:i + size])].append((path, i))
    done, out = set(), []
    for places in index.values():
        if len(places) < 2 or len(places) > 40:
            continue
        a = places[0]
        for b in places[1:]:
            if (a, b) in done:
                continue
            (p, i), (q, j) = a, b
            while i and j and lines[p][i - 1][1] == lines[q][j - 1][1] and not (p == q and j - 1 <= i):
                i, j = i - 1, j - 1
            length = 0
            while i + length < len(lines[p]) and j + length < len(lines[q]) and \
                    lines[p][i + length][1] == lines[q][j + length][1] and not (p == q and i + length >= j):
                done.add(((p, i + length), (q, j + length)))
                length += 1
            if length >= size and (srclex.in_scope(p, args.scope or ["all"]) or srclex.in_scope(q, args.scope or ["all"])):
                out.append((length, p, lines[p][i][0], lines[p][i + length - 1][0], q, lines[q][j][0], lines[q][j + length - 1][0]))
    out = sorted(set(out), key=lambda r: (-r[0], r[1:]))
    print("%d pairs of repeated blocks of %d or more code lines" % (len(out), size))
    for length, p, a, b, q, c, d in out[:args.limit]:
        print("%d lines: %s:%d-%d and %s:%d-%d" % (length, p, a, b, q, c, d))
    if len(out) > args.limit:
        print("and %d more: raise --limit" % (len(out) - args.limit))


def main():
    parser = argparse.ArgumentParser(description="Leads for rules and code kept in several places")
    sub = parser.add_subparsers(dest="command", required=True)
    for name in ("lists", "consts", "functions", "blocks"):
        p = sub.add_parser(name)
        p.add_argument("scope", nargs="*")
        p.add_argument("--limit", type=int, default=60)
        p.add_argument("--all", action="store_true")
        if name == "blocks":
            p.add_argument("--min-lines", type=int, default=12)
    args = parser.parse_args()
    srclex.utf8_output()
    root = srclex.repo_root()
    try:
        srclex.check_scopes(root, args.scope)
    except RuntimeError as e:
        sys.exit("copies.py: %s" % e)
    {"lists": lists, "consts": consts, "functions": functions, "blocks": blocks}[args.command](load(root), args)


if __name__ == "__main__":
    main()
