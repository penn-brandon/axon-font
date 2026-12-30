"""Builds the Axon font family into dist/.

    python build.py            build Axon.ttf, Axon.woff2, the CSS files, icons.json and specimen.html
    python build.py --version  print the release version and exit

Glyphs are described as centre-line strokes in src/letters.py and src/icons.py;
src/engine.py turns them into outlines. This script assembles the font tables,
the ligature feature and the web files.
"""

import base64
import json
import os
import sys

VERSION = "1.0.0"                      # release version; the tag is "v" + VERSION
if "--version" in sys.argv:
    print(VERSION)
    sys.exit(0)

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "src"))

from fontTools.fontBuilder import FontBuilder          # noqa: E402
from fontTools.pens.ttGlyphPen import TTGlyphPen       # noqa: E402
from fontTools.ttLib import TTFont, newTable           # noqa: E402

import engine                                           # noqa: E402
import icons                                            # noqa: E402
import letters                                          # noqa: E402
from specimen import specimen                           # noqa: E402

FAMILY = "Axon"
# OpenType font version, Google Fonts style: 1.0.0 -> 1.000, 1.2.3 -> 1.023
_major, _minor, _patch = VERSION.split(".")
FONT_VERSION = f"{_major}.{int(_minor):02d}{_patch}"
COPYRIGHT = "Copyright 2026 penn-brandon (https://github.com/penn-brandon/axon-font)"
LICENSE = ("This Font Software is licensed under the SIL Open Font License, Version 1.1. "
           "This license is available with a FAQ at: https://openfontlicense.org")
LICENSE_URL = "https://openfontlicense.org"
UPM, WEIGHT = 256, 20
ASCENT, DESCENT = 232, -64
CAP, XH = 180, 130                     # full stroke extent; the baseline cuts 10 units off
ICON_GRID, ICON_PAD, PUA = 10, 10, 0xE000
DIST = os.path.join(HERE, "dist")


def gname(key):
    """Glyph name for a letters.G key: one character -> uXXXX, anything else -> l.<key>."""
    if len(key) == 1:
        return "u%04X" % ord(key)
    return "l." + key


order, glyphs, metrics, cmap, bounds = [".notdef"], {}, {}, {}, {}


def add(name, geom, corners, dx, adv):
    """Draw a merged stroke shape as glyph `name`, shifted right by dx, with advance adv."""
    pen = TTGlyphPen(None)
    engine.draw(engine.contours(geom, corners, dx), pen)
    glyphs[name] = pen.glyph(dropImpliedOnCurves=True)
    b = geom.bounds
    bounds[name] = (b[0] + dx, b[2] + dx)
    metrics[name] = (int(round(adv)), int(round(b[0] + dx)))
    order.append(name)


# ---- text glyphs
for key, (spec, o) in letters.G.items():
    env = dict(letters.ENV, w=o["w"])
    geom, corners = engine.outline(engine.parse(spec, env), WEIGHT, "y")
    x0, _, x1, _ = geom.bounds
    if "adv" in o:
        adv = o["adv"]
        dx = (adv - (x1 - x0)) / 2 - x0
    else:
        dx = o["l"] - x0
        adv = x1 - x0 + o["l"] + o["r"]
    name = gname(key)
    add(name, geom, corners, round(dx), adv)
    if len(key) == 1:
        cmap[ord(key)] = name

order.append("space")
glyphs["space"] = TTGlyphPen(None).glyph()
metrics["space"] = (72, 0)
cmap[0x20] = "space"
for cp, key in letters.ALIASES.items():
    cmap[cp] = "space" if key == " " else gname(key)

