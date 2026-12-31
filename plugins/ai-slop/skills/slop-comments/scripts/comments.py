#!/usr/bin/env python3
"""List, check, apply and prove a comment cleanup for /slop-comments.

    comments.py inventory [path|glob|all ...] [--base REF] --out DIR
    comments.py split --dir DIR --parts N
    comments.py check --dir DIR
    comments.py apply --dir DIR [--skip ID,ID] [--dry-run]
    comments.py verify [--base REF] [path|glob ...]

inventory  gives every comment an ID and writes DIR/comments.jsonl. With --base, only
           the comments that the diff from REF adds or changes.
split      writes DIR/part-01.txt and so on: the files and comment IDs for each reader.
check      reads DIR/verdicts-*.jsonl and reports each comment with no verdict, two
           verdicts or a verdict with a part missing. Writes DIR/verdicts.jsonl, and
           DIR/report.md with every deletion by kind and every rewrite, old and new.
apply      makes the edits from DIR/verdicts.jsonl that touch only comments: `delete`,
           `rewrite`, and a workaround to keep that has its `new` text. It refuses a file
           that changed since the inventory, so it runs once per inventory.
verify     compares each changed file with REF (default HEAD) with the comments taken
           out, and lists every file whose code isn't the same.

`apply` leaves some comments to a person or an agent: those in a language whose quoting it
can't follow, and those that could be part of a string, such as `//` after `https:`.

A verdict is one JSON object on a line, such as {"id": "c12", "v": "delete", "kind": "history"}.

Python 3.8 or later, standard library only. Only `apply` changes files in the repo.
"""

import argparse
import glob
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import srclex  # noqa: E402

VERDICTS = {"delete", "rewrite", "encode", "workaround", "keep"}
DIRECTIVE = re.compile(
    r"@ts-|eslint|biome-|prettier-ignore|stylelint|oxlint|istanbul|\bc8 ignore|v8 ignore|webpack[A-Z]|@vite-|"
    r"@jsx|@license|@preserve|sourceMappingURL|^//\s*(?:go:|\+build|nolint|swiftlint|swiftformat|MARK:|ktlint|"
    r"noinspection|NOSONAR|dart format|ignore(?:_for_file)?:)|^///\s*<reference|^/\*!|nosemgrep|NOLINT|"
    r"^#!|^#\s*(?:-\*-|noqa|type:|pragma|pylint|mypy|ruff|fmt:|isort|frozen_string_literal|shellcheck|rubocop)|"
    r"SPDX-|[Cc]opyright\s*(?:\([cC]\)|©|\d{4})|#(?:end)?region", re.M)
MARKER = "slop-comments inventory"


def die(message):
    sys.exit("comments.py: " + message)


def digest(text):
    return hashlib.sha256(text.encode("utf-8", "surrogatepass")).hexdigest()


def ext_of(path):
    return os.path.splitext(path)[1].lower()


def blocks(text, lexed):
    """Join line comments on consecutive lines, and describe where each comment sits."""
    line_of = srclex.Lines(text)
    out = []
    for c in lexed.comments:
        start = text.rfind("\n", 0, c.start) + 1
        end = text.find("\n", c.end)
        end = len(text) if end < 0 else end
        own = not text[start:c.start].strip() and not text[c.end:end].strip()
        last = out[-1] if out else None
        if last and own and last["own"] and c.kind == last["kind"] == "line" \
                and not text[last["end"]:c.start].strip() and line_of(c.start) == last["last"] + 1 \
                and not DIRECTIVE.search(text[c.start:c.end]) and not last["directive"]:
            last["end"], last["last"] = c.end, line_of(c.end - 1)
            continue
        out.append({"start": c.start, "end": c.end, "kind": c.kind, "own": own,
                    "line": line_of(c.start), "last": line_of(max(c.start, c.end - 1)),
                    "directive": bool(DIRECTIVE.search(text[c.start:c.end]))})
    code = srclex.strip_comments(text, lexed)
    for b in out:
        # The only thing in a `{}` block, or a docstring that is a whole body: deleting it
        # leaves an empty block, which lint rules reject and Python can't parse.
        before, after = code[:b["start"]].rstrip()[-1:], code[b["end"]:].lstrip()[:1]
        b["sole"] = b["kind"] in ("line", "block") and before == "{" and after == "}"
        if b["kind"] == "doc":
            rest = code[b["end"]:]
            here = text[text.rfind("\n", 0, b["start"]) + 1:b["start"]]
            following = re.search(r"^([ \t]*)\S", rest[rest.find("\n") + 1:] if "\n" in rest else "", re.M)
            b["sole"] = bool(here.strip()) or (here != "" and (not following or len(following[1]) < len(here)))
    return out


