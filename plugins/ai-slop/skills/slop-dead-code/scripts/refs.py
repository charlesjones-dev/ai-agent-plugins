#!/usr/bin/env python3
"""List names, files, packages and settings that nothing seems to use, for /slop-dead-code.

    refs.py [path|glob ...] [--only KINDS] [--json] [--limit N]

It counts where each name occurs in the repo's code, with comments removed. A name that
occurs only where it is defined is a candidate. Then it takes the candidates' own code
out and counts again, so code that only dead code uses shows up in a later wave.

KINDS, separated by commas: file, component, symbol, member, route, prop, css, env, package.

Every line is a lead, not a finding. A name search can't see code that a framework,
a string, reflection or another repo reaches, and it misses a dead name that something
else also uses. Paths narrow what is listed. The whole repo is always searched.

Python 3.8 or later, standard library only. Changes nothing.
"""

import argparse
import bisect
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import srclex  # noqa: E402

KINDS = ["file", "component", "symbol", "member", "route", "prop", "css", "env", "package"]
TEXT = {".json", ".jsonc", ".yml", ".yaml", ".toml", ".xml", ".plist", ".graphql", ".gql", ".mdx", ".svg",
        ".storyboard", ".xib", ".cshtml", ".razor", ".erb", ".ejs", ".hbs", ".twig", ".liquid", ".pug", ".j2",
        ".ini", ".cfg", ".conf", ".properties", ".mod", ".pbxproj", ".bat", ".cmd", ".mk"}
DOCS = {".md", ".txt", ".rst", ".adoc"}
IDENT = re.compile(r"[A-Za-z_$][\w$]*")

# Files that something other than an import reaches: by folder, by name, or as an entry point.
ROUTED = re.compile(
    r"(?:^|/)(?:pages|routes|api|app|middleware|plugins|layouts|crons?|jobs|tasks|commands|migrations?|seeders?|"
    r"seeds|scripts|bin|tools|hooks|handlers|functions|views|templates|templatetags|management|public|static|"
    r"content|\.github|config)/")
ENTRY = re.compile(
    r"^(?:index|main|app|server|entry|worker|cli|setup|conftest|manage|wsgi|asgi|settings|urls|admin|apps|models|"
    r"__init__|__main__|mod|lib|build|root|error|loading|layout|page|route|middleware|instrumentation|sw|"
    r"service-worker|package|global|environment|reset|types?|env)\b|\.config$|\.setup$|rc$|^\.|^_", re.I)
# Names that a framework or a language calls.
CALLED = re.compile(
    r"^(?:__\w+__|main|init|constructor|render|setup|teardown|setUp|tearDown|default|data|loader|action|meta|"
    r"links|headers|metadata|generateMetadata|generateStaticParams|getServerSideProps|getStaticProps|"
    r"getStaticPaths|getInitialProps|revalidate|dynamic|runtime|config|handler|handle|fetch|scheduled|queue|"
    r"GET|POST|PUT|PATCH|DELETE|HEAD|OPTIONS|load|actions|prerender|ssr|csr|up|down|run|execute|toString|toJSON|"
    r"equals|hashCode|description|body|makeBody|previews|connectedCallback|disconnectedCallback|webSocket\w+|alarm|(?:before)?(?:[Uu]n)?[Mm]ount(?:ed)?|(?:before)?[Uu]pdate(?:d)?|"
    r"attributeChangedCallback|componentDid\w+|componentWillUnmount|shouldComponentUpdate|getDerivedStateFrom\w+|"
    r"ng[A-Z]\w+|on[A-Z]\w*|application\w*|viewDid\w+|viewWill\w+|String|Error|Len|Less|Swap|ServeHTTP|Test\w*|"
    r"Benchmark\w*|Example\w*|visit_\w+|test_\w+|do_[A-Z]+|save|clean|get_queryset|get_context_data)$")
NOT_NAMES = {"if", "for", "while", "switch", "catch", "function", "return", "with", "do", "else", "try", "super",
             "async", "await", "new", "typeof", "get", "set", "static", "where", "guard", "elif", "except"}
