"""Find the comments and strings in a source file, and list a repo's source files.

Shared by the scripts of /slop-comments, /slop-wiring, /slop-dead-code, /slop-copies
and /slop-fallbacks. Each skill keeps its own copy, and scripts/check-manifests.py checks
that the copies are identical. Python 3.8 or later, standard library only.

This is a lexer, not a parser. It knows strings, template literals, regular
expressions, JSX, nested block comments, heredocs and Vue, Svelte, Astro and HTML
files well enough to tell a comment from code that looks like one.
"""

import ast
import bisect
import io
import os
import re
import subprocess
import sys
import tokenize
from collections import namedtuple

# kind: line, block, html, jsx (a `{/* ... */}` child, braces included) or doc (a
# Python docstring). start and end are character offsets, end exclusive.
Comment = namedtuple("Comment", "start end kind")

JS = {".js", ".mjs", ".cjs", ".jsx", ".ts", ".mts", ".cts", ".tsx"}
JSX = {".js", ".jsx", ".tsx"}
MARKUP = {".html", ".htm", ".vue", ".svelte", ".astro"}
C_LIKE = {".java", ".kt", ".kts", ".swift", ".go", ".rs", ".cs", ".c", ".h", ".cc", ".cpp",
          ".cxx", ".hpp", ".hh", ".m", ".mm", ".scala", ".dart", ".groovy", ".gradle", ".proto"}
STYLE = {".css", ".scss", ".less"}
HASH = {".sh", ".bash", ".zsh", ".rb", ".ex", ".exs", ".pl", ".r", ".ps1", ".tf"}
OTHER = {".py", ".pyi", ".php", ".sql", ".lua"}
SOURCE = JS | MARKUP | C_LIKE | STYLE | HASH | OTHER
# Languages this lexer reads well enough to edit comments without a person or a compiler
# looking. The others have quoting that a small lexer can't follow, such as Ruby's and Perl's
# regular expressions, shell heredocs and Dart's raw strings. Their comments are only leads.
SAFE = JS | MARKUP | STYLE | {".py", ".pyi", ".java", ".kt", ".kts", ".swift", ".go", ".rs", ".cs", ".c", ".h",
                              ".cc", ".cpp", ".cxx", ".hpp", ".hh"}
NESTED = {".swift", ".kt", ".kts", ".rs", ".scala", ".dart"}
TRIPLE = {".swift", ".kt", ".kts", ".java", ".cs", ".scala", ".dart", ".groovy", ".gradle"}

