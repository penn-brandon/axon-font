# Axon

Axon is a single-weight geometric typeface for display and interface text, with built-in ligatures and 140 icons, in a 9 kB WOFF2 file.

[![Build](https://github.com/penn-brandon/axon-font/actions/workflows/build.yml/badge.svg)](https://github.com/penn-brandon/axon-font/actions/workflows/build.yml)
[![License: OFL-1.1](https://img.shields.io/badge/license-OFL--1.1-blue)](OFL.txt)

Axon sets headings, interface text, and icons from one file:

![Specimen of the Axon typeface showing the name as a heading, a row of interface buttons with icons, and a line of code with arrow ligatures and digits.](docs/images/hero.png)

## Features

- **One weight, drawn from strokes.** Every glyph is a few centre-line strokes: straight lines, and one quadratic curve for each rounded corner. That keeps the outlines to about 5,500 points for 328 glyphs.
- **140 icons in the text font.** Type `:name:` (for example `:home:` or `:arrow-right:`), or use the icon's private-use code point. Icons are cap-height, so they line up with the text around them.
- **Ligatures.** `->` `<-` `<->` `=>` `!=` `<=` `>=` `==` `===` `...` `--` `---` `<<` `>>` `+-` `<3`, and joined `ff` `fi` `fl` `tt`.
- **Coverage.** ASCII, the accented letters of Western European languages (but not `ß`, `æ`, `ø`, `œ`, `¡`, or `¿`), common punctuation, arrows, and maths signs. Digits are tabular.
- **Small.** About 9 kB as WOFF2 and 25 kB as TTF.
- **Left out on purpose.** There is no kerning table and no hinting, and there is one weight only. Each would add to the file size.

Typing the characters at the bottom of each cell produces the glyph above them:

![Grid of Axon ligatures, each glyph above the characters that produce it, such as an arrow above the characters hyphen and greater-than.](docs/images/ligatures.png)

All 140 icons, typed as `:name:`. The names and code points are also listed in `icons.json`:

![Grid of the 140 Axon icons with their names, starting with home, search, menu, close, check, and plus.](docs/images/icons.png)

The letters, digits, and punctuation, and one line of text from 12 px to 40 px:

![The Axon capitals, lowercase letters, digits, and punctuation, followed by one line of text set at six sizes from 12 to 40 pixels.](docs/images/glyphs.png)

## Install

Download the files from the [latest release](https://github.com/penn-brandon/axon-font/releases/latest). `Axon-v<version>.zip` contains everything in this table; `Axon.woff2` and `Axon.ttf` are also attached on their own.

| File | Use it for |
| --- | --- |
| `Axon.woff2` | Websites |
| `Axon.ttf` | Desktop installation and apps |
| `axon.css` | An `@font-face` rule that points at `Axon.woff2` |
| `axon.inline.css` | The same rule with the font embedded, so the browser makes no second request |
| `icons.json` | Each icon name and its code point |
| `specimen.html` | A self-contained specimen page |
| `OFL.txt` | The license |

To check a download, compare it with `SHA256SUMS` from the same release:

```sh
sha256sum -c SHA256SUMS --ignore-missing
```

## Use

Put `Axon.woff2` and `axon.css` in the same folder, then:

```html
<link rel="stylesheet" href="axon.css">
<style>
  body { font-family: Axon, sans-serif; }
</style>

<button>:download: Export</button>
<span>&#xe000;</span>
```

The button shows the download icon followed by "Export". The `span` shows the home icon by its code point.

Ligatures and icon names are on by default. To show the typed characters instead, turn them off:

```css
code { font-variant-ligatures: none; }
```

For desktop use, install `Axon.ttf`. Whether ligatures and icon names apply there depends on the app. See [docs/usage.md](docs/usage.md) for more.

## Build from source

You need Python 3.12 or later.

```sh
python -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt
python build.py
python -m unittest discover -s tests
```

On Windows, activate the environment with `.venv\Scripts\activate` instead. The build writes the font and web files to `dist/`.

- `src/letters.py`: letters, digits, punctuation, ligatures, and accents
- `src/icons.py`: the icons, on a 16 × 16 grid
- `src/engine.py`: turns stroke text into outlines

[docs/design.md](docs/design.md) explains the stroke syntax and how to add a glyph or an icon. New icons go at the end of `src/icons.py`, so existing code points never change.

## Contributing

Bug reports, glyph requests, and pull requests are welcome. See [CONTRIBUTING.md](CONTRIBUTING.md) for the setup and the checks to run.

## Changes

See [CHANGELOG.md](CHANGELOG.md).

## License

Copyright 2026 penn-brandon. The font and its sources are licensed under the [SIL Open Font License, Version 1.1](OFL.txt).

No Reserved Font Name is declared, so you can subset or convert the font and keep the name. If you change the design, please say that your version is modified.