# Packages that tools use without naming them in code.
TOOLS = re.compile(
    r"^@types/|^@?(?:typescript|eslint|prettier|vite|vitest|jest|webpack|babel|postcss|autoprefixer|tailwindcss|"
    r"turbo|nx|husky|lint-staged|rimraf|cross-env|nodemon|tsx|ts-node|vue-tsc|stylelint|playwright|cypress|c8|nyc|"
    r"esbuild|swc|sass|wrangler|semantic-release|commitlint|changesets|rollup|parcel|concurrently|dotenv-cli|"
    r"npm-run-all|patch-package|tslib|core-js|jsdom|happy-dom)\b|plugin|preset|loader$|-cli$|/(?:schema|coverage-|ui$)")


def ext_of(path):
    return os.path.splitext(path)[1].lower()


def stem(path):
    return os.path.basename(path).split(".")[0]


def pascal(name):
    return re.sub(r"(?:^|[-_.\s])(\w)", lambda m: m[1].upper(), name)


def kebab(name):
    return re.sub(r"(?<=[a-z0-9])(?=[A-Z])|(?<=[A-Z])(?=[A-Z][a-z])", "-", name).replace("_", "-").lower()


def body_end(code, start):
    """The end of the definition that starts at `start`: its braces, or its indented lines."""
    line = code.find("\n", start)
    line = len(code) if line < 0 else line
    brace = re.compile(r"[^;{}]{0,1500}\{").match(code, start)
    if brace:
        depth, i = 0, brace.end() - 1
        while i < len(code):
            if code[i] == "{":
                depth += 1
            elif code[i] == "}":
                depth -= 1
                if not depth:
                    return i + 1
            i += 1
        return len(code)
    return line


def python_end(code, start):
    head = code.rfind("\n", 0, start) + 1
    indent = len(code[head:start]) - len(code[head:start].lstrip())
    i = code.find("\n", start)
    while 0 <= i < len(code) - 1:
        nxt = code.find("\n", i + 1)
        line = code[i + 1:nxt if nxt > 0 else len(code)]
        if line.strip() and len(line) - len(line.lstrip()) <= indent and not line.lstrip().startswith((")", "]")):
            return i + 1
        if nxt < 0:
            break
        i = nxt
    return len(code)