def changed_lines(root, base):
    """Map each changed file to the line ranges that the diff from base adds."""
    out, path = {}, None
    for line in srclex.git(root, "diff", "--no-ext-diff", "--no-color", "-U0", base, "--").split("\n"):
        if line.startswith("+++ "):
            path = line[6:].rstrip("\t") if line.startswith("+++ b/") else None
        elif line.startswith("@@") and path:
            m = re.match(r"@@ -\S+ \+(\d+)(?:,(\d+))? @@", line)
            first, count = int(m[1]), int(m[2] or 1)
            if count:
                out.setdefault(path, []).append((first, first + count - 1))
    for path in srclex.git(root, "ls-files", "-z", "--others", "--exclude-standard").split("\0"):
        if path:
            out[path] = [(1, 1 << 30)]
    return out


def out_dir(path, root, create):
    full, top = os.path.realpath(path), os.path.realpath(root)
    try:
        within = os.path.commonpath([top, full]) == top
    except ValueError:  # another drive
        within = False
    if within:
        try:
            srclex.git(root, "check-ignore", "-q", os.path.join(full, "comments.jsonl"))
        except (RuntimeError, OSError):
            die("--out must be outside the repository, or in a folder that .gitignore excludes")
    marker = os.path.join(full, ".slop-comments")
    if create:
        if os.path.isdir(full) and os.listdir(full) and not os.path.exists(marker):
            die("%s isn't empty and isn't from an earlier run. Pick a new folder." % path)
        os.makedirs(full, exist_ok=True)
        with open(marker, "w", encoding="utf-8") as f:
            f.write(MARKER + "\n")
    elif not os.path.exists(marker) or not os.path.exists(os.path.join(full, "comments.jsonl")):
        die("no comments.jsonl in %s. Run inventory first." % path)
    return full


