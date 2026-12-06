# Third-party notices

This plugin is adapted from extract-taste, a skill in [ibelick/skills](https://github.com/ibelick/skills) by Julien Thibeaut (Ibelick). It is used under the MIT License below. The adapted versions differ from the original: the skill's text is rewritten, it finds its files from its own folder so it runs in Claude Code, Codex and Cursor, it treats the source as untrusted content, `measure.mjs` declines or hides a cookie banner instead of accepting it and runs Chrome with less background traffic and safer cleanup, and the canvas meets more of WCAG 2.2 AA. The table lists what came from where.

Source: https://github.com/ibelick/skills at commit `aa3806d9817883d1c9d7a0a31d14d22d2da06571`.

| File in this plugin | Adapted from (ibelick/skills `skills/extract-taste/`) |
|---------------------|--------------------------------------------------------|
| `skills/design-taste/SKILL.md` | `SKILL.md` |
| `skills/design-taste/measure.mjs` | `measure.mjs` (changed: a consent banner is declined or hidden, never accepted; Chrome's background traffic and downloads are off; a crashed or missing browser never hangs or leaks the temp profile; timers never keep the process alive; page dialogs are dismissed; commands time out; the cut-off warning ignores type that overflows only its own line box; `site` takes only http and https; `check` names its shots safely and writes to a private temp folder) |
| `skills/design-taste/canvas/canvas.js` | `canvas/canvas.js` (changed: label contrast, 24 px handles and name targets, a zoom button name that matches its label, a named region, and pan buttons as a single-pointer option, a wrapping toolbar at narrow widths, and full-contrast "Copied" text) |
| `skills/design-taste/canvas/index.html` | `canvas/index.html` (changed: the canvas label color, for contrast, and the example Type scale's first-row rule) |

## ibelick/skills license

```text
MIT License

Copyright (c) 2026 Julien Thibeaut

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