def definitions(path, ext, code):
    """Yield (kind, name, start, end, hint) for what this file defines."""
    found, taken = [], set()
    if srclex.is_dense(code):
        return found

    def add(kind, name, start, end, hint=""):
        if name in NOT_NAMES or (name, start) in taken or len(name) < 3:
            return
        taken.add((name, start))
        found.append((kind, name, start, end, hint))

    if ext in srclex.JS or ext in (".vue", ".svelte", ".astro"):
        for m in re.finditer(r"(?:^|(?<=[\n;}]))[ \t]*(export\s+(?:default\s+)?)?(?:declare\s+)?(?:async\s+)?"
                             r"(function\*?|const|let|var|class|abstract\s+class|type|interface|(?:const\s+)?enum)"
                             r"\s+([A-Za-z_$][\w$]*)", code):
            top = m.start() == 0 or code[m.start()] not in " \t"
            word = m[2].split()[-1]
            if not m[1] and not (top and word in ("function", "function*", "class", "const")):
                continue
            end = body_end(code, m.end())
            if word in ("const", "let", "var", "type"):
                line = code.find("\n", m.end())
                line = len(code) if line < 0 else line
                first = code[m.end():line]
                end = end if re.search(r"[{(\[]\s*$|=>\s*$|=\s*$", first) else line
            add("symbol", m[3], m.start(3), end, "default export" if m[1] and "default" in m[1] else "")
        if ext in srclex.JS:
            for m in re.finditer(r"(?m)^([ \t]+)(?:(?:public|private|protected|static|override|readonly|async|get|set)"
                                 r"\s+)*(#?[A-Za-z_$][\w$]*)\s*(?:<[^>\n]*>)?\((?:[^();]|\((?:[^();]|\([^();]*\))*\))*\)"
                                 r"\s*(?::\s*[^;{}=\n]+)?\{", code):
                add("member", m[2].lstrip("#"), m.start(2), body_end(code, m.end(2)))
            for m in re.finditer(r"(?m)^([ \t]+)([A-Za-z_$][\w$]*)\s*[:=]\s*(?:async\s*)?(?:function\b|\([^()\n]*\)\s*=>|"
                                 r"[A-Za-z_$][\w$]*\s*=>)", code):
                if not re.search(r"(?:const|let|var)\s+$", code[max(0, m.start(2) - 8):m.start(2)]):
                    add("member", m[2], m.start(2), body_end(code, m.end(2)))
        if ext == ".vue":
            for m in re.finditer(r"defineProps\s*(?:<\s*\{(.*?)\}\s*>\s*\(|\(\s*\{(.*?)\}\s*\)|\(\s*\[(.*?)\]\s*\))", code, re.S):
                group = 1 if m[1] is not None else 2 if m[2] is not None else 3
                names = re.finditer(r"['\"](\w+)['\"]" if group == 3 else r"(?m)^\s*([A-Za-z_]\w*)\??\s*:", m[group])
                for n in names:
                    outer = m[group][:n.start(1)]
                    if outer.count("{") == outer.count("}"):
                        add("prop", n[1], m.start(group) + n.start(1), m.start(group) + n.end(1))
    elif ext in (".py", ".pyi"):
        for m in re.finditer(r"(?m)^([ \t]*)(?:async\s+)?(def|class)\s+(\w+)", code):
            before = code[:m.start()].rstrip().rsplit("\n", 1)[-1].strip()
            hint = "decorated" if before.startswith("@") or (before.endswith(")") and "@" in code[max(0, m.start() - 400):m.start()]
                                                              and re.search(r"(?m)^\s*@\w[\s\S]*\)\s*$", code[max(0, m.start() - 400):m.start()])) else ""
            add("member" if m[1] else "symbol", m[3], m.start(3), python_end(code, m.start(2)), hint)
        for m in re.finditer(r"(?m)^([A-Z][A-Z0-9_]{2,})\s*(?::[^=\n]+)?=", code):
            add("symbol", m[1], m.start(1), code.find("\n", m.end()) if "\n" in code[m.end():] else len(code))
    elif ext == ".go":
        for m in re.finditer(r"(?m)^func\s+(\([^)]*\)\s*)?(\w+)|^type\s+(\w+)", code):
            g = 2 if m[2] else 3
            add("member" if m[1] else "symbol", m[g], m.start(g), body_end(code, m.end()))
    elif ext in (".swift", ".kt", ".kts", ".rs", ".dart", ".scala"):
        for m in re.finditer(r"(?m)^([ \t]*)((?:@\w+(?:\([^)\n]*\))?\s+)*)((?:[a-z]+(?:\([\w ]+\))?\s+)*?)"
                             r"(func|fun|fn|def|class|struct|enum|protocol|interface|trait|object|typealias|actor)\s+"
                             r"(?:<[^>\n]*>\s*)?(?:[A-Za-z_]\w*\.)?([A-Za-z_]\w*)", code):
            hint = "decorated" if m[2] or re.search(r"(?:@\w+|#\[[^\]]*\])[^\n]*\n\s*$", code[max(0, m.start() - 200):m.start()]) \
                or "override" in m[3] else ""
            add("member" if m[1] else "symbol", m[5], m.start(5), body_end(code, m.end()), hint)
    elif ext in (".java", ".cs"):
        for m in re.finditer(r"(?m)^([ \t]*)((?:(?:public|private|protected|internal|static|final|abstract|sealed|async|"
                             r"virtual|override|partial|readonly|synchronized)\s+)+)(?:(class|interface|enum|record|struct)"
                             r"\s+(\w+)|[\w<>\[\],.? ]+?\s+(\w+)\s*\()", code):
            hint = "decorated" if re.search(r"(?:@\w+|\[\w)[^\n]*\n\s*$", code[max(0, m.start() - 200):m.start()]) \
                or "override" in m[2] else ""
            g = 4 if m[3] else 5
            add("symbol" if m[3] else "member", m[g], m.start(g), body_end(code, m.end()), hint)
    elif ext == ".php":
        for m in re.finditer(r"(?m)^([ \t]*)(?:(?:abstract|final|public|private|protected|static|readonly)\s+)*"
                             r"(function|class|interface|trait|enum)\s+&?(\w+)", code):
            add("member" if m[1] and m[2] == "function" else "symbol", m[3], m.start(3), body_end(code, m.end()))
    elif ext == ".rb":
        for m in re.finditer(r"(?m)^([ \t]*)(def|class|module)\s+(?:self\.)?([A-Za-z_]\w*[?!]?)", code):
            stop = re.compile(r"(?m)^" + m[1] + r"end\b").search(code, m.end())
            add("member" if m[2] == "def" else "symbol", m[3].rstrip("?!"), m.start(3), stop.end() if stop else m.end())
    if ext in srclex.STYLE or ext in (".vue", ".svelte", ".html", ".astro"):
        sheet = code
        if ext not in srclex.STYLE:
            sheet = re.sub(r"(?is)(<style\b[^>]*>)(.*?)(?=</style)|[^\n]", lambda m: " " * len(m[1]) + m[2] if m[1] else " ", code)
        for m in re.finditer(r"\.(-?[A-Za-z_][\w-]*)(?=[^{};\"']{0,300}\{)", sheet):
            add("css", m[1], m.start(1), m.end(1))
    return found


