# Using Axon

## On a website

Copy `Axon.woff2` and `axon.css` from a release next to your page and link the stylesheet:

```html
<link rel="stylesheet" href="axon.css">
<style>
  body { font-family: Axon, sans-serif; }
</style>
```

`axon.css` holds one rule:

```css
@font-face{font-family:Axon;src:url(Axon.woff2) format('woff2');font-display:swap}
```

If the font file lives somewhere else, write your own `@font-face` rule with that URL.

### One request instead of two

`axon.inline.css` contains the same rule with the font embedded as a data URL (about 12 kB). Link it in place of `axon.css`, or paste its contents into your own stylesheet, and the browser doesn't fetch a separate font file.

## Icons

Every icon can be written two ways:

| Method | Example | Notes |
| --- | --- | --- |
| By name | `:arrow-right:` | Readable in the source. Needs ligatures, which browsers apply by default. |
| By code point | `&#xe00e;` | Works wherever the font is applied, including apps that don't support ligatures. |

`icons.json` maps each name to its code point as four hexadecimal digits:

```json
{"home": "e000", "search": "e001", "menu": "e002"}
```

Code points start at U+E000 in the Private Use Area and follow the order in `src/icons.py`. They don't change between releases: new icons are added at the end.

Icons are as tall as capital letters and sit on the baseline, so they need no vertical adjustment next to text. Set their size and color with `font-size` and `color`.

Screen readers read a named icon as its typed text (`:download:`) and may skip or misread a private-use character. For an icon that carries meaning, add a text label; for a decorative one, hide it:

```html
<button aria-label="Export"><span aria-hidden="true">:download:</span></button>
```

## Ligatures

| Type | Get | Type | Get |
| --- | --- | --- | --- |
| `->` | → | `<-` | ← |
| `<->` | ↔ | `=>` | ⇒ |
| `!=` | ≠ (wide) | `==` | joined double bar |
| `<=` | ≤ | `>=` | ≥ |
| `===` | ≡ (wide) | `...` | … |
| `--` | – | `---` | — |
| `<<` | « | `>>` | » |
| `+-` | ± | `<3` | heart icon |
| `ff` `fi` `fl` `tt` | joined letters | | |

The characters in your text stay as typed; only their appearance changes. Copying the text copies the original characters.

### Turning ligatures off

Ligatures and icon names use the OpenType `liga` feature. To show the typed characters, for example in a code sample:

```css
code { font-variant-ligatures: none; }
```

This also turns off icons typed by name. Icons written as code points still appear.

## On the desktop

Install `Axon.ttf` the way your system installs any font. Icons by code point work in every app. Ligatures and icons by name work in apps that apply standard ligatures; some editors and terminals need a setting for that, and some don't support it.

## Characters

Axon covers printable ASCII, the accented letters of Western European languages (for example `é`, `ñ`, `ü`, `ç`, `å`), curly quotes, dashes, the ellipsis, the bullet, `€`, `°`, `×`, `÷`, `±`, `≠`, `≤`, `≥`, `≡`, `«`, `»`, and the arrows `←` `→` `↔` `↑` `↓` `⇒`. It does not include `ß`, `æ`, `ø`, `œ`, `¡`, or `¿`. A character outside this set falls back to the next font in your `font-family` list.

There is no kerning table, so pairs such as "To" are spaced by their side bearings alone.
