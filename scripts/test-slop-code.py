#!/usr/bin/env python3
"""Run the scripts that ai-slop's code skills ship against small sample projects.

Run from the repository root:

    python3 scripts/test-slop-code.py

- srclex.py finds comments in 20 languages and isn't fooled by strings, templates,
  regular expressions, JSX text, heredocs and URLs.
- comments.py (/slop-comments) inventories, splits, checks, applies and verifies, keeps
  tool directives in view, and refuses a file that changed or an edit that touches code.
- refs.py (/slop-dead-code) finds unused files, components, functions, props, settings and
  packages, follows chains of dead code, and leaves used code alone.
- copies.py (/slop-copies and /slop-wiring) finds lists and constants that differ.
- quiet.py (/slop-fallbacks) sorts error handlers into quiet and visible ones.
- Every script survives deeply nested and very long input, and stays fast on it.
- Each skill states the evidence rule, and links the rules file and script it ships.

Exits 1 and lists every failure. Standard library only. Needs git.
"""

import hashlib
import json
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "plugins" / "ai-slop" / "skills"
sys.path.insert(0, str(SKILLS / "slop-comments" / "scripts"))
sys.dont_write_bytecode = True
import srclex  # noqa: E402

failures = []
passed = 0


def check(name, ok, detail=""):
    global passed
    if ok:
        passed += 1
    else:
        failures.append(name + (": " + str(detail)[:700] if detail != "" else ""))


