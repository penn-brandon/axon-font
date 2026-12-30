# How Axon is drawn

Axon has no drawn outlines. Each glyph is a short piece of text that describes centre-line strokes, and the build widens those strokes into shapes. This page explains the format so that you can change a glyph or add one.

## How the build works

1. `src/letters.py` and `src/icons.py` hold the stroke text for every glyph.
2. `src/engine.py` parses the text, widens each stroke to the pen weight (20 units), merges the strokes of a glyph into one shape, and replaces each marked corner with one quadratic curve.
3. `build.py` assembles the font: outlines, spacing, the character map, accented letters as references to a base letter and an accent, and the ligature feature. It then writes the TTF, the WOFF2, the CSS files, `icons.json`, and the specimen page to `dist/`.

The font uses 256 units per em. With a grid that small, almost every coordinate fits in one byte, which is part of why the file is small.

## Stroke syntax

Strokes are separated by `|`, and the tokens of a stroke by spaces.

| Token | Meaning |
| --- | --- |
| `x,y` | A point. Each coordinate can be an expression, such as `w/2` or `C-10`. |
| `x,y~r` | A point whose right-angle corner is rounded with radius `r`. |
| `x,y~` | The same, with the default radius. |
| `o` | Close the path. |
| `f` | Fill the polygon instead of stroking it. |
| `w=n` | Pen weight for this stroke. |
| `c=y`, `c=x`, `c=xy`, `c=n` | Clip the stroke to its own extent, which cuts diagonal ends flat. `n` turns clipping off. |

A stroke with a single point is a square dot.

Only right-angle corners between horizontal and vertical segments can be rounded. Diagonals meet at sharp joins.

## Letters

Coordinates are stroke centre lines in font units. These names are available:

| Name | Value | Meaning |
| --- | --- | --- |
| `C` | 160 | Cap height |
| `X` | 110 | x-height |
| `D` | -50 | Descender |
| `m`, `xm` | 80, 55 | Middle of the cap height and of the x-height |
| `w` | per glyph | The glyph's width |

Because the pen is 20 units wide, a stroke along `y = 0` sits on the baseline and reaches 10 units below its centre line.

The lowercase `n` is one stroke: up the stem, across the top, round the top-right corner, and down.

```python
g("n", "0,0 0,X w,X~32 w,0", w=84)
```

The capital `E` is two strokes: the outer shape and the middle bar.

```python
g("E", "w,C 0,C 0,0 w,0 | 0,m 78,m", w=86, r=8)
```

`l` and `r` set the left and right side bearings. Use the constants at the top of the file: `S` for a straight stem, `O` for a round side, `V` for a diagonal.

### Adding a letter, a ligature, or an accented letter

- **A character:** add a `g("…", "strokes")` line with the character as the key.
- **A ligature:** add the glyph under a name, such as `g("f_f", …)`, then map the typed sequence to it in `LIGATURES`. If the target is a character the font already has, map straight to that character.
- **An accented letter:** add a line to `COMPOSITES`, such as `"é": "e acute"`. The build centres the accent over the letter.

## Icons

Icons use a 16 × 16 grid in which one unit is 10 font units, so the pen is 2 units wide. The grid's bottom-left corner is `0,0` and `y` points up.

```python
icon("check", "0.5,8 5.5,3 15.5,13")
icon("lock", rr(1.5, 0.5, 14.5, 9.5, 2.5), "4.5,9.5 4.5,15.5~3.5 11.5,15.5~3.5 11.5,9.5")
```

Helpers in `src/icons.py`:

- `rr(x0, y0, x1, y1, r)`: a rounded rectangle
- `circ(cx, cy, r)`: a ring
- `dot(cx, cy, r)`: a filled dot
- `t=rot(k)` and `t=flipx`: reuse a drawing turned by `k` quarter turns or mirrored

### Adding an icon

Add the `icon(…)` call **at the end** of `src/icons.py`. An icon's code point is U+E000 plus its position in the file, so inserting one in the middle would move every icon after it. The build gives the new icon its `:name:` ligature and lists it in `icons.json` and the specimen.

## Checking your change

```sh
python build.py
python -m unittest discover -s tests
```

Then open `dist/specimen.html` in a browser and look at the glyph at several sizes, next to its neighbours.
