#!/usr/bin/env python3
"""List the places where a failure or a missing value can go unnoticed, for /slop-fallbacks.

    quiet.py [path|glob ...] [--only KINDS] [--limit N]

KINDS, separated by commas:
  empty    a catch or except that does nothing
  logged   one that only logs
  default  one that returns or sets a fixed value, or hands back what it was given
  unknown  a `default:` branch that returns a fixed value, or a log about an unknown value
  ignored  a promise or result whose error is thrown away, such as `.catch(() => {})`
  timer    a sleep or a short timer, which often stands in for a missing signal
  legacy   a comment or name that mentions old data, compatibility or a fallback

Every line is a lead, not a finding. Most quiet handlers are right, such as a guard around
localStorage or a parser that returns null. Tests are left out.

Python 3.8 or later, standard library only. Changes nothing.
"""

import argparse
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import srclex  # noqa: E402

KINDS = ["empty", "logged", "default", "unknown", "ignored", "timer", "legacy"]
LOG = r"(?<![\w.])(?:console|logger|log|logging|Log|slog|os_log|print|println|NSLog|Logger|_logger|_log|this\.log(?:ger)?|" \
      r"self\.log(?:ger)?|[\w.]*[lL]ogger)"
ARGS = r"\((?:[^()]|\((?:[^()]|\((?:[^()]|\([^()]*\))*\))*\))*\)"
LOG_CALL = re.compile(r"(?:await\s+)?" + LOG + r"(?:\??\.\w+)*\s*" + ARGS + r";?")
SHOWN = re.compile(r"\b(?:throw|raise|rethrow|panic|abort|reject|next|exit|fatalError)\b|toast|snackbar|[eE]rror\w*(?:\.value)?\s*=|"
                   r"set\w*Error|show\w*(?:Error|Message)|notify|alert\(|captureException|status\(\s*[45]|HTTPException|emit\(")
FIXED = re.compile(r"^(?:return\s*)?(?:[\w.]+\s*=\s*)?(?:null|undefined|None|nil|false|true|False|True|0|-1|\[\s*\]|\{\s*\}|"
                   r"\(\{\s*\}\)|'[^']*'|\"[^\"]*\"|``|new\s+\w+\(\)|\w+\[\]|\{[^{};]{0,80}\})?\s*;?$|^return\s+\w+\s*;?$")
UNKNOWN = re.compile(r"\bdefault\s*:\s*(?:\{\s*)?return\s+(?!null\b|undefined\b|nil\b|None\b|false\b|assert)[\w'\"-]+|"
                     r"\bcase\s+_\s*:\s*return\s+(?!None\b|False\b)\S+")
UNKNOWN_LOG = re.compile(r"(?i)" + LOG + r"(?:\??\.\w+)+\s*\(\s*[\"'`][^\"'`\n]*\b(?:unknown|unrecogni[sz]ed|unexpected|unsupported|missing)\b")
LEGACY = re.compile(r"(?i)\b(?:legacy|backwards?[- ]compat\w*|for compatibility|old (?:format|rows?|data|records?|clients?|"
                    r"tokens?|sessions?|versions?|shape|schema|field)|pre-migration|before the migration|during (?:the )?migration|"
                    r"no longer (?:sent|used|written|stored)|deprecated|just in case|should(?:n't| not| never) "
                    r"happen)\b")


def handlers(code, ext):
    """Yield (offset, body) for each error handler."""
    if ext in (".py", ".pyi"):
        for m in re.finditer(r"(?m)^([ \t]*)except\b[^\n]*:[ \t]*(\S[^\n]*)?$", code):
            if m[2]:
                yield m.start(), m[2]
                continue
            body, rest = [], code[m.end():].split("\n")[1:]
            for line in rest:
                if line.strip() and len(line) - len(line.lstrip()) <= len(m[1]):
                    break
                body.append(line)
            yield m.start(), "\n".join(body)
        return
    if ext == ".rb":
        for m in re.finditer(r"(?m)^([ \t]*)rescue\b[^\n]*\n(.*?)^\1(?:end|ensure|else|rescue)\b", code, re.S):
            yield m.start(), m[2]
        return
    if ext == ".go":
        for m in re.finditer(r"if\s+(?:[^{;\n]{0,300};\s*)?err\s*!=\s*nil\s*\{", code):
            yield m.start(), braces(code, m.end())
        return
    for m in re.finditer(r"(?<![.\w])catch\b\s*(?:\([^()\n]{0,200}\)|[^{(\n]{0,200}?)?\s*\{", code):
        yield m.start(), braces(code, m.end())


def braces(code, start):
    depth, i = 1, start
    while i < min(len(code), start + 4000) and depth:
        depth += (code[i] == "{") - (code[i] == "}")
        i += 1
    return code[start:i - 1]