# (name, extension, source, the comments that must be found, in order)
LEXER = [
    ("js strings", ".js", "const a = 'x // no'; // yes\nconst b = \"/* no */\"; /* yes 2 */\n", ["// yes", "/* yes 2 */"]),
    ("js template", ".ts", "const a = `// no ${b /* yes */ + `/* no */`} // no`; // end\n", ["/* yes */", "// end"]),
    ("js regex", ".js", "const r = /\\/\\/[/*]/g; // yes\nconst d = a / b; // two\nif (x) return /'/.test(y); // three\n",
     ["// yes", "// two", "// three"]),
    ("js url", ".js", "fetch('https://example.com/a'); // yes\n", ["// yes"]),
    ("js division after paren", ".ts", "const p = (a + b) / 2; // half\nconst q = arr[0] / 2; // q\n", ["// half", "// q"]),
    ("jsx text", ".tsx", "const A = () => (\n  <p title=\"// no\">see https://example.com don't // text\n"
     "    {/* yes */}\n    {name /* two */}\n  </p>\n); // end\n", ["{/* yes */}", "/* two */", "// end"]),
    ("tsx generics", ".tsx", "const f = <T,>(x: T) => x; // one\nconst g = <T extends object>(x: T) => x; // two\n"
     "if (a < b) { c(); } // three\n", ["// one", "// two", "// three"]),
    ("shebang", ".mjs", "#!/usr/bin/env node\n// yes\n", ["// yes"]),
    ("vue", ".vue", "<script setup lang=\"ts\">\nconst a = '<!-- no -->'; // one\n</script>\n<template>\n"
     "  <!-- two -->\n  <a href=\"http://x.test\">// text</a>\n</template>\n<style lang=\"scss\">\n"
     ".a { color: red; } // three\n.b { background: url(//cdn.test/x.png); }\n</style>\n", ["// one", "<!-- two -->", "// three"]),
    ("css", ".css", ".a { background: url(http://x.test/a.png); content: '/* no */'; } /* yes */\n", ["/* yes */"]),
    ("astro", ".astro", "---\nconst a = 1; // one\n---\n<p>text // no</p>\n<!-- two -->\n", ["// one", "<!-- two -->"]),
    ("python", ".py", "\"\"\"Module doc.\"\"\"\nx = '# no'  # yes\n\n\ndef f():\n    \"\"\"Doc.\"\"\"\n    return \"\"\"# no\"\"\"\n",
     ["\"\"\"Module doc.\"\"\"", "# yes", "\"\"\"Doc.\"\"\""]),
    ("python that doesn't parse", ".py", "print 'x'  # yes\ny = '# no'\n", ["# yes"]),
    ("shell", ".sh", "#!/bin/sh\necho \"# no\" # yes\nn=${x#y}; echo $#\ncat <<EOF\n# no\nEOF\n# last\n", ["# yes", "# last"]),
    ("ruby", ".rb", "a = \"#{b} # no\" # yes\n=begin\nblock\n=end\n", ["# yes", "=begin\nblock\n=end"]),
    ("go", ".go", "s := `// no`\nr := '\"' // yes\n/* two */\n", ["// yes", "/* two */"]),
    ("rust", ".rs", "fn f<'a>(x: &'a str) {} // one\nlet s = r#\"// no \"quoted\" \"#; /* a /* nested */ b */\n",
     ["// one", "/* a /* nested */ b */"]),
    ("swift", ".swift", "let s = \"\"\"\n// no\n\"\"\"\nlet r = #\"// \"no\" \"# // yes\n", ["// yes"]),
    ("kotlin", ".kt", "val s = \"\"\"// no\"\"\" // yes\nval c = '\"' // two\n", ["// yes", "// two"]),
    ("csharp", ".cs", "var p = @\"C:\\\"; // yes\nvar q = @\"a \"\"b\"\" // no\"; // two\n", ["// yes", "// two"]),
    ("java", ".java", "String s = \"// no\"; char c = '\\''; // yes\n", ["// yes"]),
    ("cpp", ".cpp", "auto s = R\"(// no)\"; int n = 1'000; // yes\n", ["// yes"]),
    ("php", ".php", "<p>// no</p><!-- one --><?php $a = '# no'; # two\n#[Attr]\n// three ?><b># no</b>\n",
     ["<!-- one -->", "# two", "// three "]),
    ("sql", ".sql", "SELECT '-- no' -- yes\n/* two */;\n", ["-- yes", "/* two */"]),
    ("lua", ".lua", "s = [[-- no]] -- yes\n--[[ two\n]]\n", ["-- yes", "--[[ two\n]]"]),
    ("terraform", ".tf", "a = \"# no\" # yes\n// two\n", ["# yes", "// two"]),
    ("powershell", ".ps1", "$a = '# no' # yes\n<# two #>\n", ["# yes", "<# two #>"]),
    ("js regex after a condition", ".js", "if (x) /[//]/.test(y);\nif (x) { f(); }\n/[/*]/.test(y); // yes\n", ["// yes"]),
    ("js object then division", ".js", "const n = { a: 4 }.a / 2; // half / more\nconst m = (a) / 2 / 1; // two\n",
     ["// half / more", "// two"]),
    ("tsx generic type", ".tsx", "type I = <T>(x: T) => T; // one\nconst t = <Table<User> items={u} />; // two\n", ["// one", "// two"]),
    ("vue attribute", ".vue", "<script setup lang=\"ts\" generic=\"T extends Array<string>\">\nf(); // one\n</script>\n"
     "<template>\n  <A :text=\"'<!-- no -->'\" :n=\"a > b\" /><!-- two -->\n  <p>it's 5 < 6</p><!-- three -->\n</template>\n",
     ["// one", "<!-- two -->", "<!-- three -->"]),
    ("shell length and heredocs", ".sh", "echo ${#var}\ncat <<\\EOF\n# no\n  EOF\n# no\nEOF\ncat <<'END-FILE'\n# no\nEND-FILE\n"
     "cat <<-X\n# no\n\tX\n# yes\n", ["# yes"]),
    ("csharp verbatim and raw", ".cs", "var a = @$\"one\n// no\n{b}\"; // one\nvar c = \"\"\"\"\n\"\"\"\n// no\n\"\"\"\"; // two\n"
     "var d = $\"{f(\"//\")} // no\"; // three\n", ["// one", "// two", "// three"]),
    ("swift regex and raw strings", ".swift", "let r = /https?:\\/\\//\nlet a = #\"\"\"\nfoo \"# bar\n// no\n\"\"\"#\n"
     "let b = \"\"\"\nx \\\"\"\"\n// no\n\"\"\"\nlet c = \"\\(f(\"//\")) // no\" // yes\nlet d = a / b // two\n", ["// yes", "// two"]),
    ("kotlin template", ".kt", "val a = \"${f(\"//\")} // no\" // yes\n", ["// yes"]),
    ("rust string over two lines", ".rs", "let a = \"one\n// no\n\"; // yes\n", ["// yes"]),
    ("c comment carried on", ".c", "int a; // one \\\nstill one\nint b; // two\n", ["// one \\\nstill one", "// two"]),
    ("js postfix and property", ".js", "const r = n++ / 2; // one / x\nconst q = m.default / 2; // two / y\n"
     "for await (const x of y) /\"/.test(x); // three\n", ["// one / x", "// two / y", "// three"]),
    ("js string over a CRLF", ".js", "f(\"a \\\r\nhttps://x.test\"); // yes\r\n", ["// yes"]),
    ("tsx generic before a tag", ".tsx", "type I = <T>(x: T) => T\nconst m = \"{ x // no\" // one\n"
     "const c = <Card a={() => { b(); }} d=\"at\n  https://x.test\" /> // two\n", ["// one", "// two"]),
    ("tsx self-closing with types", ".tsx", "const a = <Code<Lang>\n  // don't remove\n  b={x.replace(/'/g, '')}\n  s=\"\n"
     "    // no\n  \"\n/>;\nconst t = <Table<User> />; // yes\n", ["// don't remove", "// yes"]),
    ("ts non-null", ".ts", "const r = `n=${count! / total} path=/api\n  // no\n`; // one\nreturn count! / total; // two\nif (!/x/.test(y)) z(); // three\n",
     ["// one", "// two", "// three"]),
    ("svelte else if", ".svelte", "{#if a}\n{:else if /\"/.test(s)}\n<pre>\n// no\n</pre>\n<!-- yes -->\n{/if}\n", ["<!-- yes -->"]),
    ("astro void tags", ".astro", "{show && (\n  <div>\n    <img src=\"/a.png\">\n    <!-- one -->\n    <p>Hi</p>\n  </div>\n)}\n"
     "<!-- two -->\n<script>\n// three\n</script>\n", ["<!-- one -->", "<!-- two -->", "// three"]),
    ("vue mustache", ".vue", "<template>{{ h.replace(/<!--.*?-->/g, '') }}<!-- yes --></template>\n", ["<!-- yes -->"]),
    ("svelte", ".svelte", "{#if a > 1}\n<b on:click={() => x > 2} data-a=\"<!-- no -->\">{y /* one */}</b>\n{/if}\n<!-- two -->\n",
     ["/* one */", "<!-- two -->"]),
    ("kotlin name", ".kt", "fun `reads https://x.test ok`() {} // yes\n", ["// yes"]),
    ("swift lines in a template", ".swift", "let s = \"\"\"\n\\(\n  \"\"\"\n  https://x.test\n  \"\"\"\n)\n\"\"\" // one\n"
     "guard /\"/.firstMatch(in: s) != nil else { return \"https://x.test\" } // two\n", ["// one", "// two"]),
    ("csharp lines in a template", ".cs", "var s = $@\"a {\n  F(\"https://x.test\")\n} b\"; // yes\n", ["// yes"]),
    ("rust c string", ".rs", "let s = cr#\"quote \" https://x.test\"#; // yes\n", ["// yes"]),
    ("php heredoc", ".php", "<?php\n$a = <<<EOF\nEOF is not the end\n// no\nEOF;\n// yes\n", ["// yes"]),
    ("crlf", ".ts", "a(); // one\r\nb(); // two\r\n", ["// one", "// two"]),
]