class Repo:
    """Every code and config file, with where each name occurs. Each file is read once."""

    def __init__(self, root):
        self.root, self.code, self.raw = root, {}, {}
        self.docs = Counter()  # how many docs hold each word
        for path in srclex.list_files(root):
            ext, base = ext_of(path), os.path.basename(path)
            named = base in ("Dockerfile", "Makefile", "Procfile", "Gemfile", "Podfile", "Rakefile") or base.startswith(".")
            if srclex.skip_reason(path) or base in ("package-lock.json", "npm-shrinkwrap.json") \
                    or base.endswith((".lock", "-lock.yaml", ".sum")):
                continue
            if ext not in srclex.SOURCE and ext not in TEXT and ext not in DOCS and not named:
                continue
            text = srclex.read_text(root, path)
            if text is None:
                continue
            if ext in DOCS or (ext in TEXT and re.search(r"(?:^|/)(?:docs?|audits?|reports?)/", path)):
                self.docs.update(set(re.findall(r"[\w$.@/-]*\w", text)) | set(IDENT.findall(text)))
                continue
            self.raw[path] = text
            self.code[path] = srclex.strip_comments(text, srclex.lex(text, ext)) if ext in srclex.SOURCE else text
        self.prod = {p: c for p, c in self.code.items() if not srclex.is_test(p)}
        self.test_names, self.quoted = set(), set()
        self.uses, self.offsets, self.names = defaultdict(list), {}, {}
        self.removed = defaultdict(set)
        self.words, self.tags, self.specs, self.globs = {}, {}, {}, {}
        self.main_export = {}
        for path, code in self.code.items():
            self.quoted.update(re.findall(r"[\"'`.]([A-Za-z_$][\w$]{3,})[\"'`]", code))
            if path not in self.prod:
                self.test_names.update(IDENT.findall(code))
                continue
            whole = re.search(r"(?m)^(?:module\.exports\s*=|export\s+default)\s+(\w+)\s*;?\s*$", code)
            if whole:
                self.main_export[path] = whole[1]
            # A name in an export list is passed on, not used.
            lists = [m.span() for m in re.finditer(r"module\.exports\s*=\s*(?:\{[^{}]*\}|\w+\s*;?\s*$)|"
                                                   r"export\s+default\s+\w+\s*;?\s*$|export\s+(?:type\s+)?\{[^{}]*\}|"
                                                   r"__all__\s*=\s*[\[(][^\])]*[\])]", code, re.M)]
            offsets, names, k = [], [], 0
            for m in IDENT.finditer(code):
                at = m.start()
                while k < len(lists) and lists[k][1] <= at:
                    k += 1
                if k < len(lists) and lists[k][0] <= at:
                    continue
                offsets.append(at)
                names.append(m[0])
                self.uses[m[0]].append((path, at))
            self.offsets[path], self.names[path] = offsets, names
            self.words[path] = set(re.findall(r"[\w$-]+", code))
            self.tags[path] = set(re.findall(r"<([A-Za-z][\w.-]*)", code)) | set(re.findall(
                r"(?:resolveComponent\(|\bis=|import\(|\bimport\s+|component\()\s*[\"'{]*\s*(\w+)", code))
            specs, globs = set(), []
            for x in re.findall(r"[\"'`(]([^\"'`()\n]{1,200})[\"'`)]", code):
                if "/" in x or x.startswith("."):
                    last = x.split("?")[0].rstrip("/").split("/")[-1]
                    specs |= {last, re.sub(r"\.\w{1,6}$", "", last)}
                    if "*" in x:
                        globs.append(x)
            self.specs[path] = specs
            self.globs[path] = globs if re.search(r"glob|content|include|entr|pattern", code) else []

    def remove(self, path, start, end):
        """Stop counting the names in this range, so what only it used shows up next."""
        offsets = self.offsets.get(path, [])
        for i in range(bisect.bisect_left(offsets, start), bisect.bisect_left(offsets, end)):
            self.removed[self.names[path][i]].add((path, offsets[i]))

    def used(self, name, group):
        """True when the name occurs outside the bodies of its own definitions."""
        gone = self.removed.get(name, ())
        for use in self.uses.get(name, ()):
            if use not in gone and not any(use[0] == d["file"] and d["start"] <= use[1] < d["end"] for d in group):
                return True
        return False