REGEX_AFTER = {"return", "typeof", "case", "in", "of", "delete", "void", "throw", "new",
               "else", "do", "await", "yield", "instanceof", "default"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
WORD = re.compile(r"[A-Za-z_$\u0080-\uffff][\w$\u0080-\uffff]*")


class Lexer:
    def __init__(self, text, ext):
        self.s, self.n, self.ext = text, len(text), ext
        self.comments, self.strings, self.ends = [], [], {}
        self.probing = False  # reading ahead, so what it finds doesn't count
        self.html = False  # Astro: HTML tags without an end tag, and HTML comments, inside JSX
        self.loose = False  # True when this Python can't parse the file, so its comments are only leads

    def comment(self, start, end, kind):
        self.comments.append(Comment(start, min(end, self.n), kind))
        return min(end, self.n)

    def string(self, start, end):
        self.strings.append((start, min(end, self.n)))
        return min(end, self.n)

    def line_end(self, i):
        j = self.s.find("\n", i)
        j = self.n if j < 0 else j
        return j - 1 if j > i and self.s[j - 1] == "\r" else j

    def block(self, i, open_="/*", close="*/"):
        """Return the offset after a block comment that starts at i."""
        depth, j = 1, i + len(open_)
        nested = self.ext in NESTED and open_ == "/*"
        while j < self.n:
            if self.s.startswith(close, j):
                depth, j = depth - 1, j + len(close)
                if not depth:
                    return j
            elif nested and self.s.startswith(open_, j):
                depth, j = depth + 1, j + len(open_)
            else:
                j += 1
        return self.n

    def quoted(self, i, multiline=False):
        """Return the offset after a quoted string that starts at i."""
        q, j = self.s[i], i + 1
        while j < self.n:
            c = self.s[j]
            if c == "\\":
                j += 3 if self.s.startswith("\r\n", j + 1) else 2
            elif c == q:
                return j + 1
            elif c == "\n" and not multiline:
                return j
            else:
                j += 1
        return self.n

    def until(self, i, mark):
        j = self.s.find(mark, i)
        return self.n if j < 0 else j + len(mark)

    # JavaScript and TypeScript

    def js(self, i, stop=None, end=None):
        """Lex code from i. Stop after an unmatched `}` when stop is '}', or at end."""
        s, end = self.s, self.n if end is None else end
        depth, prev, parens, last, loop = 0, "", [], i, False
        while i < end:
            c = s[i]
            if not c.isspace() and prev == "}" and c == "/" and "\n" in s[last:i]:
                prev = ""  # a `/` that starts a line after a block starts a regular expression
            if c.isspace():
                i += 1
                continue
            if c == "/" and s.startswith("//", i):
                i = self.comment(i, min(self.line_end(i), end), "line")
                continue
            if c == "/" and s.startswith("/*", i):
                i = self.comment(i, self.block(i), "block")
                continue
            if c in "'\"":
                i = self.string(i, self.quoted(i))
                prev = "str"
                continue
            if c == "`":
                i = self.template(i)
                prev = "str"
                continue
            if c == "/" and self.regex_here(prev):
                j = self.regex(i)
                if j:
                    i = self.string(i, j)
                    prev = "str"
                    continue
            if c == "<" and self.ext in JSX and self.jsx_here(i, prev):
                i = self.jsx(i, end)
                prev = "str"
                continue
            m = WORD.match(s, i)
            if m:
                loop = m[0] == "for" or (loop and m[0] == "await")
                # `mod.default / 2`: after a dot, a keyword is only a name
                prev, i = "x" if prev in (".", "?.") else m[0], m.end()
                continue
            last = i + 1
            if c in "+-" and s.startswith(c, i + 1):
                i += 2  # after `count++` comes an operator, after `++` alone a value
                prev = "+" if self.regex_here(prev) else ")"
                continue
            if c == "!" and not s.startswith("=", i + 1) and not self.regex_here(prev):
                prev, i = ")", i + 1  # TypeScript's `count! / total`
                continue
            if c == "(":
                parens.append(loop or prev in ("if", "while", "for", "with"))
                loop = False
            elif c == ")" and parens and parens.pop():
                prev, i = "", i + 1  # `if (x) /re/.test(y)`
                continue
            if c == "{":
                depth += 1
            elif c == "}":
                if stop == "}" and depth == 0:
                    return i + 1
                depth -= 1
            prev = c
            i += 1
        return i

    @staticmethod
    def regex_here(prev):
        if not prev:
            return True
        if prev == "str" or prev in ")]}":
            return False
        if prev[0].isalnum() or prev[0] in "_$" or ord(prev[0]) > 127:
            return prev in REGEX_AFTER
        return True

    def regex(self, i):
        j, in_class = i + 1, False
        while j < self.n:
            c = self.s[j]
            if c == "\n":
                return None
            if c == "\\":
                j += 2
                continue
            if c == "[":
                in_class = True
            elif c == "]":
                in_class = False
            elif c == "/" and not in_class:
                j += 1
                while j < self.n and self.s[j].isalpha():
                    j += 1
                return j
            j += 1
        return None

    def template(self, i):
        j, start = i + 1, i
        while j < self.n:
            c = self.s[j]
            if c == "\\":
                j += 2
            elif c == "`":
                return self.string(start, j + 1)
            elif self.s.startswith("${", j):
                self.string(start, j + 2)
                j = self.js(j + 2, "}")
                start = j - 1
            else:
                j += 1
        return self.string(start, self.n)

    def jsx_here(self, i, prev):
        if not self.regex_here(prev):
            return False
        m = re.compile(r"<(?:>|([A-Za-z_$][\w$.:-]*)\s*(,|extends\b|[^\s]))").match(self.s, i)
        if not m or (m[2] and (m[2] == "," or m[2] == "extends" or m[2] in "=&|(")):
            return False
        # `<T>(x: T) => T` in a type looks like a tag. A real one closes itself or has an end tag.
        name = m[1] or ""
        if name not in self.ends:
            found = [x.start() for x in re.finditer(r"</\s*" + re.escape(name) + r"\s*>", self.s)]
            self.ends[name] = found[-1] if found else -1
        return self.ends[name] > i or bool(name) and (self.probing or self.closes_itself(m.end(1)))

    def closes_itself(self, i):
        """True when the tag whose name ends at i ends in `/>`."""
        s, stop = self.s, min(self.n, i + 20000)
        if s.startswith("<", i):
            i = self.type_arguments(i, stop)
        while i < stop:
            c = s[i]
            if s.startswith("/*", i):
                i = self.block(i)
            elif s.startswith("//", i):
                i = self.line_end(i)
            elif c in "\"'":
                i = self.quoted(i, multiline=True)
            elif c == "{":
                ahead = Lexer(s, self.ext)
                ahead.probing, ahead.html = True, self.html
                # One level is enough: a tag inside a tag's `{}` counts as a tag while probing.
                i = ahead.js(i + 1, "}")
            elif c == ">":
                return s[i - 1] == "/"
            else:
                i += 1
        return False

    def type_arguments(self, i, end):
        """The offset after the `<...>` that starts at i."""
        depth = 0
        while i < end:
            depth += (self.s[i] == "<") - (self.s[i] == ">" and self.s[i - 1] != "=")
            i += 1
            if not depth:
                break
        return i

    def jsx(self, i, end):
        """Lex one JSX element or fragment that starts at i."""
        s = self.s
        name = re.compile(r"<[\w$.:-]*").match(s, i)
        i = name.end()
        if s.startswith("<", i):  # `<Table<User> rows={x} />`
            i = self.type_arguments(i, end)
        while i < end:  # the opening tag
            c = s[i]
            if c in "'\"":
                i = self.string(i, self.quoted(i, multiline=True))
            elif c == "{":
                i = self.js(i + 1, "}")
            elif s.startswith("/*", i):
                i = self.comment(i, self.block(i), "block")
            elif s.startswith("//", i):
                i = self.comment(i, self.line_end(i), "line")
            elif s.startswith("/>", i):
                return i + 2
            elif c == ">":
                i += 1
                break
            else:
                i += 1
        if self.html and name[0][1:].lower() in VOID:
            return i
        while i < end:  # the children
            if self.html and s.startswith("<!--", i):
                i = self.comment(i, self.until(i + 4, "-->"), "html")
                continue
            if s.startswith("</", i):
                return self.until(i, ">")
            if s[i] == "<":
                i = self.jsx(i, end)
            elif s[i] == "{":
                mark, start = len(self.comments), i
                marks = len(self.strings)
                i = self.js(i + 1, "}")
                inner = self.comments[mark:]
                rest, at = "", start + 1
                for com in inner:
                    rest, at = rest + s[at:com.start], com.end
                rest += s[at:i - 1]
                if inner and not rest.strip():
                    del self.comments[mark:], self.strings[marks:]
                    self.comment(start, i, "jsx")
            else:
                start = i
                while i < end and s[i] not in "<{":
                    i += 1
                if s[start:i].strip():
                    self.string(start, i)
        return i

    # HTML, Vue, Svelte and Astro

    def markup(self):
        s, i = self.s, 0
        if self.ext == ".astro" and s.startswith("---"):
            close = s.find("\n---", 3)
            if close > 0:
                self.js(3, end=close)
                i = close + 4
        opens = re.compile(r"<|\{\{" if self.ext == ".vue" else r"[<{]" if self.ext in (".svelte", ".astro") else "<")
        while i < self.n:
            m = opens.search(s, i)
            if not m:
                return
            j = m.start()
            if m[0] == "{{":
                i = self.string(j, self.until(j, "}}"))
                continue
            if m[0] == "{":
                i = self.expression(j)
                continue
            if s.startswith("<!--", j):
                i = self.comment(j, self.until(j + 4, "-->"), "html")
                continue
            i, attrs, name = self.tag(j)
            if name not in ("script", "style") or attrs.endswith("/"):
                continue
            close = re.compile(r"</" + name + r"\s*>", re.I).search(s, i)
            stop = close.start() if close else self.n
            kind = re.search(r"\b(?:type|lang)\s*=\s*[\"']?([\w/+.-]+)", attrs)
            kind = kind[1].lower() if kind else ""
            if name == "style":
                self.style(i, stop, kind in ("scss", "less", "sass"))
            elif not kind or re.search(r"javascript|module|ts|js|babel", kind):
                was, self.ext = self.ext, {"tsx": ".tsx", "jsx": ".jsx"}.get(kind, ".ts")
                self.js(i, end=stop)
                self.ext = was
            i = stop

    def expression(self, j):
        """The offset after a Svelte or Astro `{...}` that starts at j."""
        block = re.compile(r"\{\s*(?:/\w*\s*\}|[#:@]\w*(?:\s+if\b)?)").match(self.s, j)
        if block and block[0].endswith("}"):
            return block.end()
        self.html = self.ext == ".astro"
        was, self.ext = self.ext, ".tsx" if self.html else ".ts"
        i = self.js(block.end() if block else j + 1, "}")
        self.ext, self.html = was, False
        return i

    def tag(self, j):
        """Return (the offset after the tag at j, its attributes, its name). Quoted values are strings."""
        s = self.s
        m = re.compile(r"</?([A-Za-z][\w.:-]*)").match(s, j)
        if not m:
            return j + 1, "", ""
        i, quotes = m.end(), []
        while i < self.n and s[i] not in "<>":
            if s[i] in "\"'":
                stop = s.find(s[i], i + 1)
                if stop < 0:
                    return m.end(), "", ""
                quotes.append((i, stop + 1))
                i = stop
            elif s[i] == "{" and self.ext in (".svelte", ".astro"):
                i = self.expression(i) - 1
            i += 1
        if i >= self.n or s[i] == "<":
            return max(m.end(), i), "", ""
        self.strings += quotes
        return i + 1, s[m.end():i].rstrip(), m[1].lower() if s[j + 1] != "/" else ""

    def style(self, i, end, slashes):
        s = self.s
        while i < end:
            if s.startswith("/*", i):
                i = self.comment(i, min(self.block(i), end), "block")
            elif slashes and s.startswith("//", i):
                i = self.comment(i, min(self.line_end(i), end), "line")
            elif s[i] in "'\"":
                i = self.string(i, self.quoted(i))
            elif s[i] in "uU" and re.compile(r"url\(\s*(?![\"'\s])", re.I).match(s, i):
                i = self.until(i, ")")
            else:
                i += 1

    # The other languages

    def text_in(self, i, close, escape="", inside="", shut=""):
        """The offset after a string whose text starts at i. `inside` opens code in it, such as `${`."""
        s = self.s
        while i < self.n:
            if s.startswith(close, i):
                return i + len(close)
            if inside and s.startswith(inside, i):
                if inside == "{" and s.startswith("{{", i):
                    i += 2
                    continue
                i = self.code_in(i + len(inside), shut)
            elif escape and s.startswith(escape, i):
                i += len(escape) + (2 if s.startswith("\r\n", i + len(escape)) else 1)
            elif s[i] == "\n" and close == '"' and self.ext not in (".rs", ".php"):
                return i
            else:
                i += 1
        return self.n

    def code_in(self, i, shut):
        """The offset after the code inside a string, up to its closing bracket."""
        opened, depth = {")": "(", "}": "{"}[shut], 0
        while i < self.n:
            c = self.s[i]
            j = self.c_string(i)
            if j:
                i = j
                continue
            if self.s.startswith("//", i) or self.s.startswith("/*", i):
                i = self.line_end(i) if self.s[i + 1] == "/" else self.block(i)
                continue
            if c == shut:
                if not depth:
                    return i + 1
                depth -= 1
            depth += c == opened
            i += 1
        return self.n

    def c_string(self, i):
        """The offset after the string literal that starts at i, or None when there is none."""
        s, ext = self.s, self.ext
        c = s[i]
        if c not in "\"'`#$@Rrbc/":
            return None
        if ext == ".swift":
            m = re.compile(r'(#*)("""|")').match(s, i)
            if m:
                return self.text_in(m.end(), m[2] + m[1], "\\" + m[1], "\\" + m[1] + "(", ")")
            m = re.compile(r"(#+)/").match(s, i)
            if m:
                return self.until(m.end(), "/" + m[1])
            if c == "/" and s[i + 1:i + 2] not in ("", " ", "\t", "\n", "/", "*", "="):
                k = i - 1
                while k >= 0 and s[k] in " \t":
                    k -= 1
                word = re.search(r"(\w*)$", s[max(0, k - 11):k + 1])[1]
                if k < 0 or s[k] in "(,=[{:;!&|?~\n" or word in (
                        "return", "case", "in", "try", "await", "if", "guard", "where", "while", "else", "is", "as"):
                    return self.regex(i)
            return None
        if ext in (".kt", ".kts") and c == "`":  # a name such as `parses https://example.com`
            j = s.find("`", i + 1, self.line_end(i))
            return j + 1 if j > 0 else None
        if ext in (".kt", ".kts") and c == '"':
            if s.startswith('"""', i):
                j = self.text_in(i + 3, '"""', "", "${", "}")
                while s.startswith('"', j):
                    j += 1
                return j
            return self.text_in(i + 1, '"', "\\", "${", "}")
        if ext == ".cs":
            m = re.compile(r'(\$*)("{3,})').match(s, i)
            if m:
                return self.until(m.end(), m[2])
            m = re.compile(r'(\$@|@\$|@|\$)?"').match(s, i)
            if m:
                kind = m[1] or ""
                if "@" not in kind:
                    return self.text_in(m.end(), '"', "\\", "{" if kind else "", "}")
                j = m.end()
                while j < self.n:
                    if s.startswith('""', j):
                        j += 2
                    elif s[j] == '"':
                        return j + 1
                    elif kind != "@" and s[j] == "{" and not s.startswith("{{", j):
                        j = self.code_in(j + 1, "}")
                    else:
                        j += 2 if s.startswith("{{", j) else 1
                return self.n
        if ext == ".rs" and c in "rbc" and not (i and (s[i - 1].isalnum() or s[i - 1] == "_")):
            m = re.compile(r'[bc]?r(#*)"').match(s, i)
            if m:
                return self.until(m.end(), '"' + m[1])
        if c == "R" and ext in (".cc", ".cpp", ".cxx", ".hpp", ".hh", ".h"):
            m = re.compile(r'R"([^()\\\s]{0,16})\(').match(s, i)
            if m:
                return self.until(m.end(), ")" + m[1] + '"')
        if c == '"' and ext in TRIPLE and s.startswith('"""', i):
            return self.text_in(i + 3, '"""', "\\")
        if c == "'" and ext in (".dart", ".groovy", ".gradle"):
            return self.until(i + 3, "'''") if s.startswith("'''", i) else self.quoted(i)
        if c == "`" and ext == ".go":
            return self.until(i + 1, "`")
        if c == '"':
            return self.quoted(i, multiline=ext == ".rs")
        if c == "'":
            m = re.compile(r"'(?:\\[^\n]{1,10}?|[^\\'\n])'").match(s, i)
            return m.end() if m else None  # otherwise a Rust lifetime, or a digit separator
        return None

    def c_like(self):
        s, i = self.s, 0
        joined = self.ext in (".c", ".h", ".cc", ".cpp", ".cxx", ".hpp", ".hh", ".m", ".mm")
        while i < self.n:
            if s.startswith("//", i):
                j = self.line_end(i)
                while joined and s[j - 1] == "\\" and j < self.n:  # a backslash carries the comment on
                    j = self.line_end(s.find("\n", j) + 1)
                i = self.comment(i, j, "line")
            elif s.startswith("/*", i):
                i = self.comment(i, self.block(i), "block")
            else:
                j = self.c_string(i)
                i = self.string(i, j) if j else i + 1

    def hash_like(self):
        s, ext, docs = self.s, self.ext, []
        i = self.string(0, self.line_end(0)) if s.startswith("#!") else 0
        while i < self.n:
            c = s[i]
            if c == "\n" and docs:
                i += 1
                for indent, word in docs:
                    m = re.compile("^" + indent + re.escape(word) + r"\r?$", re.M).search(s, i)
                    i = self.string(i, m.end() if m else self.n)
                docs = []
                continue
            if ext == ".rb" and s.startswith("=begin", i) and (i == 0 or s[i - 1] == "\n"):
                m = re.compile(r"^=end.*$", re.M).search(s, i)
                i = self.comment(i, m.end() if m else self.n, "block")
            elif ext == ".ps1" and s.startswith("<#", i):
                i = self.comment(i, self.block(i, "<#", "#>"), "block")
            elif ext == ".tf" and s.startswith("//", i):
                i = self.comment(i, self.line_end(i), "line")
            elif ext == ".tf" and s.startswith("/*", i):
                i = self.comment(i, self.block(i), "block")
            elif c == "#" and (i == 0 or s[i - 1].isspace() or s[i - 1] in ";&|)"):
                i = self.comment(i, self.line_end(i), "line")
            elif c == "\\" and ext != ".ps1":
                i += 2
            elif c in "'\"":
                if ext in (".ex", ".exs") and s.startswith('"""', i):
                    i = self.string(i, self.until(i + 3, '"""'))
                elif c == "'" and ext in (".sh", ".bash", ".zsh", ".ps1"):
                    i = self.string(i, self.until(i + 1, "'"))
                else:
                    i = self.string(i, self.quoted(i, multiline=True))
            elif c == "<" and ext in (".sh", ".bash", ".zsh", ".rb", ".pl", ".tf"):
                m = re.compile(r"<<([-~]?)[ \t]*(?:([\"'])([^\"'\n]+)\2|\\?([A-Za-z_][\w.-]*))").match(s, i)
                word = m and (m[3] or m[4])
                if m and not s.startswith("<<<", i) and (ext != ".rb" or word.isupper()):
                    docs.append(("" if not m[1] else r"\t*" if ext in (".sh", ".bash", ".zsh") else r"[ \t]*", word))
                    i = m.end()
                else:
                    i += 1
            else:
                i += 1

    def php(self):
        s, i = self.s, 0
        while i < self.n:
            j = s.find("<?", i)
            html = re.compile(r"<!--.*?-->", re.S)
            for m in html.finditer(s, i, self.n if j < 0 else j):
                self.comment(m.start(), m.end(), "html")
            if j < 0:
                return
            i = j + 2
            while i < self.n and not s.startswith("?>", i):
                c = s[i]
                if s.startswith("//", i) or (c == "#" and not s.startswith("#[", i)):
                    close = s.find("?>", i, self.line_end(i))
                    i = self.comment(i, close if close > 0 else self.line_end(i), "line")
                elif s.startswith("/*", i):
                    i = self.comment(i, self.block(i), "block")
                elif c in "'\"`":
                    i = self.string(i, self.quoted(i, multiline=True))
                elif s.startswith("<<<", i):
                    m = re.compile(r"<<<\s*[\"']?(\w+)[\"']?").match(s, i)
                    done = m and re.compile(r"^[ \t]*" + m[1] + r"(?=[ \t]*[;,)\].]?[ \t]*\r?$)", re.M).search(s, m.end())
                    i = self.string(i, done.end()) if done else i + 3
                else:
                    i += 1
            i += 2

    def dashes(self):  # SQL and Lua
        s, i, lua = self.s, 0, self.ext == ".lua"
        while i < self.n:
            m = lua and re.compile(r"(--)?\[(=*)\[").match(s, i)
            if m:
                stop = self.until(m.end(), "]" + m[2] + "]")
                i = self.comment(i, stop, "block") if m[1] else self.string(i, stop)
            elif s.startswith("--", i):
                i = self.comment(i, self.line_end(i), "line")
            elif not lua and s.startswith("/*", i):
                i = self.comment(i, self.block(i), "block")
            elif s[i] in "'\"":
                i = self.string(i, self.quoted(i, multiline=not lua))
            else:
                i += 1

    def python(self):
        lines = self.s.split("\n")
        starts = [0]
        for line in lines:
            starts.append(starts[-1] + len(line) + 1)
        at = lambda pos: starts[pos[0] - 1] + pos[1]  # noqa: E731
        tokens = []
        fstring = getattr(tokenize, "FSTRING_START", None)
        for t in tokenize.generate_tokens(io.StringIO(self.s, newline="\n").readline):
            tokens.append(t)
        comments, strings, depth, opened = [], [], 0, 0
        for t in tokens:
            if t.type == tokenize.COMMENT:
                end = at(t.end)
                comments.append(Comment(at(t.start), end - (self.s[end - 1] == "\r"), "line"))
            elif t.type == tokenize.STRING:
                strings.append((at(t.start), at(t.end)))
            elif fstring and t.type == fstring:
                opened, depth = (at(t.start) if not depth else opened), depth + 1
            elif fstring and t.type == tokenize.FSTRING_END:
                depth -= 1
                if not depth:
                    strings.append((opened, at(t.end)))
        for node in ast.walk(ast.parse(self.s)):
            if not isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                continue
            body = getattr(node, "body", None)
            if body and isinstance(body[0], ast.Expr) and isinstance(
                    getattr(body[0].value, "value", getattr(body[0].value, "s", None)), str):
                e = body[0]
                col = lambda ln, off: len(lines[ln - 1].encode("utf-8")[:off].decode("utf-8"))  # noqa: E731
                start = starts[e.lineno - 1] + col(e.lineno, e.col_offset)
                end = starts[e.end_lineno - 1] + col(e.end_lineno, e.end_col_offset)
                comments.append(Comment(start, end, "doc"))
                strings = [x for x in strings if not (start <= x[0] < end)]
        if self.s.startswith("#!"):
            comments = [c for c in comments if c.start]
        self.comments, self.strings = comments, strings

    def python_loose(self):
        """For a file that this Python can't parse, such as one with newer syntax."""
        self.loose = True
        s, i = self.s, 0
        while i < self.n:
            if s[i] == "#":
                i = self.comment(i, self.line_end(i), "line")
            elif s[i] in "'\"":
                q = s[i] * 3
                i = self.string(i, self.until(i + 3, q) if s.startswith(q, i) else self.quoted(i))
            else:
                i += 1

    def run(self):
        if self.ext in JS:
            # A shebang isn't a comment that anybody could delete.
            self.js(self.string(0, self.line_end(0)) if self.s.startswith("#!") else 0)
        elif self.ext in MARKUP:
            self.markup()
        elif self.ext in C_LIKE:
            self.c_like()
        elif self.ext in STYLE:
            self.style(0, self.n, self.ext != ".css")
        elif self.ext in HASH:
            self.hash_like()
        elif self.ext == ".php":
            self.php()
        elif self.ext in (".sql", ".lua"):
            self.dashes()
        elif self.ext in (".py", ".pyi"):
            try:
                self.python()
            except (SyntaxError, tokenize.TokenError, ValueError, IndexError, RecursionError, MemoryError):
                self.comments, self.strings = [], []
                self.python_loose()
        self.comments.sort()
        self.strings.sort()
        return self


def lex(text, ext):
    """Lex one file. `failed` is True when it nests too deeply to read, and then it has no comments."""
    lexer = Lexer(text, ext.lower())
    lexer.failed = False
    try:
        return lexer.run()
    except RecursionError:
        lexer.failed, lexer.comments, lexer.strings = True, [], []
        return lexer


def strip_comments(text, lexed):
    """Return the text with each comment blanked out. Offsets and lines stay the same."""
    out, at = [], 0
    for c in lexed.comments:
        out.append(text[at:c.start])
        out.append(re.sub(r"[^\r\n]", " ", text[c.start:c.end]))
        at = c.end
    out.append(text[at:])
    return "".join(out)


def code_lines(text, lexed):
    """The code without comments, blank lines and layout, as a list to compare.

    Strings stay as they are. Spaces go unless they sit between two words, and
    Python and other whitespace-sensitive files keep their indent.
    """
    marks = []

    def mark(m_start, m_end):
        marks.append(text[m_start:m_end])
        return "\x00%d\x00" % (len(marks) - 1)

    out, at = [], 0
    items = [(c.start, c.end, True) for c in lexed.comments] + [(a, b, False) for a, b in lexed.strings]
    for start, end, is_comment in sorted(items):
        if start < at:
            continue
        out.append(text[at:start])
        if is_comment:
            out.append("\n" if "\n" in text[start:end] else " ")
        else:
            out.append(mark(start, end))
        at = end
    out.append(text[at:])
    keep_indent = lexed.ext in (".py", ".pyi")
    lines = []
    for line in "".join(out).split("\n"):
        body = re.sub(r"\s+", " ", line.strip())
        # `a - -b` isn't `a--b`, so a space between two operators stays.
        body = re.sub(r"(?<=[-+*/&|<>=!?.:%^~]) (?=[-+*/&|<>=!?.:%^~])", "\x01", body)
        body = re.sub(r" (?![\w$\x00])|(?<![\w$\x00]) ", "", body).replace("\x01", " ")
        if body:
            indent = line[:len(line) - len(line.lstrip())] if keep_indent else ""
            body = re.sub(r"\x00(\d+)\x00", lambda m: marks[int(m[1])], body)
            lines.append(indent + body)
    return lines


# Listing files

SKIP_DIRS = {"node_modules", "vendor", "third_party", "third-party", "Pods", "Carthage", "dist",
             "build", ".git", ".next", ".nuxt", ".output", ".svelte-kit", "coverage",
             "__pycache__", ".venv", "venv", "target", "DerivedData"}
GENERATED = re.compile(r"@generated|Code generated .{0,80}DO NOT EDIT|auto-?generated (?:file|by)[^\n]{0,60}do not (?:edit|modify)", re.I)
TEST = re.compile(r"(?:^|/)(?:__tests__|__mocks__|tests?|specs?|e2e|fixtures?|[A-Za-z]*Tests)/|"
                  r"\.(?:test|spec|stories)\.|(?:^|/)test_[^/]*\.py$|_test\.(?:py|go|rb)$|_spec\.rb$|"
                  r"Tests?\.(?:swift|kt|java|cs)$")
MAX_BYTES = 1500000


def is_test(path):
    return bool(TEST.search(path))


def git(root, *args):
    run = subprocess.run(["git", "-C", root, "-c", "core.quotepath=off"] + list(args),
                         stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if run.returncode:
        raise RuntimeError(run.stderr.decode("utf-8", "replace").strip() or "git failed")
    return run.stdout.decode("utf-8", "replace")


def repo_root(start="."):
    try:
        return git(start, "rev-parse", "--show-toplevel").strip()
    except (RuntimeError, OSError):
        return os.path.abspath(start)


def list_files(root):
    """Tracked files plus new files git doesn't ignore, or every file without git."""
    try:
        out = git(root, "ls-files", "-z", "--cached", "--others", "--exclude-standard")
        return sorted({f for f in out.split("\0") if f})
    except (RuntimeError, OSError):
        found = []
        for folder, dirs, names in os.walk(root):
            dirs[:] = sorted(d for d in dirs if d not in SKIP_DIRS)
            found += [os.path.relpath(os.path.join(folder, n), root).replace(os.sep, "/") for n in names]
        return sorted(found)


def skip_reason(path):
    parts = path.split("/")
    if any(p in SKIP_DIRS for p in parts[:-1]):
        return "vendored or built"
    if re.search(r"\.min\.(?:js|css)$|\.(?:bundle|chunk)\.js$", path):
        return "minified"
    if re.search(r"(?:\.pb\.go|_pb2\.py|\.g\.dart|\.designer\.cs|\.snap)$", path) or "generated" in parts:
        return "generated"
    return None


def utf8_output():
    """Names and code can hold any character, and a Windows console can't print them all."""
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")


def inside(root, path):
    """The full path of a file in the repository, or None when it leaves it, also through a link."""
    top = os.path.realpath(root)
    full = os.path.normpath(os.path.join(top, path))
    parent = os.path.dirname(full)
    try:
        if os.path.commonpath([top, full]) != top or os.path.normcase(os.path.realpath(parent)) != os.path.normcase(parent):
            return None
    except ValueError:  # another drive
        return None
    return full


def read_text(root, path):
    """Return a file's text with its own line endings, or None when it isn't readable text."""
    full = inside(root, path)
    try:
        if not full or os.path.islink(full) or not os.path.isfile(full) or os.path.getsize(full) > MAX_BYTES:
            return None
        with open(full, encoding="utf-8", newline="") as f:
            text = f.read()
    except (OSError, UnicodeDecodeError):
        return None
    return None if "\0" in text else text


def in_scope(path, scopes):
    """True when path is a scope, sits inside one, or matches one as a glob."""
    for scope in scopes:
        scope = scope.replace(os.sep, "/")
        while scope.startswith("./"):
            scope = scope[2:]
        scope = scope.rstrip("/")
        if scope in ("", ".", "all") or path == scope or path.startswith(scope + "/"):
            return True
        if any(ch in scope for ch in "*?["):
            pattern = re.escape(scope).replace(r"\*\*/", "(?:.*/)?").replace(r"\*\*", ".*")
            pattern = pattern.replace(r"\*", "[^/]*").replace(r"\?", "[^/]")
            pattern = re.sub(r"\\\[(\\?[!^])?([^\]/]+?)\\\]", lambda m: "[" + ("^" if m[1] else "")
                             + m[2].replace("\\-", "-") + "]", pattern)
            if re.fullmatch(pattern + "(?:/.*)?", path):
                return True
    return False


def check_scopes(root, scopes):
    """Stop when a path or glob matches no file, so a typo doesn't look like a clean result."""
    files = list_files(root)
    missing = [s for s in scopes or [] if not any(in_scope(f, [s]) for f in files)]
    if missing:
        raise RuntimeError("no file matches: " + ", ".join(missing) + ". Give paths from the repository root.")


def blank_strings(text, lexed):
    """Return the text with the inside of each string blanked out. Offsets stay the same."""
    out, at = [], 0
    for start, end in lexed.strings:
        if start < at or end - start < 3:
            continue
        out.append(text[at:start + 1])
        out.append(re.sub(r"[^\r\n]", " ", text[start + 1:end - 1]))
        at = end - 1
    out.append(text[at:])
    return "".join(out)


def is_dense(text):
    """True for a file with a very long line, which is minified code or data. Patterns are slow on those."""
    return any(len(line) > 5000 for line in text.split("\n"))


class Lines:
    """Turns an offset into a 1-based line number."""

    def __init__(self, text):
        self.starts = [0] + [m.end() for m in re.finditer("\n", text)]

    def __call__(self, offset):
        return bisect.bisect_right(self.starts, offset)