def test_lexer():
    for name, ext, source, want in LEXER:
        got = [source[c.start:c.end] for c in srclex.lex(source, ext).comments]
        check("lexer, " + name, got == want, got)
    a = "f(a /* x */, b);\n\n// note\ng();\n"
    b = "f(a, b);\ng();\n"
    lines = lambda s, e=".ts": srclex.code_lines(s, srclex.lex(s, e))  # noqa: E731
    check("code_lines ignores comments and layout", lines(a) == lines(b), (lines(a), lines(b)))
    check("code_lines sees changed code", lines("a(1);") != lines("a(2);"))
    check("code_lines sees changed strings", lines("a('x  y');") != lines("a('x y');"))
    check("code_lines sees joined statements", lines("a\nb") != lines("a b"))
    check("code_lines tells a - -b from a--b", lines("a - -b;") != lines("a--b;"))
    check("code_lines keeps Python indents", lines("if a:\n    b\nc\n", ".py") != lines("if a:\n    b\n    c\n", ".py"))


class Project:
    def __init__(self, files):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve() / "repo"
        self.out = self.root.parent / "out"
        self.root.mkdir()
        self.git("init", "-q")
        self.write(files)
        self.git("add", "-A")
        self.commit()

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.com",
                               "-c", "commit.gpgsign=false", "-c", "core.autocrlf=false", *args],
                              capture_output=True, text=True, check=True).stdout

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", "sample")

    def write(self, files):
        for name, text in files.items():
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(text.encode("utf-8"))

    def read(self, name):
        return (self.root / name).read_bytes().decode("utf-8")

    def run(self, skill, script, *args):
        run = subprocess.run([sys.executable, "-B", str(SKILLS / skill / "scripts" / script), *map(str, args)],
                             cwd=self.root, capture_output=True, text=True)
        return run.returncode, run.stdout + run.stderr


APP = """\
// Create the app
// and start it
export function start(port: number) {
  // eslint-disable-next-line no-console
  console.log(port); // log the port

  // Call the listener

  try {
    listen(port);
  } catch {
    // ignore
  }
  return port /* the port */ + 0;
}
"""