def component_names(path):
    """The names a component can have: (any mention counts, only a tag or import counts)."""
    inner = path.split("components/")[-1].rsplit(".", 1)[0].split("/")
    if inner[-1].lower() == "index" and len(inner) > 1:
        inner.pop()
    base = pascal(inner[-1])
    full = {pascal("-".join(inner[i:-1])) + base for i in range(len(inner) - 1)}
    tags = {base} | full
    # A one-word name such as Card also occurs as an ordinary word.
    sure = {n for n in tags if len(re.findall(r"[A-Z]", n)) > 1}
    spread = lambda names: names | {"Lazy" + n for n in names} | {kebab(n) for n in names} | {"lazy-" + kebab(n) for n in names}  # noqa: E731
    # The kebab form of a one-word name can be an HTML tag, such as <header>.
    return spread(sure), {t for t in spread(tags) if t[0].isupper() or "-" in t}


def main():
    parser = argparse.ArgumentParser(description="Leads for dead code")
    parser.add_argument("scope", nargs="*")
    parser.add_argument("--only", default=",".join(KINDS))
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--limit", type=int, default=400)
    args = parser.parse_args()
    srclex.utf8_output()
    kinds = [k.strip() for k in args.only.split(",") if k.strip()]
    if set(kinds) - set(KINDS):
        sys.exit("refs.py: --only takes " + ", ".join(KINDS))
    root = srclex.repo_root()
    try:
        srclex.check_scopes(root, args.scope)
    except RuntimeError as e:
        sys.exit("refs.py: %s" % e)
    repo = Repo(root)
    sources = [p for p in repo.prod if ext_of(p) in srclex.SOURCE]
    defs, by_name = [], defaultdict(list)
    for path in sources:
        base = os.path.basename(path)
        for kind, name, start, end, hint in definitions(path, ext_of(path), repo.code[path]):
            # A build tool calls what its config file defines, and a runtime calls what an entry file exports.
            if kind in ("symbol", "member") and (re.search(r"\.config\.\w+$", base) or (
                    kind == "symbol" and re.match(r"(?:main|entry|server|worker)[.-]", base))):
                continue
            d = dict(kind=kind, name=name, file=path, start=start, end=max(end, start + len(name)), hint=hint)
            defs.append(d)
            if kind in ("symbol", "member"):
                by_name[name].append(d)
    exported = defaultdict(set)
    for d in defs:
        if d["kind"] == "symbol":
            exported[d["file"]].add(d["name"])
    leads, seen, gone = [], set(), set()

    def report(wave, kind, name, path, line, size, note):
        if (kind, name, path) in seen:
            return
        seen.add((kind, name, path))
        docs = repo.docs[name]
        notes = [n for n in (note, "tests use it" if name in repo.test_names else "",
                             "%d docs name it" % docs if docs else "") if n]
        leads.append(dict(wave=wave, kind=kind, name=name, file=path, line=line, lines=size, note=", ".join(notes)))

    def imported(path):
        """True when a live file names this file's path. It can import the main export under any name."""
        whole = os.path.splitext(os.path.basename(path))[0]
        folder = os.path.dirname(path).split("/")[-1] if whole == "index" else whole
        return any({whole, folder, os.path.basename(path)} & repo.specs[p] for p in repo.prod if p != path and p not in gone)

    for wave in range(1, 7):
        before = len(leads)
        if "component" in kinds or "file" in kinds:
            unused_files(repo, kinds, sources, exported, gone, wave, report)
        for name, group in by_name.items():
            if CALLED.match(name) or repo.used(name, group):
                continue
            for d in group:
                if d["kind"] not in kinds or d["file"] in gone:
                    continue
                if repo.main_export.get(d["file"]) == name and imported(d["file"]):
                    continue
                note = ", ".join(n for n in (d["hint"], "also occurs in a string" if name in repo.quoted else "",
                                             "%d definitions" % len(group) if len(group) > 1 else "") if n)
                code = repo.code[d["file"]]
                report(wave, d["kind"], name, d["file"], code.count("\n", 0, d["start"]) + 1,
                       code.count("\n", d["start"], d["end"]) + 1, note)
        fresh = leads[before:]
        if wave == 1:
            extras(repo, kinds, defs, report)
        if not fresh:
            break
        # Take the new leads' own code out, then look again.
        for lead in fresh:
            if lead["kind"] in ("component", "file"):
                gone.add(lead["file"])
                repo.remove(lead["file"], 0, len(repo.code[lead["file"]]))
            elif "decorated" not in lead["note"]:
                for d in by_name[lead["name"]]:
                    if d["file"] == lead["file"]:
                        repo.remove(d["file"], d["start"], d["end"])
    shown = [x for x in leads if srclex.in_scope(x["file"], args.scope or ["all"])]
    if args.json:
        print(json.dumps(shown, indent=1))
        return
    print("searched %d code and config files (%d of them tests). Leads, not findings: check each one."
          % (len(repo.code), len(repo.code) - len(repo.prod)))
    for kind in KINDS:
        if kind not in kinds:
            continue
        rows = [x for x in shown if x["kind"] == kind]
        size = "" if kind in ("route", "prop", "css", "env", "package") else ", %d lines" % sum(x["lines"] for x in rows)
        print("\n## %s (%d leads%s)" % (kind, len(rows), size))
        for x in sorted(rows, key=lambda x: (x["wave"], -x["lines"], x["file"], x["line"]))[:args.limit]:
            print("%s:%d %s%s%s%s" % (x["file"], x["line"], x["name"], ", %d lines" % x["lines"] if size else "",
                                      ", wave %d" % x["wave"] if x["wave"] > 1 else "",
                                      " (%s)" % x["note"] if x["note"] else ""))
        if len(rows) > args.limit:
            print("and %d more: raise --limit" % (len(rows) - args.limit))


