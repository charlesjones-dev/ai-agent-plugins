#!/usr/bin/env python3
"""Run ai-design's measure.mjs on generated images and on the canvas template.

Run from the repository root:

    python3 scripts/test-design-taste.py

The script is plugins/ai-design/skills/design-taste/measure.mjs. It needs Node 18 or later.
The cases that drive a browser need Chrome, Chromium, Edge or Brave (or CHROME_PATH), and
are skipped when none is found.

Without a browser:
- measure.mjs and canvas.js parse;
- the consent banner script declines or hides a banner and has no accept pattern;
- `site` refuses a file:// URL, so a page can't be read from disk.

With a browser:
- `image` gives a generated two-color PNG's palette with the right shares, and a grid;
- `pick` returns exact colors;
- `check` fails the unfilled template and names its placeholders;
- `check` keeps a piece's shot inside the output folder when the piece id holds `../`;
- a command exits promptly after it finishes, with no timer keeping it alive;
- a browser path that can't start fails cleanly and leaves no temporary profile;
- no temporary Chrome profile is left behind.

Exits 1 and lists every failure. Standard library only.
"""

import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILL = ROOT / "plugins" / "ai-design" / "skills" / "design-taste"
MEASURE = SKILL / "measure.mjs"
CANVAS = SKILL / "canvas"

failures = []


def expect(cond, message):
    if not cond:
        failures.append(message)


def run(*args, timeout=120):
    return subprocess.run(
        ["node", str(MEASURE), *map(str, args)],
        capture_output=True, text=True, timeout=timeout,
    )


def write_png(path, width, height, pixel):
    """Write an RGB PNG. pixel(x, y) returns a 3-byte color."""
    rows = b"".join(
        b"\x00" + b"".join(pixel(x, y) for x in range(width)) for y in range(height)
    )

    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    path.write_bytes(
        b"\x89PNG\r\n\x1a\n"
        + chunk(b"IHDR", struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0))
        + chunk(b"IDAT", zlib.compress(rows))
        + chunk(b"IEND", b"")
    )


def find_browser():
    if os.environ.get("CHROME_PATH") and Path(os.environ["CHROME_PATH"]).exists():
        return True
    candidates = [
        "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
        "/Applications/Chromium.app/Contents/MacOS/Chromium",
        "/Applications/Brave Browser.app/Contents/MacOS/Brave Browser",
        "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge",
    ]
    if any(Path(c).exists() for c in candidates):
        return True
    return any(shutil.which(n) for n in ("google-chrome", "google-chrome-stable", "chromium", "chromium-browser", "microsoft-edge", "brave-browser"))


def profiles():
    return {p.name for p in Path(tempfile.gettempdir()).glob("taste-*") if not p.name.startswith("taste-check")}


def static_cases():
    for f in (MEASURE, CANVAS / "canvas.js"):
        r = subprocess.run(["node", "--check", str(f)], capture_output=True, text=True)
        expect(r.returncode == 0, f"{f.name} doesn't parse: {r.stderr.strip()}")

    src = MEASURE.read_text()
    m = re.search(r"const CONSENT = `(.*?)`\n", src, re.S)
    expect(m is not None, "measure.mjs has no CONSENT script")
    if m:
        consent = m.group(1)
        expect(not re.search(r"\^\((accept|allow|agree)", consent), "the consent script still matches accept buttons")
        expect("reject" in consent and "display', 'none'" in consent, "the consent script no longer declines or hides a banner")
        expect("type=submit" not in consent, "the consent script can click a submit input")

    with tempfile.TemporaryDirectory() as tmp:
        r = run("site", "file:///etc/hosts", tmp)
        expect(r.returncode != 0 and "http or https" in r.stderr, f"site accepted a file:// URL: {r.stdout[:200]} {r.stderr[:200]}")
        expect(not any(Path(tmp).iterdir()), "site wrote files for a refused URL")