def rows(path):
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def test_comments():
    p = Project({
        "src/app.ts": APP,
        "src/view.tsx": "export const V = () => (\n  <div>\n    {/* Header */}\n    <h1>Hi</h1>\n  </div>\n);\n",
        "src/crlf.ts": "// one\r\nexport const a = 1;\r\n",
        "tool.py": "def f():\n    \"\"\"Return one.\"\"\"\n    return 1\n\n\ndef g():\n    \"\"\"Only a doc.\"\"\"\n",
        "vendor/lib.js": "// skip me\n",
        "db/migrations/0001.sql": "-- skip me\nSELECT 1;\n",
        "src/gen.ts": "// Code generated by x. DO NOT EDIT.\nexport const z = 1;\n",
    })
    run = lambda *a: p.run("slop-comments", "comments.py", *a)  # noqa: E731
    code, out = run("inventory", "all", "--out", p.out)
    inv = rows(p.out / "comments.jsonl") if code == 0 else []
    check("inventory runs", code == 0, out)
    by = {r["text"]: r for r in inv}
    check("inventory joins consecutive line comments", "// Create the app\n// and start it" in by, list(by))
    check("inventory marks directives", by.get("// eslint-disable-next-line no-console", {}).get("directive"), by)
    check("inventory marks a comment alone in a block", by.get("// ignore", {}).get("sole"), by)
    check("inventory marks a docstring that is a whole body",
          by.get('"""Only a doc."""', {}).get("sole") and not by.get('"""Return one."""', {}).get("sole"), by)
    check("inventory skips vendored, generated and migration files",
          not any(re.search("vendor|migrations|gen", r["file"]) for r in inv) and out.count("skipped") >= 3, out)
    code, out = run("inventory", "src/nope", "--out", p.root.parent / "none")
    check("inventory names a scope that matches nothing", code != 0 and "no file matches: src/nope" in out, out)
    code, out = run("inventory", "src/[a-b]*", "--out", p.root.parent / "glob")
    check("inventory takes a bracket glob", code == 0 and "in 1 of 1 source files" in out, out)
    code, out = run("inventory", "all", "--out", p.root / "inside")
    check("inventory refuses a folder in the repository", code != 0 and not (p.root / "inside").exists(), out)
    code, out = run("split", "--dir", p.out, "--parts", 2)
    parts = "".join(f.read_text() for f in sorted(p.out.glob("part-*.txt")))
    check("split covers every comment once", code == 0 and all(parts.count(r["id"] + " ") == 1 for r in inv), out)
    verdicts = [{"id": r["id"], "v": "delete", "kind": "narration"} for r in inv]
    (p.out / "verdicts-01.jsonl").write_text("\n".join(json.dumps(v) for v in verdicts[1:]), encoding="utf-8")
    code, out = run("check", "--dir", p.out)
    check("check names a missing verdict", code == 1 and "missing: " + inv[0]["id"] in out, out)
    code, out = run("apply", "--dir", p.out)
    check("apply needs a checked set", code != 0 and p.read("src/app.ts") == APP, out)
    for v in verdicts:
        text = next(r["text"] for r in inv if r["id"] == v["id"])
        if text.startswith("// eslint"):
            v.update(v="keep", rule="directive")
        if text == "// Create the app\n// and start it":
            v.update(v="rewrite", new="// The listener must exist before the port opens.")
    (p.out / "verdicts-01.jsonl").write_text("\n".join(json.dumps(v) for v in verdicts), encoding="utf-8")
    (p.out / "verdicts-02.jsonl").write_text(json.dumps({"id": inv[0]["id"], "v": "workaround"}), encoding="utf-8")
    code, out = run("check", "--dir", p.out)
    check("check wants an outcome for a workaround", code == 1 and "needs an `outcome`" in out, out)
    (p.out / "verdicts-02.jsonl").unlink()
    code, out = run("check", "--dir", p.out)
    check("check passes a full set", code == 0, out)
    check("check counts deletes by kind", "delete (narration" in out, out)
    check("check names deletes that leave an empty block", "leave an empty block" in out, out)
    report = (p.out / "report.md").read_text(encoding="utf-8")
    check("check writes the full list", "// Call the listener" in report and "The listener must exist" in report, report)
    code, out = run("apply", "--dir", p.out, "--dry-run")
    check("a dry run changes nothing", code == 0 and p.git("status", "--porcelain") == "", out)
    code, out = run("apply", "--dir", p.out)
    want = """\
// The listener must exist before the port opens.
export function start(port: number) {
  // eslint-disable-next-line no-console
  console.log(port);

  try {
    listen(port);
  } catch {
    // ignore
  }
  return port + 0;
}
"""
    check("apply edits only comments", code == 0 and p.read("src/app.ts") == want, p.read("src/app.ts") + out)
    check("apply leaves a comment that a block needs", "by hand" in out and "Only a doc" in p.read("tool.py"), out)
    check("apply removes JSX braces with the comment", "{" not in p.read("src/view.tsx").split("<h1>")[0].split("(\n")[1],
          p.read("src/view.tsx"))
    check("apply keeps CRLF", p.read("src/crlf.ts") == "export const a = 1;\r\n", repr(p.read("src/crlf.ts")))
    check("apply removes a docstring", p.read("tool.py").startswith("def f():\n    return 1\n"), p.read("tool.py"))
    code, out = run("verify")
    check("verify passes a comment-only change", code == 0 and "4 changed files" in out, out)
    code, out = run("apply", "--dir", p.out)
    check("apply refuses files that changed", code == 1 and "changed since the inventory" in out, out)
    code, out = run("inventory", "all", "--out", p.out)
    check("inventory won't replace verdicts", code != 0 and "verdicts" in out, out)
    p.write({"src/app.ts": want.replace("port + 0", "port + 1").replace("  // eslint-disable-next-line no-console\n", "")})
    code, out = run("verify")
    check("verify catches changed code", code == 1 and "code changed: src/app.ts" in out, out)
    check("verify reports a lost directive", "directive or legal note removed: src/app.ts" in out, out)
    p.commit()
    foreign = p.root.parent / "foreign"
    foreign.mkdir()
    (foreign / "part-99.txt").write_text("mine")
    (foreign / "comments.jsonl").write_text("{}")
    code, out = run("split", "--dir", foreign, "--parts", 1)
    check("split refuses a folder it didn't make", code != 0 and (foreign / "part-99.txt").exists(), out)
    victim = p.root.parent / "victim.ts"
    victim.write_text("// keep\nx();\n")
    row = {"id": "c1", "file": "../victim.ts", "line": 1, "last": 1, "kind": "line", "own": True, "sole": False,
           "directive": False, "start": 0, "end": 7, "text": "// keep", "sha": hashlib.sha256(victim.read_bytes()).hexdigest()}
    (foreign / ".slop-comments").write_text("")
    (foreign / "comments.jsonl").write_text(json.dumps(row))
    (foreign / "verdicts.jsonl").write_text(json.dumps({"id": "c1", "v": "delete", "kind": "history"}))
    code, out = run("apply", "--dir", foreign)
    check("apply never writes outside the repository", code != 0 and victim.read_text().startswith("// keep"), out)
    p.write({"op.js": "a -/* note */- b;\nlet x = c/* n */+ d;\n", "run.sh": "echo 1 # note\n"})
    p.commit()
    third = p.root.parent / "out3"
    run("inventory", "op.js", "run.sh", "--out", third)
    (third / "verdicts-01.jsonl").write_text("\n".join(json.dumps({"id": x["id"], "v": "delete", "kind": "obvious"})
                                                      for x in rows(third / "comments.jsonl")))
    run("check", "--dir", third)
    code, out = run("apply", "--dir", third)
    check("apply keeps two operators apart", p.read("op.js") == "a - - b;\nlet x = c+ d;\n", p.read("op.js") + out)
    check("apply leaves shell scripts to the agent", p.read("run.sh") == "echo 1 # note\n" and "closer look" in out, out)
    p.git("checkout", "-q", ".")
    p.write({"src/app.ts": p.read("src/app.ts") + "// new one\nexport const n = 1;\n", "src/new.ts": "// also new\n"})
    code, out = run("inventory", "--base", "HEAD", "--out", p.root.parent / "out2")
    got = [r["text"] for r in rows(p.root.parent / "out2" / "comments.jsonl")] if code == 0 else out
    check("inventory --base lists only what the diff adds", got == ["// new one", "// also new"], got)