def unused_files(repo, kinds, sources, exported, gone, wave, report):
    """Components and other files that nothing imports, links or names."""
    words, tags, specs, globs = defaultdict(set), defaultdict(set), defaultdict(set), []
    for path in repo.prod:
        if path in gone:
            continue
        for table, have in ((words, repo.words[path]), (tags, repo.tags[path]), (specs, repo.specs[path])):
            for w in have:
                table[w].add(path)
        globs += repo.globs[path]
    for path in sources:
        ext, base = ext_of(path), os.path.basename(path)
        name, folder = stem(path), os.path.dirname(path).split("/")[-1]
        if path in gone or ext in (".sql", ".html", ".htm") or base.endswith(".d.ts"):
            continue
        lines = repo.raw[path].count("\n") + 1
        if re.search(r"(?:^|/)components/", path) and (
                ext in (".vue", ".svelte", ".astro") or (ext in (".jsx", ".tsx") and name[:1].isupper())):
            if "component" in kinds:
                mention, tag = component_names(path)
                users = set().union(*(words[n] for n in mention), *(tags[n] for n in tag), specs[base], specs[name])
                if not users - {path}:
                    report(wave, "component", name, path, 1, lines, "")
            continue
        if "file" not in kinds or ENTRY.search(os.path.splitext(base)[0]) or \
                (ROUTED.search("/" + path) and ext not in srclex.STYLE):
            continue
        if ext in (".go", ".java", ".cs", ".swift", ".kt", ".kts", ".rs", ".c", ".h", ".cpp", ".m", ".mm", ".tf", ".rb", ".php"):
            continue  # compiled or loaded as a set, so a file name says nothing
        # `billing.examples.js` isn't `billing`, but `Map.client.vue` is `Map`.
        whole = os.path.splitext(base)[0]
        platform = re.fullmatch(r"[^.]+\.(?:client|server|web|native|ios|android|module|global)", whole)
        users = specs[whole] | specs[base] | (specs[name] if platform else set())
        if ext in (".py", ".pyi", ".sh", ".ps1"):
            users = users | words[name]
        auto = re.search(r"(?:^|/)(?:composables|utils|stores|components|shared)/", path)
        if auto and not users - {path}:  # auto-imported folders: look for the names it exports
            users = {p for n in exported[path] | {name, pascal(name)} for p, at in repo.uses.get(n, ())
                     if (p, at) not in repo.removed.get(n, ())}
        if not users - {path} and not any(folder and folder in g for g in globs):
            report(wave, "file", base, path, 1, lines, "in a folder some frameworks import by themselves" if auto else "")