# ---- accented letters: two references each, no outlines of their own
for ch, recipe in letters.COMPOSITES.items():
    base, acc = recipe.split()
    b, a = gname(base), gname(letters.ACCENTS[acc])
    bc = sum(bounds[b]) / 2
    ac = sum(bounds[a]) / 2
    dy = 0 if acc == "cedilla" or base.islower() or base == "dotlessi" else CAP - XH
    # a narrow base (I, i) grows so a wider accent cannot hit its neighbours
    adv, lsb = metrics[b]
    grow = max(0, int(round(bounds[a][1] - bounds[a][0] + 16 - adv)) // 2)
    pen = TTGlyphPen(dict.fromkeys(order))
    pen.addComponent(b, (1, 0, 0, 1, grow, 0))
    pen.addComponent(a, (1, 0, 0, 1, int(round(bc - ac)) + grow, dy))
    name = gname(ch)
    glyphs[name] = pen.glyph()
    metrics[name] = (adv + 2 * grow, min(lsb + grow, int(round(bounds[a][0] + bc - ac)) + grow))
    order.append(name)
    cmap[ord(ch)] = name

# ---- icons
icon_map = {}
for n, (name, (spec, t)) in enumerate(icons.I.items()):
    strokes = engine.parse(spec, {}, ICON_GRID)
    if t:
        strokes = engine.transform(strokes, lambda x, y: tuple(v * ICON_GRID for v in t(x / ICON_GRID, y / ICON_GRID)))
    geom, corners = engine.outline(strokes, WEIGHT, "n")
    gn = "i." + name.replace("-", "_")
    add(gn, geom, corners, ICON_PAD + WEIGHT // 2, 16 * ICON_GRID + WEIGHT + 2 * ICON_PAD)
    cmap[PUA + n] = gn
    icon_map[name] = PUA + n

# ---- .notdef
geom, corners = engine.outline(engine.parse("o 0,0 0,160 90,160 90,0", {}), WEIGHT)
pen = TTGlyphPen(None)
engine.draw(engine.contours(geom, corners, 25), pen)
glyphs[".notdef"] = pen.glyph()
metrics[".notdef"] = (140, 15)

# ---- ligatures
def seq(text):
    """The glyph names that typing `text` produces, as a feature-file sequence."""
    return " ".join(cmap[ord(c)] for c in text)


rules = [f"sub {seq(s)} by {gname(k)};" for s, k in letters.LIGATURES.items()]
rules += [f"sub {seq(':' + n + ':')} by i.{n.replace('-', '_')};" for n in icons.I]
rules += [f"sub {seq(s)} by i.{n.replace('-', '_')};" for s, n in icons.EXTRA_LIGATURES.items()]
fea = ("languagesystem DFLT dflt;\nlanguagesystem latn dflt;\nfeature liga {\n  "
       + "\n  ".join(rules) + "\n} liga;\n")

# ---- assemble
fb = FontBuilder(UPM, isTTF=True)
fb.setupGlyphOrder(order)
fb.setupCharacterMap(cmap)
fb.setupGlyf(glyphs)
fb.setupHorizontalMetrics(metrics)
fb.setupHorizontalHeader(ascent=ASCENT, descent=DESCENT)
fb.setupNameTable({"familyName": FAMILY, "styleName": "Regular",
                   "uniqueFontIdentifier": f"{FAMILY}-Regular-{FONT_VERSION}",
                   "fullName": FAMILY, "psName": f"{FAMILY}-Regular",
                   "version": f"Version {FONT_VERSION}", "copyright": COPYRIGHT,
                   "licenseDescription": LICENSE, "licenseInfoURL": LICENSE_URL}, mac=False)
fb.setupOS2(sTypoAscender=ASCENT, sTypoDescender=DESCENT, sTypoLineGap=0,
            usWinAscent=ASCENT, usWinDescent=-DESCENT, sxHeight=XH - WEIGHT // 2,
            sCapHeight=CAP - WEIGHT // 2, fsSelection=0x40 | 0x80, usWeightClass=400, version=4)
fb.setupPost(keepGlyphNames=False)
fb.addOpenTypeFeatures(fea)
gasp = newTable("gasp")
gasp.gaspRange = {0xFFFF: 0x000A}
fb.font["gasp"] = gasp
fb.font["head"].fontRevision = float(FONT_VERSION)

os.makedirs(DIST, exist_ok=True)
ttf = os.path.join(DIST, f"{FAMILY}.ttf")
woff2 = os.path.join(DIST, f"{FAMILY}.woff2")
fb.save(ttf)
f = TTFont(ttf)
f.flavor = "woff2"
f.save(woff2)

face = ("@font-face{{font-family:Axon;src:url({src}) format('woff2');"
        "font-display:swap}}\n")
with open(os.path.join(DIST, "axon.css"), "w", newline="\n") as fh:
    fh.write(face.format(src="Axon.woff2"))
b64 = base64.b64encode(open(woff2, "rb").read()).decode()
with open(os.path.join(DIST, "axon.inline.css"), "w", newline="\n") as fh:
    fh.write(face.format(src="data:font/woff2;base64," + b64))
with open(os.path.join(DIST, "icons.json"), "w", newline="\n") as fh:
    json.dump({n: "%04x" % cp for n, cp in icon_map.items()}, fh, indent=0)
with open(os.path.join(DIST, "specimen.html"), "w", encoding="utf-8", newline="\n") as fh:
    fh.write(specimen(b64, icon_map, letters))

pts = sum(len(g.coordinates) for g in glyphs.values() if g.numberOfContours > 0)
print(f"{len(order)} glyphs ({len(icon_map)} icons, {len(rules)} ligatures), {pts} outline points")
for p in (ttf, woff2):
    print(f"  {os.path.basename(p):12} {os.path.getsize(p):6} bytes")