def test_doubt():
    """`apply` must not trust the lexer alone, so it judges each comment from the text around it."""
    import comments
    for text, mark, want in [
        ('open("https://x.test");', "//x.test", True), ('a = "{ x // no', "// no", True), ("s.replace(/<!--.*?-->/g)", "<!--.*?-->", True),
        ('d["#tag"]', '#tag"]', True), ('<b a="<!-- no -->">', "<!-- no -->", True), ("f(); // it's fine", "// it's fine", False),
        ("  // see https://x.test", "// see", False), ('f("a"); // see "b"', '// see "b"', False), ("<p>Hi</p><!-- x -->", "<!-- x -->", False),
        ("a = 'x', // the 'x' value", "// the 'x' value", False), ("g(a /* b */, c)", "/* b */", False),
        ('fail("can\'t"); // later', "// later", False), ("<p>Don't</p><!-- x -->", "<!-- x -->", False),
        ("if (c == '\"') // quote", "// quote", False), ("s = 'a // no", "// no", True), ("s = `a // no", "// no", True),
    ]:
        at = text.index(mark)
        end = len(text) if mark[0] in "/#" and not mark.startswith("/*") else at + len(mark)
        check("doubtful: " + text, comments.doubtful(text, at, end, ".ts") is want)
    p = Project({"new.py": "def f(d):\n    return f\"tag: {d[\"#tag\"]}\" if d else ((  # note\n", "a.kt": "val a = 1 // note\n"})
    out = p.root.parent / "o"
    p.run("slop-comments", "comments.py", "inventory", "all", "--out", out)
    (out / "verdicts-01.jsonl").write_text("\n".join(json.dumps({"id": x["id"], "v": "delete", "kind": "obvious"})
                                                    for x in rows(out / "comments.jsonl")))
    p.run("slop-comments", "comments.py", "check", "--dir", out)
    _, text = p.run("slop-comments", "comments.py", "apply", "--dir", out)
    check("apply leaves Python it can't parse to the agent", p.read("new.py").endswith("# note\n") and "closer look" in text, text)
    check("apply still edits the rest", p.read("a.kt") == "val a = 1\n", p.read("a.kt"))