def parents(code, at):
    """The keys of the objects around an offset, innermost first."""
    found, depth, i = [], 0, at - 1
    while i > 0 and len(found) < 3 and at - i < 20000:
        if code[i] == "}":
            depth += 1
        elif code[i] == "{":
            if depth:
                depth -= 1
            else:
                m = re.search(r"([A-Za-z_]\w*)\s*:\s*$", code[max(0, i - 80):i])
                if not m:
                    break
                found.append(m[1])
        i -= 1
    return found


def routes(repo, report):
    """API routes whose path no string elsewhere in the code names."""
    declared = []
    for path, code in repo.prod.items():
        if ext_of(path) not in srclex.SOURCE:
            continue
        m = re.search(r"(?:^|/)(?:server/api|server/routes|pages/api|app/api|routes/api)/(.+)\.\w+$", path)
        if m:
            parts = [x for x in re.sub(r"/?\b(?:route|index|\+server)$", "", re.sub(r"\.(?:get|post|put|patch|delete|head)$", "", m[1])).split("/") if x]
            declared.append((path, 1, "/" + "/".join(parts)))
        elif re.search(r"(?:express|fastify|hono|koa|flask|fastapi|[rR]outer|gin\b|chi\b|echo\b)", code):
            for r in re.finditer(r"(?:\b(?:app|router|\w*[rR]outer|api|server|r|e|bp|blueprint)|@\w+)\.(?:get|post|put|patch|delete|route|"
                                 r"GET|POST|PUT|PATCH|DELETE)\(\s*[\"'`](/[^\"'`\s]*)[\"'`]", code):
                declared.append((path, code.count("\n", 0, r.start()) + 1, r[1]))
    if not declared:
        return
    named = defaultdict(set)
    for path, code in repo.prod.items():
        for text in re.findall(r"[\"'`]([^\"'`\n]*/[^\"'`\n]*)[\"'`]", re.sub(r"\$\{[^{}]*\}", "*", code)):
            for part in re.split(r"[/?#]", text):
                named[re.sub(r"\.(?:get|post|put|patch|delete)$", "", part)].add(path)
    for path, line, url in declared:
        fixed = [x for x in url.split("/") if x and not re.match(r"[:\[{<*$]", x)]
        if fixed and not re.search(r"webhook|callback|cron|health|oauth", url) and not named[fixed[-1]] - {path}:
            report(1, "route", url, path, line, 1, "no other file names this path; another client may call it")


