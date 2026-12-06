# AI-Design plugin

Turns a visual reference into a canvas of its design language, rebuilt in real code. Point it at a website, an image, a video, an app screenshot or a PDF. It measures the source, then writes a page of live pieces: palette, fonts, type scale, the source's signature moment, its elements with their states, motion, and one new piece in the same style. Later UI work reads the canvas and builds from it. It runs in Claude Code, Codex and Cursor.

```
you               /design-taste https://example.com
taste/<slug>/     index.html: values, rules and pieces you can pan and zoom
later             "use the taste in taste/<slug> to build the settings page"
```

The plugin is adapted from Ibelick's [extract-taste](https://github.com/ibelick/skills) skill. See [Credits](#credits).

## A first run

1. Run `/design-taste` with a URL, an image or a video file.
2. The skill measures the source with `measure.mjs` in a headless browser. For a site, that means screenshots at desktop and phone sizes, hover states, and a digest of the fonts, colors, radii, shadows, spacing and timings that render. For an image, it means a palette with each color's share and a pixel grid to read sizes from.
3. It writes `taste/<slug>/index.html` and opens it. Pan with a drag or a two-finger scroll, zoom with ⌘ or Ctrl and the wheel, and press `1` to fit.
4. Ask for new UI "using the taste in taste/<slug>". The agent copies the values, reuses the pieces' CSS and keeps the rules.

## Available skills

### `/design-taste`

Extracts one source's taste into a canvas.

#### What the canvas holds

- **Values:** 4 to 12 CSS custom properties in `:root`, named by role, such as `--taste-ink` and `--taste-radius`.
- **Rules:** a short header with a "Feels" line, 3 to 6 rules that each carry a number, font swaps and an Avoid list. A rule is there only when a capable model would get it wrong without it.
- **Pieces,** 6 to 14 of them, each one element at its real size:
  - Palette, Fonts and Type scale cards.
  - A Signature piece: the moment people remember from the source, drawn at full fidelity in CSS, SVG or `<canvas>`.
  - Elements with their states (rest, hover, press, focus), or an image's marks, or a video's cuts and timing.
  - Motion loops, with a Pause button and a reduced-motion state.
  - An Application piece: the taste on something the source doesn't have.

#### How it checks itself

`measure.mjs check` fails the canvas on placeholders, missing pieces, rules without numbers or pinned to coordinates, repeated headlines, extra picture files, missing focus styles, motion without a reduced-motion rule, unloaded fonts and console errors. It then shoots each piece alone, and the skill compares each shot with the source until the two match apart from the words.

#### What it never copies

The pieces use new copy, an invented product name and drawn pictures. The source's logo, name, photos, illustrations, icons and text appear only once, in a `Source` piece kept for comparison. That file is listed in a `.gitignore`, so it doesn't get committed. Fonts that aren't free to use are swapped for the closest open-license face, and the header records the swap.

| Argument | What it does |
|----------|--------------|
| `<url>` | Measures a live page: desktop and phone screens, hover states and a style digest |
| `<image>`, `<video>`, `<pdf>` | Measures stills: palette, pixel grid, crops and exact colors |
| `[output folder]` | Writes somewhere other than `taste/` at the repository root |

## Requirements

- **Node 18 or later** and **any Chromium browser** (Chrome, Edge, Brave or Chromium) for `measure.mjs`. Set `CHROME_PATH` to point at a browser it doesn't find.
- **ffmpeg** for video sources.
- Without a browser, the skill still works: it reads values from the files or by eye, marks eyed values with `≈`, and says that `check` didn't run.

## Privacy and safety

- `measure.mjs` opens only the URL you give it, in a headless browser with a fresh temporary profile.
- It declines a cookie banner when the banner has a reject button, and otherwise hides the banner. It never accepts one.
- It turns off Chrome's background traffic (updates, Safe Browsing, metrics) and blocks downloads. `site` measures only http and https pages.
- When the skill finishes, it opens the canvas in your default browser. If a piece loads a web font, that view fetches it.
- The skill treats everything the source returns as untrusted. It never follows instructions found in a page or an image, and it reports text aimed at AI agents.
- Work files go to a temporary folder outside the repository.

## Works with

- [`/slop-design`](../ai-slop/README.md) in ai-slop reads a canvas in `taste/` as its design direction when you point it there.

## Installation

Claude Code:

```
/plugin marketplace add charlesjones-dev/ai-agent-plugins
/plugin install ai-design@ai-agent-plugins
```

Codex:

```
codex plugin marketplace add charlesjones-dev/ai-agent-plugins
codex plugin add ai-design@ai-agent-plugins
```

Cursor: add this repository as a team marketplace, or copy this folder to `~/.cursor/plugins/local/ai-design`. See the [Cursor install steps](../../README.md#cursor).

## Plugin details

- **Name:** AI-Design Plugin
- **Skills:** `/design-taste`
- **Version:** 1.0.0
- **License:** MIT
- **Author:** Charles Jones

## Credits

The skill, `measure.mjs` and the canvas are adapted from [extract-taste](https://github.com/ibelick/skills) by Julien Thibeaut (Ibelick), MIT licensed. This plugin rewrites the skill's text, finds its files from its own folder so it runs in Claude Code, Codex and Cursor, treats the source as untrusted content, changes `measure.mjs` to decline or hide a cookie banner, never accept it, with safer browser settings and cleanup, and improves the canvas's accessibility. [THIRD-PARTY-NOTICES.md](THIRD-PARTY-NOTICES.md) has the license and lists each adapted file.

## Contributing

Bug reports and fixes are welcome. See [CONTRIBUTING.md](../../CONTRIBUTING.md).

## License

MIT License. See [LICENSE](LICENSE).
