"""Stroke engine for Axon.

Every glyph is a handful of centre-line strokes written as text. The engine
widens them to the pen weight, merges them, rounds the marked corners with a
single quadratic curve each, and returns TrueType-ready contours.

Stroke syntax (strokes separated by "|", tokens by spaces):
    x,y        a point (any Python expression using the names in `env`)
    x,y~r      a point whose 90-degree corner is rounded with radius r
    x,y~       same, using the default radius env["R"]
    o          close the path
    f          filled polygon instead of a stroke
    w=n        pen weight for this stroke
    c=y|x|xy|n clip the stroke to its own extent (flat-cut diagonal ends)
A stroke with one point is a square dot.
"""

import math

from shapely.geometry import LineString, Polygon, box
from shapely.geometry.polygon import orient
from shapely.ops import unary_union

K = 1.17  # keeps the stroke weight constant through a quadratic corner
MITRE = 40


class Stroke:
    """One parsed stroke: its points as (x, y, corner radius) and its options."""

    __slots__ = ("pts", "closed", "fill", "w", "clip")

    def __init__(self, pts, closed=False, fill=False, w=None, clip=None):
        self.pts, self.closed, self.fill, self.w, self.clip = pts, closed, fill, w, clip


def parse(spec, env, scale=1.0):
    """Parse stroke text into Stroke objects.

    env supplies the names usable in coordinate expressions (and "R", the
    default corner radius). Every coordinate, radius and weight is multiplied
    by scale, which lets icons be written on a coarse grid.
    """
    strokes = []
    for part in spec.split("|"):
        st = Stroke([])
        for tok in part.split():
            if tok == "o":
                st.closed = True
            elif tok == "f":
                st.fill = st.closed = True
            elif tok.startswith("w="):
                st.w = float(eval(tok[2:], {}, env)) * scale
            elif tok.startswith("c="):
                st.clip = tok[2:]
            else:
                r = 0.0
                if "~" in tok:
                    tok, rs = tok.split("~")
                    r = float(eval(rs, {}, env)) if rs else float(env["R"])
                xs, ys = tok.split(",")
                st.pts.append((float(eval(xs, {}, env)) * scale,
                               float(eval(ys, {}, env)) * scale, r * scale))
        if st.pts:
            strokes.append(st)
    return strokes


def transform(strokes, fn):
    """Return copies of the strokes with fn(x, y) -> (x, y) applied to every point."""
    return [Stroke([(*fn(x, y), r) for x, y, r in s.pts], s.closed, s.fill, s.w, s.clip)
            for s in strokes]


def _unit(ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    n = math.hypot(dx, dy)
    return dx / n, dy / n


def _axis(u):
    return abs(u[0]) < 1e-9 or abs(u[1]) < 1e-9


def _stroke_poly(st, weight, default_clip, corners):
    """Widen one stroke to a polygon and record where its rounded corners will end up.

    corners maps the position of each sharp outline corner that should become a
    curve to the length of curve to cut along each edge.
    """
    d = (st.w or weight) / 2.0
    P = [(x, y) for x, y, _ in st.pts]
    n = len(P)
    if st.fill:
        poly = Polygon(P)
        for i, (x, y, r) in enumerate(st.pts):
            if r:
                corners.setdefault((round(x, 3), round(y, 3)), r)
        return poly
    if n == 1:
        x, y = P[0]
        return box(x - d, y - d, x + d, y + d)

    diag = any(not _axis(_unit(*P[i], *P[(i + 1) % n]))
               for i in range(n if st.closed else n - 1))
    clip = st.clip if st.clip is not None else (default_clip if diag else "n")
    xs, ys = [p[0] for p in P], [p[1] for p in P]
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)

    # corners to round, found again after the union by their position
    for i, (x, y, r) in enumerate(st.pts):
        if not r or (not st.closed and i in (0, n - 1)):
            continue
        u1 = _unit(x, y, *P[(i - 1) % n])
        u2 = _unit(x, y, *P[(i + 1) % n])
        if not (_axis(u1) and _axis(u2)) or abs(u1[0] * u2[0] + u1[1] * u2[1]) > 1e-9:
            raise ValueError(f"rounded corner at {x},{y} is not a right angle")
        sx, sy = (u1[0] + u2[0]) * d, (u1[1] + u2[1]) * d
        corners.setdefault((round(x - sx, 3), round(y - sy, 3)), r + K * d)
        if r - K * d >= 3:
            corners.setdefault((round(x + sx, 3), round(y + sy, 3)), r - K * d)

    if st.closed:
        ring = Polygon(P)
        poly = ring.buffer(d, join_style="mitre", mitre_limit=MITRE).difference(
            ring.buffer(-d, join_style="mitre", mitre_limit=MITRE))
    else:
        Q = list(P)
        for end, nb in ((0, 1), (-1, -2)):
            ux, uy = _unit(*Q[nb], *Q[end])
            if _axis((ux, uy)):
                continue
            ex, ey = Q[end]
            t = 0.0
            if "y" in clip and (abs(ey - y0) < 1e-9 or abs(ey - y1) < 1e-9):
                t = d * (1 + abs(ux)) / abs(uy) + 0.5
            elif "x" in clip and (abs(ex - x0) < 1e-9 or abs(ex - x1) < 1e-9):
                t = d * (1 + abs(uy)) / abs(ux) + 0.5
            Q[end] = (ex + ux * t, ey + uy * t)
        poly = LineString(Q).buffer(d, cap_style="square", join_style="mitre", mitre_limit=MITRE)

    if clip != "n":
        big = 1e5
        poly = poly.intersection(box(x0 - d if "x" in clip else -big, y0 - d if "y" in clip else -big,
                                     x1 + d if "x" in clip else big, y1 + d if "y" in clip else big))
    return poly