def main():
    parser = argparse.ArgumentParser(description="Leads for hidden failures")
    parser.add_argument("scope", nargs="*")
    parser.add_argument("--only", default=",".join(KINDS))
    parser.add_argument("--limit", type=int, default=150)
    args = parser.parse_args()
    srclex.utf8_output()
    kinds = [k.strip() for k in args.only.split(",") if k.strip()]
    if set(kinds) - set(KINDS):
        sys.exit("quiet.py: --only takes " + ", ".join(KINDS))
    root = srclex.repo_root()
    try:
        srclex.check_scopes(root, args.scope)
    except RuntimeError as e:
        sys.exit("quiet.py: %s" % e)
    rows, total, files = {k: [] for k in KINDS}, 0, 0
    for path in srclex.list_files(root):
        ext = os.path.splitext(path)[1].lower()
        if ext not in srclex.SOURCE or ext in srclex.STYLE or srclex.is_test(path) or srclex.skip_reason(path) \
                or not srclex.in_scope(path, args.scope or ["all"]):
            continue
        text = srclex.read_text(root, path)
        if text is None or srclex.GENERATED.search(text[:2000]) or srclex.is_dense(text):
            continue
        files += 1
        lexed = srclex.lex(text, ext)
        code, line_of = srclex.strip_comments(text, lexed), srclex.Lines(text)
        words, code = code, srclex.blank_strings(code, lexed)  # a string that looks like code isn't code
        lines = text.split("\n")

        def add(kind, offset, note=""):
            line = line_of(offset)
            context = re.sub(r"\s+", " ", lines[line - 1].strip())[:110]
            rows[kind].append("%s:%d %s%s" % (path, line, context, note))

        for offset, body in handlers(code, ext):
            total += 1
            if SHOWN.search(body):
                continue
            rest = LOG_CALL.sub("", body).strip()
            rest = re.sub(r"^(?:pass|\.\.\.)$", "", rest)
            if not rest:
                add("logged" if body.strip() and body.strip() not in ("pass", "...") else "empty", offset)
            elif FIXED.match(re.sub(r"\s+", " ", rest)):
                add("default", offset, " -> " + re.sub(r"\s+", " ", rest)[:50])
        for m in [m for m in UNKNOWN.finditer(words) if code[m.start():m.start() + 4] == words[m.start():m.start() + 4]] + list(UNKNOWN_LOG.finditer(words)):
            # In a view, a default branch picks a label or a color.
            if ext in srclex.MARKUP | {".jsx", ".tsx"} and not re.match(LOG, m[0]):
                continue
            add("unknown", m.start(), " -> " + re.sub(r"\s+", " ", m[0].split(":", 1)[-1])[:70] if "return" in m[0] else "")
        for m in re.finditer(r"\.catch\(\s*(?:async\s*)?(?:\(?[^()=]*\)?|\(\s*\))\s*=>\s*(?:\{\s*\}|null|undefined|false|\[\s*\]|"
                             r"\(\s*\{\s*\}\s*\))\s*\)|\.catch\(\s*(?:noop|console\.\w+)\s*\)|\btry\?\s|,\s*_\s*:?=\s*\w[\w.]*\(|"
                             r"contextlib\.suppress\(|2>\s*/dev/null|\|\|\s*true\b|\.unwrap_or_default\(\)|\.ok\(\);", code):
            if m[0].startswith(",") and ext != ".go" or m[0].startswith("try?") and ext != ".swift" \
                    or m[0][:2] in ("2>", "||") and ext not in (".sh", ".bash", ".zsh"):
                continue
            add("ignored", m.start())
        for m in re.finditer(r"\bsetTimeout\(|\b(?:time\.)?sleep\(|\bTask\.sleep\(|\basyncAfter\(|\bThread\.sleep\(|\bdelay\(|"
                             r"(?m:^)\s*sleep\s+\d", code):
            tail = code[m.start():m.start() + 600]
            wait = re.search(r",\s*(\d[\d_]*)\s*\)", tail)
            if wait and int(wait[1].replace("_", "")) > 10000:
                continue
            add("timer", m.start(), " (%s ms)" % wait[1] if wait and "setTimeout" in m[0] else "")
        seen = set()
        for c in lexed.comments:
            m = LEGACY.search(text, c.start, c.end)
            if m and line_of(m.start()) not in seen:
                seen.add(line_of(m.start()))
                add("legacy", m.start())
        for m in re.finditer(r"\b\w*(?:[lL]egacy|LEGACY|[dD]eprecated)\w*", code):
            if line_of(m.start()) not in seen:
                seen.add(line_of(m.start()))
                add("legacy", m.start())
    print("%d error handlers in %d files. Leads, not findings: most quiet handlers are right." % (total, files))
    for kind in KINDS:
        if kind not in kinds:
            continue
        print("\n## %s (%d)" % (kind, len(rows[kind])))
        in_file, held = {}, {}
        for row in rows[kind][:args.limit]:
            name = row.split(":", 1)[0]
            in_file[name] = in_file.get(name, 0) + 1
            if kind == "legacy" and in_file[name] > 4 and not args.scope:
                held[name] = held.get(name, 0) + 1
                continue
            print(row)
        for name, n in held.items():
            print("%s: %d more lines" % (name, n))
        if len(rows[kind]) > args.limit:
            print("and %d more: raise --limit, or narrow the path" % (len(rows[kind]) - args.limit))


if __name__ == "__main__":
    main()