def browser_cases():
    before = profiles()
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        png = tmp / "two.png"
        write_png(png, 40, 20, lambda x, y: bytes((0x11, 0x22, 0x33)) if x < 30 else bytes((0xDD, 0xEE, 0xFF)))

        r = run("image", png, tmp / "img")
        expect(r.returncode == 0, f"image failed: {r.stderr.strip()}")
        expect(re.search(r"#112233\s+75%", r.stdout) is not None, f"image palette is wrong: {r.stdout[:300]}")
        expect(re.search(r"#ddeeff\s+25%", r.stdout) is not None, f"image palette is wrong: {r.stdout[:300]}")
        expect((tmp / "img" / "grid.png").exists(), "image wrote no grid.png")

        import time
        started = time.monotonic()
        r = run("pick", png, "5,5", "35,5")
        expect(time.monotonic() - started < 15, f"pick took {time.monotonic() - started:.1f} s; a timer may keep the process alive")
        expect("5,5  #112233" in r.stdout and "35,5  #ddeeff" in r.stdout, f"pick returned wrong colors: {r.stdout}")

        env = {**os.environ, "CHROME_PATH": os.devnull}
        r = subprocess.run(["node", str(MEASURE), "pick", str(png), "1,1"], capture_output=True, text=True, timeout=60, env=env)
        expect(r.returncode != 0 and "ENOENT" not in r.stderr and ("spawn" in r.stderr or "EACCES" in r.stderr), f"a browser path that can't start didn't fail at spawn: {r.stderr.strip()[:200]}")

        canvas = tmp / "canvas"
        shutil.copytree(CANVAS, canvas)
        r = run("check", canvas / "index.html", tmp / "check")
        expect(r.returncode != 0, "check passed the unfilled template")
        expect("template placeholders" in r.stdout, f"check didn't name the placeholders: {r.stdout[:300]}")
        expect("cut off" not in r.stdout, f"check warned that a template piece is cut off: {r.stdout[:400]}")

        clipped = tmp / "clipped"
        shutil.copytree(CANVAS, clipped)
        html = (clipped / "index.html").read_text()
        piece = (
            '<template id="clipped-text" data-name="Card · clipped" data-w="300" data-h="80">'
            '<style>:host { display: block; height: 100%; background: #fff; } p { margin: 0; height: 40px; overflow: hidden; font: 16px/20px sans-serif; }</style>'
            '<p>' + "Words that run past the box. " * 12 + '</p>'
            '</template>\n'
            '<template id="bleed-deco" data-name="Card · bleed" data-w="300" data-h="80">'
            '<style>:host { display: block; position: relative; height: 100%; background: #fff; }</style>'
            '<span style="position:absolute;bottom:-60px;left:0;width:100px;height:100px;background:#eee"></span>'
            '<canvas style="position:absolute;left:0;top:0;width:300px;height:180px">Fallback text</canvas>'
            '</template>\n'
        )
        (clipped / "index.html").write_text(html.replace('<template id="palette"', piece + '<template id="palette"', 1))
        r = run("check", clipped / "index.html", tmp / "check-clipped")
        lines = [l for l in r.stdout.splitlines() if "cut off" in l]
        expect(any("clipped-text" in l for l in lines), f"check missed text clipped in its own box: {r.stdout[:400]}")
        expect(not any("clipped-text" not in l for l in lines), f"check flagged a piece that isn't cut off: {lines}")

        html = (canvas / "index.html").read_text()
        html = html.replace('<template id="palette"', '<template id="../../escape"', 1)
        (canvas / "index.html").write_text(html)
        out = tmp / "deep" / "check"
        run("check", canvas / "index.html", out)
        expect(not (tmp / "escape.png").exists() and not (tmp / "deep" / "escape.png").exists(), "check wrote a shot outside its output folder")
        expect(any(p.name.endswith("escape.png") for p in out.glob("*.png")), "check didn't shoot the renamed piece inside its output folder")


    left = profiles() - before
    expect(not left, f"temporary Chrome profiles left behind: {sorted(left)}")


def main():
    if not shutil.which("node"):
        print("SKIP: node not found")
        return 0
    static_cases()
    if find_browser():
        browser_cases()
    else:
        print("SKIP: no Chromium browser found, so the browser cases didn't run")
    if failures:
        print(f"FAIL: {len(failures)} problem(s)")
        for f in failures:
            print(f"- {f}")
        return 1
    print("OK: design-taste measure.mjs")
    return 0


if __name__ == "__main__":
    sys.exit(main())