def _clean(ring):
    """Drop repeated and collinear points from a closed ring."""
    pts = [tuple(p) for p in ring[:-1]]
    changed = True
    while changed and len(pts) > 3:
        changed = False
        out = []
        n = len(pts)
        for i in range(n):
            a, b, c = pts[i - 1], pts[i], pts[(i + 1) % n]
            if math.hypot(b[0] - a[0], b[1] - a[1]) < 1e-6:
                changed = True
                continue
            cross = (b[0] - a[0]) * (c[1] - b[1]) - (b[1] - a[1]) * (c[0] - b[0])
            if abs(cross) < 1e-6:
                changed = True
                continue
            out.append(b)
        pts = out
    return pts


def _contour(pts, corners, dx):
    """Turn one ring into on/off-curve points, rounding the recorded corners.

    Two rounded corners that share an edge split it, so curves never overlap.
    """
    n = len(pts)
    req = [0.0] * n
    for i, p in enumerate(pts):
        leg = corners.get((round(p[0], 3), round(p[1], 3)))
        if leg:
            u1, u2 = _unit(*p, *pts[i - 1]), _unit(*p, *pts[(i + 1) % n])
            if _axis(u1) and _axis(u2):
                req[i] = leg
    nxt, prv = [0.0] * n, [0.0] * n
    for i in range(n):
        j = (i + 1) % n
        e = math.hypot(pts[j][0] - pts[i][0], pts[j][1] - pts[i][1])
        a, b = min(req[i], e), min(req[j], e)
        if a + b > e:
            if a > e / 2 and b > e / 2:
                a = b = e / 2
            elif a > b:
                a = e - b
            else:
                b = e - a
        nxt[i], prv[j] = a, b

    def R(p):
        return (int(round(p[0] + dx)), int(round(p[1])))

    out = []

    def add(kind, p):
        p = R(p)
        if out and out[-1] == (kind, p) and kind == "on":
            return
        out.append((kind, p))

    for i, p in enumerate(pts):
        if req[i] and prv[i] >= 1 and nxt[i] >= 1:
            u1, u2 = _unit(*p, *pts[i - 1]), _unit(*p, *pts[(i + 1) % n])
            add("on", (p[0] + u1[0] * prv[i], p[1] + u1[1] * prv[i]))
            add("off", p)
            add("on", (p[0] + u2[0] * nxt[i], p[1] + u2[1] * nxt[i]))
        else:
            add("on", p)
    while len(out) > 1 and out[0] == out[-1] and out[0][0] == "on":
        out.pop()
    k = next(i for i, (t, _) in enumerate(out) if t == "on")
    return out[k:] + out[:k]


def outline(strokes, weight, default_clip="y"):
    """Merge the strokes into one shape.

    Returns (geometry, corners). The geometry gives the bounding box for
    spacing; pass both to `contours` once the horizontal shift is known.
    """
    corners = {}
    geom = unary_union([_stroke_poly(s, weight, default_clip, corners) for s in strokes])
    return geom, corners


def contours(geom, corners, dx=0.0):
    """Outline contours as lists of ("on" | "off", (x, y)), outer rings clockwise."""
    polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
    out = []
    for poly in polys:
        if poly.is_empty or poly.geom_type != "Polygon":
            continue
        poly = orient(poly, sign=-1.0)
        for ring in [poly.exterior, *poly.interiors]:
            pts = _clean(list(ring.coords))
            if len(pts) >= 3:
                out.append(_contour(pts, corners, dx))
    return out


def draw(cs, pen):
    """Send contours from `contours` to a fontTools segment pen."""
    for c in cs:
        pen.moveTo(c[0][1])
        i, n = 1, len(c)
        while i < n:
            kind, p = c[i]
            if kind == "on":
                pen.lineTo(p)
                i += 1
            else:
                pen.qCurveTo(p, c[(i + 1) % n][1])
                i += 2
        pen.closePath()