def extras(repo, kinds, defs, report):
    """Props, CSS classes, settings and packages. These don't chain, so one pass is enough."""
    if "prop" in kinds:
        passed = defaultdict(set)
        for path, code in repo.prod.items():
            for w in re.findall(r"(?<![\w-])([\w-]+)(?=\s*(?:=(?!=)|:))", code):
                passed[w].add(path)
            for w in re.findall(r"(?<=[\s:])([a-z][\w-]*)(?=[\s/>])", code) if ext_of(path) in srclex.MARKUP | srclex.JSX else ():
                passed[w].add(path)  # a bare attribute, such as `<Panel compact>`
        for d in (d for d in defs if d["kind"] == "prop"):
            if not (passed[d["name"]] | passed[kebab(d["name"])]) - {d["file"]}:
                code = repo.code[d["file"]]
                report(1, "prop", d["name"], d["file"], code.count("\n", 0, d["start"]) + 1, 1, "no caller passes it")
    if "css" in kinds:
        words, prefixes = set(), set()
        for path, code in repo.prod.items():
            ext = ext_of(path)
            if ext in srclex.STYLE:
                continue
            if ext in (".vue", ".svelte", ".html", ".astro"):
                code = re.sub(r"(?is)<style\b.*?</style\s*>", " ", code)
            words.update(re.findall(r"[\w-]+", code))
            prefixes.update(re.findall(r"(?<![\w-])([A-Za-z][\w-]*-)(?=\$?\{|['\"`]\s*\+|%s)", code))
        done = set()
        for d in (d for d in defs if d["kind"] == "css"):
            if d["name"] in words or (d["name"], d["file"]) in done:
                continue
            done.add((d["name"], d["file"]))
            code = repo.code[d["file"]]
            built = next((p for p in sorted(prefixes) if d["name"].startswith(p)), None)
            library = re.match(r"(?:is|has|js|router-link|v|nuxt|swiper|ql|fc|leaflet|mapbox|hljs|token|shiki|dark|light|"
                               r"no-js|active|open|show|fade|slide)(?:-|$)|.*-(?:enter|leave|move|appear)(?:-|$)", d["name"])
            note = "code builds names that start with " + built if built else \
                "looks like a library, state or transition class" if library else ""
            report(1, "css", "." + d["name"], d["file"], code.count("\n", 0, d["start"]) + 1, 1, note)
    if "route" in kinds:
        routes(repo, report)
    if "env" in kinds:
        env = re.compile(r"(?:^|/)\.env[\w.-]*(?:example|sample|template|dist)$|(?:^|/)(?:example|sample)\.env$")
        flat = "\n".join(re.sub(r"[_\W]", "", c).lower() for p, c in repo.code.items() if not re.search(r"(?:^|/)\.env", p))
        for path, text in repo.raw.items():
            if not env.search(path):
                continue
            for m in re.finditer(r"(?m)^[ \t]*#?[ \t]*(?:export )?([A-Z][A-Z0-9_]{2,})=", text):
                name, line = m[1], text.count("\n", 0, m.start()) + 1
                plain = re.sub(r"^(?:NUXT_PUBLIC_|NEXT_PUBLIC_|NUXT_|VITE_|REACT_APP_|EXPO_PUBLIC_|PUBLIC_)", "", name)
                if plain.replace("_", "").lower() not in flat:
                    report(1, "env", name, path, line, 1, "nothing reads it")
                    continue
                for p in {p for p, _ in repo.uses.get(name, ())}:  # read once, into a setting nothing uses
                    hit = re.search(r"([A-Za-z_]\w*)\s*:[^\n]*?\b" + name + r"\b", repo.code[p])
                    keys = [hit[1]] + parents(repo.code[p], hit.start()) if hit else []
                    dead = next((k for k in keys if k != name and len(repo.uses.get(k, ())) <= 1), None)
                    if dead:
                        report(1, "env", name, path, line, 1, "read into `%s` in %s, which nothing uses" % (dead, p))
                        break
    if "package" in kinds:
        named, scripts = set(), {}
        for path, code in repo.code.items():
            if os.path.basename(path) != "package.json":
                for x in re.findall(r"[\"'`]((?:@[\w.-]+/)?[\w.-]+)(?:/[^\"'`\n]*)?[\"'`]", code):
                    named.add(x)
        for path, text in repo.raw.items():
            if os.path.basename(path) != "package.json":
                continue
            try:
                manifest = json.loads(text)
            except ValueError:
                continue
            if not isinstance(manifest, dict):
                continue
            scripts = set(re.findall(r"[\w-]+", json.dumps(manifest.get("scripts", {}))))
            for group in ("dependencies", "devDependencies", "optionalDependencies"):
                for name in manifest[group] if isinstance(manifest.get(group), dict) else ():
                    if name in named or name.split("/")[-1] in scripts or TOOLS.search(name):
                        continue
                    report(1, "package", name, path, text[:max(0, text.find('"%s"' % name))].count("\n") + 1, 1, group)


if __name__ == "__main__":
    main()