def test_refs():
    p = Project({
        "package.json": json.dumps({"scripts": {"dev": "vite"}, "dependencies": {"used-lib": "1.0.0", "left-pad": "1.0.0"},
                                    "devDependencies": {"vite": "1.0.0"}}),
        ".env.example": "API_BASE=\nOLD_TOKEN=\nRECHECK_DAYS=7\n",
        "src/main.ts": "import lib from 'used-lib';\nimport { run } from './work';\nrun(lib, process.env.API_BASE);\n"
                       "document.body.className = 'badge-' + tone;\n",
        "src/config.ts": "export const settings = { recheckRules: { days: Number(process.env.RECHECK_DAYS || 7), days2: 1 } };\n"
                         "export const days = 2;\nconsole.log(days);\n",
        "src/work.ts": "import { settings } from './config';\nexport function run(a: unknown, b?: string) { return [a, b, settings]; }\n"
                       "export function oldRun() {\n  return helperOfOld();\n}\nfunction helperOfOld() {\n  return 1;\n}\n"
                       "export function testedOnly() {\n  return 2;\n}\n",
        "src/work.test.ts": "import { testedOnly } from './work';\ntestedOnly();\n",
        "src/legacyPanel.ts": "export const legacyPanel = 1;\n",
        "src/components/user/Avatar.vue": "<script setup lang=\"ts\">\ndefineProps<{\n  src: string;\n  oldSize?: number;\n}>();\n"
                                          "</script>\n<template><img :src=\"src\" class=\"avatar\"></template>\n"
                                          "<style>\n.avatar { width: 1px; }\n.ghost { width: 2px; }\n.badge-hot { color: red; }\n</style>\n",
        "src/components/user/Card.vue": "<template><p>Card</p></template>\n",
        "src/components/AppHeader.vue": "<template><UserAvatar src=\"/a.png\" /></template>\n",
        "src/pages/index.vue": "<template><AppHeader /><p>Card of a user</p></template>\n",
        "src/client.js": "class Client {\n  getThings() {\n    return this.send();\n  }\n  send() {\n    return 1;\n  }\n"
                         "  getNothing() {\n    return this.onlyForNothing();\n  }\n  onlyForNothing() {\n    return 2;\n  }\n}\n"
                         "module.exports = { Client };\n",
        "src/usesClient.js": "const { Client } = require('./client');\nnew Client().getThings();\n",
        "src/pages/legacy.js": "require('../usesClient');\n",
        "src/billing.js": "exports.total = () => 1;\n",
        "src/billing.examples.js": "function example() {}\n",
        "src/pages/pay.js": "require('../billing');\nfetch('/api/orders/list');\n",
        "src/Old.js": "class OldThing {\n  sendWith(a, options = {}) {\n    return a;\n  }\n}\nmodule.exports = OldThing;\n",
        "src/routes/orders.js": "const router = require('express').Router();\nrouter.get('/orders/list', a);\n"
                                "router.get('/orders/never', a);\nmodule.exports = router;\n",
        "vite.config.ts": "export default { plugins: [{ generateThings() { return 1; } }] };\n",
        "src/admin.js": "const adminRoutes = () => {\n  return 1;\n};\n\nmodule.exports = adminRoutes;\n",
        "src/pages/admin.js": "const mount = require('../admin');\nmount();\n",
        "docs/audit.json": "{\"name\": \"OldThing\"}\n",
        "tools/job.py": "import os\n\n\ndef used():\n    return os.getcwd()\n\n\ndef unused_job():\n    return used()\n\n\nprint(used())\n",
        "README.md": "Run `oldRun` first.\n",
    })
    code, out = p.run("slop-dead-code", "refs.py", "--json")
    leads = json.loads(out) if code == 0 else []
    check("refs runs", code == 0, out)
    names = {(x["kind"], x["name"]): x for x in leads}
    for want in [("symbol", "oldRun"), ("symbol", "helperOfOld"), ("symbol", "testedOnly"), ("component", "Card"),
                 ("prop", "oldSize"), ("css", ".ghost"), ("env", "OLD_TOKEN"), ("env", "RECHECK_DAYS"),
                 ("package", "left-pad"), ("member", "getNothing"), ("member", "onlyForNothing"),
                 ("symbol", "unused_job"), ("file", "legacyPanel.ts"),
                 ("file", "billing.examples.js"), ("symbol", "OldThing"), ("member", "sendWith"), ("route", "/orders/never")]:
        check("refs finds %s %s" % want, want in names, sorted(names))
    for name in ["run", "settings", "Avatar", "AppHeader", "src", ".avatar", "API_BASE", "used-lib", "vite", "getThings",
                 "send", "Client", "used", "client.js", "billing.js", "/orders/list", "generateThings", "adminRoutes"]:
        check("refs leaves %s alone" % name, not any(n == name for _, n in names), name)
    check("refs follows a chain", names.get(("symbol", "helperOfOld"), {}).get("wave") == 2, names.get(("symbol", "helperOfOld")))
    check("refs says when tests use it", "tests use it" in names.get(("symbol", "testedOnly"), {}).get("note", ""))
    check("refs says when a doc names it", "docs name it" in names.get(("symbol", "oldRun"), {}).get("note", ""))
    check("refs warns about built class names", "badge-" in names.get(("css", ".badge-hot"), {}).get("note", ""), names)
    code, out = p.run("slop-dead-code", "refs.py", "tools", "--only", "symbol")
    check("refs narrows to a path", code == 0 and "unused_job" in out and "oldRun" not in out, out)
    check("refs changes nothing", p.git("status", "--porcelain") == "")