def load_jsonl(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except ValueError:
                die("%s:%d isn't valid JSON" % (path, n))
            if not isinstance(row, dict):
                die("%s:%d must be a JSON object" % (path, n))
            rows.append(row)
    return rows


def dump_jsonl(path, rows):
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def inventory(args):
    root = srclex.repo_root()
    folder = out_dir(args.out, root, True)
    srclex.check_scopes(root, args.scope)
    if glob.glob(os.path.join(glob.escape(folder), "verdicts*.jsonl")):
        die("%s holds verdicts, and a new inventory changes the IDs. Pick a new folder." % args.out)
    ranges = changed_lines(root, args.base) if args.base else None
    rows, skipped, per_dir, files = [], {}, {}, 0
    for path in srclex.list_files(root):
        if not srclex.in_scope(path, args.scope or ["all"]) or (ranges is not None and path not in ranges):
            continue
        if ext_of(path) not in srclex.SOURCE:
            continue
        reason = srclex.skip_reason(path)
        if not reason and re.search(r"(?:^|/)(?:migrations?|migrate)/", path):
            reason = "migration"
        text = None if reason else srclex.read_text(root, path)
        if not reason and text is None:
            reason = "too big, a link or not text"
        if not reason and srclex.GENERATED.search(text[:2000]):
            reason = "generated"
        if reason:
            skipped[reason] = skipped.get(reason, 0) + 1
            continue
        lexed = srclex.lex(text, ext_of(path))
        if lexed.failed:
            skipped["nested too deeply to read"] = skipped.get("nested too deeply to read", 0) + 1
            continue
        files += 1
        for b in blocks(text, lexed):
            if ranges is not None and not any(b["line"] <= hi and b["last"] >= lo for lo, hi in ranges[path]):
                continue
            rows.append(dict(id="c%d" % (len(rows) + 1), file=path, line=b["line"], last=b["last"],
                             kind=b["kind"], own=b["own"], sole=b["sole"], directive=b["directive"],
                             start=b["start"], end=b["end"], text=text[b["start"]:b["end"]], sha=digest(text)))
            top = "/".join(path.split("/")[:-1][:3]) or "."
            per_dir.setdefault(top, [0, set()])
            per_dir[top][0] += 1
            per_dir[top][1].add(path)
    dump_jsonl(os.path.join(folder, "comments.jsonl"), rows)
    print("%d comments in %d of %d source files" % (len(rows), len({r["file"] for r in rows}), files))
    for top, (count, paths) in sorted(per_dir.items(), key=lambda x: -x[1][0])[:25]:
        print("  %6d  %s (%d files)" % (count, top, len(paths)))
    for reason, count in sorted(skipped.items()):
        print("skipped %d files: %s" % (count, reason))
    print("written to " + os.path.join(folder, "comments.jsonl"))


def split(args):
    root = srclex.repo_root()
    folder = out_dir(args.dir, root, False)
    by_file = {}
    for row in load_jsonl(os.path.join(folder, "comments.jsonl")):
        by_file.setdefault(row["file"], []).append(row)
    if not by_file:
        die("the inventory is empty")

    def weight(path):
        try:
            return os.path.getsize(os.path.join(root, path)) + 200 * len(by_file[path])
        except OSError:
            return 200 * len(by_file[path])

    # Keep neighbours together: walk the files in order and cut into parts of equal weight.
    parts = max(1, min(args.parts, len(by_file)))
    total, share, bins, load = sum(weight(p) for p in by_file), 0, [[]], 0
    for path in sorted(by_file):
        share = total * len(bins) / parts
        if bins[-1] and load + weight(path) / 2 > share and len(bins) < parts:
            bins.append([])
        bins[-1].append(path)
        load += weight(path)
    for old in glob.glob(os.path.join(glob.escape(folder), "part-*.txt")):
        os.remove(old)
    for n, paths in enumerate(bins, 1):
        name = os.path.join(folder, "part-%02d.txt" % n)
        with open(name, "w", encoding="utf-8") as f:
            for path in paths:
                f.write("## %s\n" % path)
                for r in by_file[path]:
                    flags = "".join(" [%s]" % k for k in ("directive", "sole") if r[k])
                    first = re.sub(r"\s+", " ", r["text"])[:90]
                    f.write("%s L%d-%d%s %s\n" % (r["id"], r["line"], r["last"], flags, first))
        print("%s: %d files, %d comments, verdicts go to verdicts-%02d.jsonl"
              % (name, len(paths), sum(len(by_file[p]) for p in paths), n))


def check(args):
    folder = out_dir(args.dir, srclex.repo_root(), False)
    known = {r["id"]: r for r in load_jsonl(os.path.join(folder, "comments.jsonl"))}
    seen, bad = {}, []
    files = sorted(glob.glob(os.path.join(glob.escape(folder), "verdicts-*.jsonl")))
    for path in files:
        for row in load_jsonl(path):
            cid, v = row.get("id"), row.get("v")
            if cid not in known:
                bad.append("%s: unknown comment ID %r" % (os.path.basename(path), cid))
            elif v not in VERDICTS:
                bad.append("%s: verdict must be one of %s, not %r" % (cid, ", ".join(sorted(VERDICTS)), v))
            elif needs(row):
                bad.append("%s: %s" % (cid, needs(row)))
            elif cid in seen and seen[cid] != row:
                bad.append("%s: two verdicts, %s and %s" % (cid, seen[cid]["v"], v))
            else:
                seen[cid] = row
    missing = [cid for cid in known if cid not in seen]
    counts, detail = {}, {}
    for row in seen.values():
        v = row["v"]
        part = {"delete": "kind", "workaround": "outcome", "keep": "rule"}.get(v)
        counts[v] = counts.get(v, 0) + 1
        if part:
            detail.setdefault(v, {})
            detail[v][str(row[part])] = detail[v].get(str(row[part]), 0) + 1
    print("%d of %d comments have a verdict (%d verdict files)" % (len(seen), len(known), len(files)))
    for v in sorted(counts, key=lambda k: -counts[k]):
        inside = ", ".join("%s %d" % (k, n) for k, n in sorted(detail.get(v, {}).items(), key=lambda x: -x[1]))
        print("  %6d  %s%s" % (counts[v], v, " (%s)" % inside if inside else ""))
    for line in bad[:40]:
        print("problem: " + line)
    for cid in missing[:40]:
        print("missing: %s %s:%d" % (cid, known[cid]["file"], known[cid]["line"]))
    if len(missing) > 40:
        print("and %d more missing" % (len(missing) - 40))
    directives = [cid for cid, r in seen.items() if r["v"] == "delete" and known[cid]["directive"]]
    if directives:
        print("look again, these deletes look like tool directives or legal notes: " + ", ".join(directives[:60]))
    empty = [cid for cid, r in seen.items() if r["v"] == "delete" and known[cid]["sole"]]
    if empty:
        print("these deletes leave an empty block, so `apply` won't do them. Say in a rewrite why the block is empty, "
              "or remove the block by hand: " + ", ".join(empty[:60]))
    if missing or bad:
        sys.exit(1)
    order = {cid: n for n, cid in enumerate(known)}
    final = [seen[c] for c in sorted(seen, key=order.get)]
    dump_jsonl(os.path.join(folder, "verdicts.jsonl"), final)
    write_report(os.path.join(folder, "report.md"), known, final)
    print("written to %s and report.md" % os.path.join(folder, "verdicts.jsonl"))


def needs(row):
    """Say what a verdict lacks, or return an empty string."""
    has = lambda key: bool(str(row.get(key) or "").strip())  # noqa: E731
    v = row["v"]
    if v == "rewrite" and not has("new"):
        return "a rewrite needs the new comment in `new`"
    if v == "delete" and not has("kind"):
        return "a delete needs its `kind`"
    if v == "keep" and not has("rule"):
        return "a keep needs the `rule` that saves it"
    if v == "encode" and not has("how"):
        return "an encode needs `how`"
    if v == "workaround":
        if row.get("outcome") not in ("fix", "delete", "keep", "ask"):
            return "a workaround needs an `outcome`: fix, delete, keep or ask"
        if not has("cause"):
            return "a workaround needs its `cause`, or what you know of it"
        if row["outcome"] == "ask" and not has("question"):
            return "the outcome `ask` needs a `question`"
    return ""


def write_report(path, known, final):
    """The full list, for the owner to read. The reply needs only counts and examples."""
    quote = lambda t, n: re.sub(r"\s+", " ", t).strip()[:n]  # noqa: E731
    groups = {}
    for v in final:
        key = (v["v"], str(v.get("kind") or v.get("outcome") or "")) if v["v"] in ("delete", "workaround") else (v["v"], "")
        groups.setdefault(key, []).append(v)
    with open(path, "w", encoding="utf-8") as f:
        f.write("# Comment review\n")
        for (verdict, kind), rows in sorted(groups.items(), key=lambda g: (g[0][0], -len(g[1]))):
            f.write("\n## %s%s (%d)\n\n" % (verdict.capitalize(), ": " + kind if kind else "", len(rows)))
            if verdict == "keep":
                f.write("Not listed one by one.\n")
                continue
            for v in rows:
                r = known[v["id"]]
                f.write("- `%s:%d` `%s`\n" % (r["file"], r["line"], quote(r["text"], 160).replace("`", "'")))
                for key in ("new", "how", "cause", "evidence", "fix", "question", "doubt", "why"):
                    if v.get(key):
                        f.write("  - %s: %s\n" % (key, quote(str(v[key]), 600)))


def cut(text, row):
    """Return (start, end, replacement) that removes one comment and the layout it leaves."""
    start, end = row["start"], row["end"]
    if not row["own"]:
        left = start
        while left and text[left - 1] in " \t":
            left -= 1
        after = text[end:end + 1]
        if after in ("", "\n", "\r"):
            return left, end, ""
        gap = left < start or after in " \t"
        near = text[left - 1:left] + text[end:end + 1].strip()
        joins = len(near) == 2 and (re.match(r"[\w$]{2}", near) or re.match(r"[-+*/&|<>=!?.:%^~]{2}", near))
        while text[end:end + 1] in (" ", "\t"):
            end += 1
        inside = text[left - 1:left] in "([{" or text[end:end + 1] in ")]},;"
        if text[left - 1:left] == "\n" or left == 0:
            return start, end, ""
        return left, end, " " if joins or gap and not inside else ""
    start = text.rfind("\n", 0, start) + 1
    stop = text.find("\n", end)
    end = len(text) if stop < 0 else stop + 1
    # Don't leave two blank lines where the comment separated them.
    previous = text[text.rfind("\n", 0, start - 1) + 1:start] if start else "\n"
    following = text[end:(text.find("\n", end) + 1) or len(text)]
    if not previous.strip() and following and not following.strip():
        end += len(following)
    return start, end, ""


def doubtful(text, start, end, ext):
    """True when a comment could be part of a string, an address or a pattern.

    This looks at the characters around it, not at the lexer's result. The lexer can misread
    unusual quoting, and then `apply` and `verify` would both be wrong in the same way.
    """
    before, body = text[text.rfind("\n", 0, start) + 1:start], text[start:end]
    if not before.strip() and not text[end:end + 1].strip():
        return False  # the comment starts its own line
    if before[-1:] in tuple(":\"'`/\\") or text[end:end + 1] in tuple("\"'`/\\") or "://" in before[-12:]:
        return True
    opened = ""
    for i, ch in enumerate(before):
        if ch not in "\"'`" or before[i - 1:i] == "\\" or (opened and ch != opened):
            continue
        if ch == "'" and not opened and (ext == ".rs" or re.match(r"\w'\w", before[i - 1:i + 2])):
            continue  # a lifetime, or an apostrophe in a word
        opened = "" if opened else ch
    if opened:
        return True  # a quote is still open where the comment starts
    odd = any(body.count(q) % 2 and (q != "'" or re.search(r"'[\s;,)\]}]*$", body)) for q in "\"`'")
    return bool(before.strip()) and odd


def apply(args):
    root = srclex.repo_root()
    folder = out_dir(args.dir, root, False)
    known = {r["id"]: r for r in load_jsonl(os.path.join(folder, "comments.jsonl"))}
    path = os.path.join(folder, "verdicts.jsonl")
    if not os.path.exists(path):
        die("no verdicts.jsonl. Run check first, and fix what it reports.")
    skip = {x.strip() for x in (args.skip or "").split(",") if x.strip()}
    if skip - set(known):
        die("--skip names unknown IDs: " + ", ".join(sorted(skip - set(known))))
    edits, by_hand = {}, []
    for v in load_jsonl(path):
        row = known.get(v.get("id"))
        if row is None:
            die("verdicts.jsonl names an unknown ID: %r" % v.get("id"))
        named = v["v"] == "workaround" and v.get("outcome") == "keep" and str(v.get("new") or "").strip()
        if v["id"] in skip or not (v["v"] in ("delete", "rewrite") or named):
            continue
        if v["v"] == "delete" and row["sole"]:
            by_hand.append(row)
            continue
        edits.setdefault(row["file"], []).append((row, v))
    deleted = rewritten = 0
    done, refused, manual = [], [], []
    for name in sorted(edits):
        if ext_of(name) not in srclex.SAFE:
            manual += edits[name]
            continue
        text = srclex.read_text(root, name)
        if text is None or digest(text) != edits[name][0][0]["sha"]:
            refused.append(name)
            continue
        lexed = srclex.lex(text, ext_of(name))
        unsure = [e for e in edits[name] if lexed.loose or doubtful(text, e[0]["start"], e[0]["end"], ext_of(name))]
        manual += unsure
        edits[name] = [e for e in edits[name] if e not in unsure]
        if not edits[name]:
            continue
        before = srclex.code_lines(text, lexed)
        new = text
        for row, v in sorted(edits[name], key=lambda e: -e[0]["start"]):
            if v["v"] == "delete":
                start, end, put = cut(new, row)
            else:
                start, end, put = row["start"], row["end"], v["new"].strip()
                if "\r\n" in text:
                    put = put.replace("\r\n", "\n").replace("\n", "\r\n")
            new = new[:start] + put + new[end:]
        if srclex.code_lines(new, srclex.lex(new, ext_of(name))) != before:
            refused.append(name + " (the edit would change code)")
            continue
        deleted += sum(v["v"] == "delete" for _, v in edits[name])
        rewritten += sum(v["v"] != "delete" for _, v in edits[name])
        done.append((name, new))
    if not args.dry_run:
        for name, new in done:
            with open(srclex.inside(root, name), "w", encoding="utf-8", newline="") as f:
                f.write(new)
    print(("would delete %d comments and rewrite %d in %d files" if args.dry_run else
           "deleted %d comments and rewrote %d in %d files") % (deleted, rewritten, len(done)))
    for row in by_hand:  # other edits move the line, so give the text too
        print("by hand, the block would be empty: %s %s, near line %d: %s"
              % (row["id"], row["file"], row["line"], re.sub(r"\s+", " ", row["text"])[:80]))
    for row, v in manual:
        print("by hand, needs a closer look: %s %s, near line %d, %s: %s"
              % (row["id"], row["file"], row["line"], v["v"], re.sub(r"\s+", " ", row["text"])[:80]))
    for name in refused:
        print("not changed: " + name + ("" if "(" in name else " (it changed since the inventory)"))
    if refused:
        sys.exit(1)


def verify(args):
    root = srclex.repo_root()
    srclex.check_scopes(root, args.scope)
    names = [f for f in srclex.git(root, "diff", "--no-ext-diff", "--name-only", "-z", "--no-renames",
                                   args.base, "--").split("\0") if f]
    different, same, other, lost, look = [], 0, [], [], []
    for name in names:
        if args.scope and not srclex.in_scope(name, args.scope):
            continue
        new = srclex.read_text(root, name)
        if ext_of(name) not in srclex.SAFE or new is None:
            other.append(name)
            continue
        try:
            old = srclex.git(root, "show", "--no-textconv", "%s:%s" % (args.base, name))
        except RuntimeError:
            other.append(name)
            continue
        a, b = srclex.lex(old, ext_of(name)), srclex.lex(new, ext_of(name))
        if a.failed or b.failed or a.loose or b.loose:
            other.append(name)
            continue
        left, right = srclex.code_lines(old, a), srclex.code_lines(new, b)
        kept = {new[c.start:c.end].strip() for c in b.comments}
        for c in a.comments:
            t = old[c.start:c.end].strip()
            if t not in kept and doubtful(old, c.start, c.end, ext_of(name)):
                look.append("%s:%d %s" % (name, srclex.Lines(old)(c.start), re.sub(r"\s+", " ", t)[:100]))
            if DIRECTIVE.search(t) and t not in kept:
                lost.append("%s:%d %s" % (name, srclex.Lines(old)(c.start), re.sub(r"\s+", " ", t)[:100]))
        if left == right:
            same += 1
            continue
        for n, (x, y) in enumerate(zip(left + [""], right + [""])):
            if x != y:
                different.append("%s\n    before: %s\n    after:  %s" % (name, x[:160], y[:160]))
                break
        else:
            different.append(name)
    print("%d changed files have the same code as %s without their comments" % (same, args.base))
    for line in different:
        print("code changed: " + line)
    for name in other:
        print("not compared, so read its diff: " + name)
    for line in look:
        print("removed text that may not be a comment, so look at it: " + line)
    for line in lost:
        print("directive or legal note removed: " + line)
    if different:
        sys.exit(1)


def main():
    parser = argparse.ArgumentParser(description="Comment inventory and checks for /slop-comments")
    sub = parser.add_subparsers(dest="command", required=True)
    p = sub.add_parser("inventory")
    p.add_argument("scope", nargs="*")
    p.add_argument("--base")
    p.add_argument("--out", required=True)
    p = sub.add_parser("split")
    p.add_argument("--dir", required=True)
    p.add_argument("--parts", type=int, required=True)
    p = sub.add_parser("check")
    p.add_argument("--dir", required=True)
    p = sub.add_parser("apply")
    p.add_argument("--dir", required=True)
    p.add_argument("--skip")
    p.add_argument("--dry-run", action="store_true")
    p = sub.add_parser("verify")
    p.add_argument("scope", nargs="*")
    p.add_argument("--base", default="HEAD")
    args = parser.parse_args()
    srclex.utf8_output()
    for ref in [getattr(args, "base", None)]:
        if ref and ref.startswith("-"):
            die("--base must be a commit or branch")
    try:
        {"inventory": inventory, "split": split, "check": check, "apply": apply, "verify": verify}[args.command](args)
    except (RuntimeError, OSError) as e:
        die(str(e))


if __name__ == "__main__":
    main()