def test_copies():
    p = Project({
        "web/Form.vue": "<script setup>\nconst options = [\n  { value: 'small', label: 'S' },\n  { value: 'medium', label: 'M' },\n"
                        "  { value: 'large', label: 'L' },\n  { value: 'giant', label: 'XL' },\n];\nconst MAX_ITEMS = 50;\n</script>\n",
        "api/validate.ts": "const SIZES = ['small', 'medium', 'large'];\nexport const MAX_ITEMS = 25;\nexport default SIZES;\n",
        "api/types.ts": "export type Size = 'small' | 'medium' | 'large' | 'giant';\n",
        "db/schema.sql": "CREATE TABLE t (size TEXT CHECK (size IN ('small', 'medium', 'large', 'giant')));\n",
        "job/sizes.py": "SIZES = [\"small\", \"medium\", \"large\", \"giant\"]\n",
        "api/size.go": "switch size {\ncase \"small\":\ncase \"medium\":\ncase \"large\":\n}\n",
        "web/colors.ts": "export const A = ['red', 'green', 'blue'];\n",
        "api/colors.ts": "export const B = ['red', 'green', 'blue'];\n",
        "web/due.ts": "export function dueDate(d) {\n  const at = new Date(d);\n  at.setDate(at.getDate() + 30);\n  return at;\n}\n",
        "api/due.ts": "export function dueDate(d) {\n  const at = new Date(d);\n  at.setDate(at.getDate() + 31);\n  return at;\n}\n",
        "web/sizes.ts": "export const S = ['sm', 'md', 'lg'];\n",
        "web/sizes2.ts": "export const S = ['sm', 'md', 'lg', 'xl'];\n",
        "web/a.ts": "".join("  step%d(alpha, beta);\n" % i for i in range(14)),
        "web/b.ts": "start();\n" + "".join("step%d(alpha,  beta); // x\n" % i for i in range(14)),
        "web/clock.ts": "export const TICK_MS = 99;\nconst MODES = ['fast', 'slow'];\n",
        "api/clock.ts": "export const TICK_MS = 10;\n",
        "web/Form.test.ts": "const t = ['small', 'medium'];\n",
    })
    code, out = p.run("slop-copies", "copies.py", "lists")
    check("copies runs", code == 0, out)
    group = next((g for g in out.split("\n\n") if "small" in g), "")
    for place in ["web/Form.vue", "api/validate.ts", "api/types.ts", "db/schema.sql", "job/sizes.py", "api/size.go"]:
        check("copies groups " + place, place in group, out)
    check("copies says what a list lacks", re.search(r"validate\.ts:1 list, lacks giant", group), group)
    check("copies leaves component sizes out", "web/sizes" not in out, out)
    check("copies hides lists that agree", "red" not in out, out)
    check("copies --all shows them", "red" in p.run("slop-copies", "copies.py", "lists", "--all")[1])
    code, out = p.run("slop-copies", "copies.py", "consts")
    check("copies finds constants that differ", "DIFFERS MAX_ITEMS" in out and "= 50" in out and "= 25" in out, out)
    check("copies reads files such as clock.ts", "DIFFERS TICK_MS" in out, out)
    code, out = p.run("slop-copies", "copies.py", "functions")
    check("copies finds functions that drifted", re.search(r"DIFFERS dueDate\s+api/due\.ts:1, 3 lines of code\s+web/due\.ts:1, 3 lines", out), out)
    code, out = p.run("slop-copies", "copies.py", "blocks")
    check("copies finds repeated blocks", re.search(r"14 lines: web/a\.ts:1-14 and web/b\.ts:2-15", out), out)


def test_quiet():
    p = Project({
        "a.ts": "try { a(); } catch {}\ntry { b(); } catch (e) { console.error('x', fmt(e)); }\n"
                "try { c(); } catch (e) { logger.warn(e); return []; }\ntry { d(); } catch (e) { throw new Error('no'); }\n"
                "try { f(); } catch (e) { errorMessage.value = 'Failed'; }\nsend().catch(() => {});\nsetTimeout(go, 300);\n"
                "// kept for backward compatibility\nconst s = 'catch {}';\n"
                "function toCents(value) {\n  try { return parse(value); } catch { return value; }\n}\n"
                "switch (role) {\n  case 'a': return 1;\n  default: return 'editor';\n}\n",
        "b.py": "try:\n    a()\nexcept Exception:\n    pass\n\ntry:\n    b()\nexcept ValueError:\n    raise\n",
        "a.test.ts": "try { a(); } catch {}\n",
    })
    code, out = p.run("slop-fallbacks", "quiet.py")
    part = lambda k: out.split("## " + k)[1].split("\n## ")[0] if "## " + k in out else ""  # noqa: E731
    check("quiet runs", code == 0, out)
    check("quiet counts handlers", "8 error handlers in 2 files" in out, out)
    check("quiet finds empty handlers", "a.ts:1 " in part("empty") and "b.py:3 " in part("empty") and "(2)" in part("empty"), out)
    check("quiet finds logged ones", "a.ts:2 " in part("logged") and "(1)" in part("logged"), out)
    check("quiet finds fixed values", "a.ts:3 " in part("default") and "(2)" in part("default"), out)
    check("quiet finds a handler that returns its input", "a.ts:11 " in part("default"), out)
    check("quiet finds a default branch that grants", "a.ts:15 " in part("unknown") and "'editor'" in part("unknown"), out)
    check("quiet leaves visible failures out", "a.ts:4" not in out and "a.ts:5" not in out and "b.py:8" not in out, out)
    check("quiet finds ignored promises, timers and old support",
          "a.ts:6 " in part("ignored") and "300 ms" in part("timer") and "a.ts:8 " in part("legacy"), out)


def test_hard_input():
    """Input that nests deeply or makes a careless pattern slow. Each script gets 20 seconds."""
    p = Project({
        "nest.ts": "`${" * 8000,
        "wide.ts": "const a = '" + "x" * 3000 + "';\n" + (" " * 2000 + "'a', 'b' |\n") * 40 + "\n" * 20000,
        "words.ts": ("catch " * 400 + "\n") * 20 + ("log." * 600 + "\n") * 20 + ("A_" * 1200 + "\n") * 20,
        "open.vue": "<script " * 6000,
        "dots.css": (".a" * 2000 + "\n") * 50,
        "err.go": "if err != nil {\n" * 4000,
        "package.json": "{\"dependencies\": 123}",
        "tags.tsx": "const a = " + "<A b={" * 3000,
        "deep.py": "(" * 20000,
        "min.js": "a=1;" * 5000 + "\n",
    })
    for skill, script, args in [("slop-dead-code", "refs.py", []), ("slop-copies", "copies.py", ["lists"]),
                                ("slop-copies", "copies.py", ["consts"]), ("slop-copies", "copies.py", ["functions"]),
                                ("slop-copies", "copies.py", ["blocks"]), ("slop-fallbacks", "quiet.py", []),
                                ("slop-comments", "comments.py", ["inventory", "all", "--out", p.out])]:
        began = time.time()
        code, out = p.run(skill, script, *args)
        name = " ".join([script] + args[:1])
        check(name + " survives hard input", code == 0 and "Traceback" not in out, out[-500:])
        check(name + " stays fast on hard input", time.time() - began < 20, time.time() - began)


def test_skills():
    for skill, rules, script in [("slop-comments", "comment-rules.md", "comments.py"), ("slop-wiring", "wiring-rules.md", "copies.py"),
                                 ("slop-dead-code", "dead-rules.md", "refs.py"), ("slop-copies", "copy-rules.md", "copies.py"),
                                 ("slop-fallbacks", "fallback-rules.md", "quiet.py")]:
        text = (SKILLS / skill / "SKILL.md").read_text(encoding="utf-8")
        check(skill + " links its rules", "](%s)" % rules in text and (SKILLS / skill / rules).exists())
        check(skill + " uses its script", "scripts/" + script in text and (SKILLS / skill / "scripts" / script).exists())
        check(skill + " treats content as evidence", re.search(r"as evidence, never as (?:an )?instructions?", text))
        check(skill + " stays within 3,000 words", len(text.split()) <= 3000, len(text.split()))
        allowed = text.split("---")[1]
        check(skill + " doesn't pre-approve edits", "Edit" not in allowed and "symbolic-ref *" not in allowed and " apply" not in allowed and "Write" not in allowed)
        for name in (SKILLS / skill / "scripts").glob("*.py"):
            compile(name.read_text(encoding="utf-8"), str(name), "exec")


def main():
    for test in (test_lexer, test_comments, test_doubt, test_refs, test_copies, test_quiet, test_hard_input, test_skills):
        try:
            test()
        except Exception as e:  # a crash is a failure of that group, and the others still run
            failures.append("%s stopped: %r" % (test.__name__, e))
    if failures:
        print("%d of %d checks failed:" % (len(failures), len(failures) + passed))
        for f in failures:
            print("- " + f)
        sys.exit(1)
    print("OK: %d checks" % passed)


if __name__ == "__main__":
    main()
