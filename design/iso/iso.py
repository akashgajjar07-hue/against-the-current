"""
Port Signal isometric toolkit.

Projection: 2:1 dimetric ("pixel isometric", 26.565 deg). World units are metres.
    x axis -> screen (+a, +a/2)        (runs down-right)
    y axis -> screen (-a, +a/2)        (runs down-left)
    z axis -> screen (0, -a * ZK)      ZK = 1.2247 (true foreshortening for a 2:1 view)
Visible faces of an axis-aligned box: TOP (z max), LEFT (+y normal), RIGHT (+x normal).
Light: from upper-left. TOP lightest, LEFT mid, RIGHT darkest. Cast shadows fall
along world (+1, -1), i.e. horizontally to the right on screen.

Everything is emitted as flat-filled SVG polygons with graphite linework. No
gradients, no filters. Painter's algorithm: callers add items back-to-front.
"""
from __future__ import annotations
import math
from pathlib import Path

ZK = 1.2247

# --------------------------------------------------------------------------
# Palette (brand + flat tints derived from brand colours; see design-system.md)
G = "#181C20"           # graphite (linework)
PAL = {
    # name: (top, left, right)
    "porcelain": ("#FFFFFF", "#ECE9E1", "#C6CFD4"),
    "card":      ("#FFFFFF", "#E6E2D7", "#CBC6B8"),   # land / model card
    "concrete":  ("#EFECE4", "#DCD8CC", "#BFBAAC"),
    "steel":     ("#CAD5DB", "#A7B8C2", "#81959F"),
    "steeldk":   ("#93A5AF", "#778B96", "#5C6E78"),
    "orange":    ("#FF7D4A", "#FF5A1F", "#C8420E"),
    "graphite":  ("#4A5259", "#2C3238", "#181C20"),
    "burnt":     ("#C24A1F", "#A8320B", "#7E2508"),
    "glass":     ("#2C3238", "#2C3238", "#181C20"),
}
SEA = "#DDE5E9"          # steel tint, water plane
SEA_LINE = "#B9C7CF"
SHADOW = "#D6D2C4"       # concrete-3: cast shadow on concrete/card
SHADOW_SEA = "#C3D0D7"   # cast shadow on water
BG = "#F4F2EC"


def f(v: float) -> str:
    s = f"{v:.1f}"
    if s.endswith(".0"):
        s = s[:-2]
    if s == "-0":
        s = "0"
    return s


class Iso:
    def __init__(self, a: float = 4.0, ox: float = 0.0, oy: float = 0.0):
        self.a, self.ox, self.oy = a, ox, oy

    def p(self, x, y, z=0.0):
        a = self.a
        return (self.ox + (x - y) * a, self.oy + (x + y) * a / 2 - z * a * ZK)


class Scene:
    """Collects SVG fragments. `prefix` namespaces classes/ids for safe inlining."""

    def __init__(self, w, h, prefix, title, desc, iso: Iso, bg: str | None = None):
        self.w, self.h, self.prefix = w, h, prefix
        self.title, self.desc = title, desc
        self.iso = iso
        self.items: list[str] = []
        self.defs: list[str] = []
        self.bg = bg
        self.classes: dict[tuple, str] = {}
        self.css: list[str] = []
        self.bb = [1e9, 1e9, -1e9, -1e9]

    def _grow(self, pts):
        b = self.bb
        for x, y in pts:
            if x < b[0]: b[0] = x
            if y < b[1]: b[1] = y
            if x > b[2]: b[2] = x
            if y > b[3]: b[3] = y

    # ---- style classes (keep files small) ------------------------------
    inline = False

    def attr(self, fill=None, stroke=G, sw=1.0, extra=""):
        if not self.inline:
            return f'class="{self.cls(fill, stroke, sw, extra)}"'
        a = f'fill="{fill or "none"}"'
        if stroke:
            a += f' stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"'
        if extra:
            for part in extra.split(";"):
                if part:
                    k, v = part.split(":")
                    a += f' {k}="{v}"'
        return a

    def cls(self, fill=None, stroke=G, sw=1.0, extra=""):
        key = (fill, stroke, sw, extra)
        if key not in self.classes:
            name = f"{self.prefix}{len(self.classes)}"
            self.classes[key] = name
            rules = [f"fill:{fill or 'none'}"]
            if stroke:
                rules.append(f"stroke:{stroke}")
                rules.append(f"stroke-width:{sw}")
                rules.append("stroke-linejoin:round")
            if extra:
                rules.append(extra)
            self.css.append(f".{name}{{{';'.join(rules)}}}")
        return self.classes[key]

    # ---- primitives ----------------------------------------------------
    def poly2(self, pts, fill=None, stroke=G, sw=1.0, extra=""):
        self._grow(pts)
        d = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts) + "Z"
        self.items.append(f'<path {self.attr(fill, stroke, sw, extra)} d="{d}"/>')

    def poly(self, pts3, fill=None, stroke=G, sw=1.0, extra=""):
        self.poly2([self.iso.p(*q) for q in pts3], fill, stroke, sw, extra)

    def lines(self, segs3, stroke=G, sw=0.75, extra=""):
        """Many 3D line segments in one path."""
        if not segs3:
            return
        parts = []
        for seg in segs3:
            pts = [self.iso.p(*q) for q in seg]
            self._grow(pts)
            parts.append("M" + "L".join(f"{f(x)} {f(y)}" for x, y in pts))
        self.items.append(f'<path {self.attr(None, stroke, sw, extra)} d="{"".join(parts)}"/>')

    def lines2(self, segs2, stroke=G, sw=0.75, extra=""):
        parts = ["M" + "L".join(f"{f(x)} {f(y)}" for x, y in seg) for seg in segs2]
        self.items.append(f'<path {self.attr(None, stroke, sw, extra)} d="{"".join(parts)}"/>')

    def raw(self, s: str):
        self.items.append(s)

    def group(self, inner: list[str], attrs=""):
        self.items.append(f"<g {attrs}>" + "".join(inner) + "</g>")

    # ---- solids --------------------------------------------------------
    def box(self, x, y, z, dx, dy, dz, ramp="porcelain", sw=1.0, faces="tlr", stroke=G):
        t, l, r = PAL[ramp] if isinstance(ramp, str) else ramp
        x1, y1, z1 = x + dx, y + dy, z + dz
        if "l" in faces:  # +y face
            self.poly([(x, y1, z), (x1, y1, z), (x1, y1, z1), (x, y1, z1)], l, stroke, sw)
        if "r" in faces:  # +x face
            self.poly([(x1, y, z), (x1, y1, z), (x1, y1, z1), (x1, y, z1)], r, stroke, sw)
        if "t" in faces:
            self.poly([(x, y, z1), (x1, y, z1), (x1, y1, z1), (x, y1, z1)], t, stroke, sw)

    def prism(self, plan, z0, z1, ramp="card", sw=1.0, top=True, stroke=G, top_fill=None, seams=True):
        """Extrude a plan polygon (list of (x,y), CCW or CW) from z0 to z1.
        Visible walls: outward normal with positive (nx + ny). Shade by normal."""
        t, l, r = PAL[ramp] if isinstance(ramp, str) else ramp
        n = len(plan)
        # orientation: signed area (in x-y, standard math coords)
        area = sum(plan[i][0] * plan[(i + 1) % n][1] - plan[(i + 1) % n][0] * plan[i][1] for i in range(n))
        walls = []
        for i in range(n):
            (xa, ya), (xb, yb) = plan[i], plan[(i + 1) % n]
            ex, ey = xb - xa, yb - ya
            # outward normal
            nx, ny = (ey, -ex) if area > 0 else (-ey, ex)
            ln = math.hypot(nx, ny) or 1
            nx, ny = nx / ln, ny / ln
            if nx + ny <= 1e-6:
                continue
            fill = l if ny >= nx else r
            depth = (xa + xb + ya + yb) / 2
            walls.append((depth, [(xa, ya, z0), (xb, yb, z0), (xb, yb, z1), (xa, ya, z1)], fill))
        walls.sort(key=lambda w: w[0])
        for _, pts, fill in walls:
            self.poly(pts, fill, stroke if seams else fill, sw if seams else 0.6)
        if not seams and walls:
            self.lines([[pts[0], pts[1]] for _, pts, _ in walls], stroke=stroke, sw=sw)
            lo = min(walls, key=lambda q: self.iso.p(*q[1][0])[0])[1]
            hi = max(walls, key=lambda q: self.iso.p(*q[1][1])[0])[1]
            self.lines([[lo[0], lo[3]], [hi[1], hi[2]]], stroke=stroke, sw=sw)
        if top:
            self.poly([(x, y, z1) for x, y in plan], top_fill or t, stroke, sw)

    def loft(self, plan0, z0, plan1, z1, ramp, sw=1.0, top=True, stroke=G, top_fill=None, bottom=False,
             seams=False):
        """Ruled surface between two plan polygons with equal vertex count (flared hulls)."""
        t, l, r = PAL[ramp] if isinstance(ramp, str) else ramp
        n = len(plan0)
        V = (1.0, 1.0, 1.0 / ZK)
        faces = []
        # orientation of plan1
        area = sum(plan1[i][0] * plan1[(i + 1) % n][1] - plan1[(i + 1) % n][0] * plan1[i][1] for i in range(n))
        for i in range(n):
            j = (i + 1) % n
            A = (*plan0[i], z0); Bq = (*plan0[j], z0); C = (*plan1[j], z1); D = (*plan1[i], z1)
            # outward normal from cross of edge and up-ish vector
            e = (Bq[0] - A[0], Bq[1] - A[1], 0.0)
            u = ((D[0] + C[0] - A[0] - Bq[0]) / 2, (D[1] + C[1] - A[1] - Bq[1]) / 2, z1 - z0)
            nx = e[1] * u[2] - e[2] * u[1]
            ny = e[2] * u[0] - e[0] * u[2]
            nz = e[0] * u[1] - e[1] * u[0]
            if area < 0:
                nx, ny, nz = -nx, -ny, -nz
            # for CCW plan, edge x up gives outward? verify sign using centroid
            cx = sum(q[0] for q in plan1) / n; cy = sum(q[1] for q in plan1) / n
            mx = (A[0] + Bq[0]) / 2 - cx; my = (A[1] + Bq[1]) / 2 - cy
            if nx * mx + ny * my < 0:
                nx, ny, nz = -nx, -ny, -nz
            vis = nx * V[0] + ny * V[1] + nz * V[2]
            if vis <= 1e-6:
                continue
            hz = math.hypot(nx, ny)
            fill = t if nz > hz * 1.2 else (l if ny >= nx else r)
            depth = (A[0] + Bq[0] + A[1] + Bq[1]) / 2
            faces.append((depth, [A, Bq, C, D], fill))
        faces.sort(key=lambda q: q[0])
        for _, pts, fill in faces:
            self.poly(pts, fill, stroke if seams else fill, sw if seams else 0.6)
        if not seams and faces:
            # silhouette: visible bottom edges + the two outermost vertical edges
            segs = [[pts[0], pts[1]] for _, pts, _ in faces]
            self.lines(segs, stroke=stroke, sw=sw)
            lo = min(faces, key=lambda q: self.iso.p(*q[1][0])[0])[1]
            hi = max(faces, key=lambda q: self.iso.p(*q[1][1])[0])[1]
            self.lines([[lo[0], lo[3]], [hi[1], hi[2]]], stroke=stroke, sw=sw)
        if top:
            self.poly([(x, y, z1) for x, y in plan1], top_fill or t, stroke, sw)

    def shadow(self, footprint, h, z=0.0, k=0.55, fill=SHADOW):
        """Flat cast shadow of an extruded footprint of height h on plane z."""
        pts = [(x, y) for x, y in footprint] + [(x + h * k, y - h * k) for x, y in footprint]
        hull = convex_hull([self.iso.p(x, y, z) for x, y in pts])
        self.poly2(hull, fill, None)

    def disc(self, c, r, plane="xz", fill=G, stroke=None, sw=0.8, n=28):
        """Circle in a world plane, projected exactly (a sheared ellipse)."""
        pts = []
        for i in range(n):
            t = 2 * math.pi * i / n
            if plane == "xz":
                q = (c[0] + r * math.cos(t), c[1], c[2] + r * math.sin(t))
            elif plane == "yz":
                q = (c[0], c[1] + r * math.cos(t), c[2] + r * math.sin(t))
            else:
                q = (c[0] + r * math.cos(t), c[1] + r * math.sin(t), c[2])
            pts.append(q)
        self.poly(pts, fill, stroke, sw)

    def wheel(self, c, r, plane="xz", tyre=G, hub="#81959F", width=0.0):
        self.disc(c, r, plane, tyre, None)
        self.disc(c, r * 0.45, plane, hub, None, n=16)

    # ---- text as outlines (fonts are not available inside <img> SVGs) --
    def text_on(self, text, origin, u, v, size, font="mono", fill=G, anchor="start"):
        """Draw text in a plane: origin (3D), u = 3D unit vector along baseline,
        v = 3D unit vector 'up'. size = cap-ish em size in metres."""
        d, adv = glyph_path(text, font)
        if anchor == "middle":
            shift = -adv / 2
        elif anchor == "end":
            shift = -adv
        else:
            shift = 0
        s = size / 1000.0
        o = self.iso.p(*origin)
        pu = self.iso.p(origin[0] + u[0], origin[1] + u[1], origin[2] + u[2])
        pv = self.iso.p(origin[0] + v[0], origin[1] + v[1], origin[2] + v[2])
        ua = ((pu[0] - o[0]) * s, (pu[1] - o[1]) * s)
        va = ((pv[0] - o[0]) * s, (pv[1] - o[1]) * s)
        # glyph y is up; SVG matrix maps (gx, gy) -> o + gx*ua + gy*va
        e = o[0] + shift * ua[0]
        ff = o[1] + shift * ua[1]
        m = f"matrix({ua[0]:.4f} {ua[1]:.4f} {va[0]:.4f} {va[1]:.4f} {e:.2f} {ff:.2f})"
        self.items.append(f'<path transform="{m}" {self.attr(fill, None)} d="{d}"/>')

    def text_flat(self, text, x, y, size_px, font="mono", fill=G, anchor="start"):
        """Screen-aligned outlined text (for labels in 2D)."""
        d, adv = glyph_path(text, font)
        s = size_px / 1000.0
        shift = {"start": 0, "middle": -adv / 2, "end": -adv}[anchor]
        m = f"matrix({s:.5f} 0 0 {-s:.5f} {x + shift * s:.2f} {y:.2f})"
        self.items.append(f'<path transform="{m}" {self.attr(fill, None)} d="{d}"/>')

    # ---- output --------------------------------------------------------
    def svg(self) -> str:
        p = self.prefix
        bg = f'<rect width="{self.w}" height="{self.h}" fill="{self.bg}"/>' if self.bg else ""
        defs = f"<defs>{''.join(self.defs)}</defs>" if self.defs else ""
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" '
            f'role="img" aria-labelledby="{p}title {p}desc">'
            f'<title id="{p}title">{esc(self.title)}</title>'
            f'<desc id="{p}desc">{esc(self.desc)}</desc>'
            f"<style>{''.join(self.css)}</style>{defs}{bg}"
            + "".join(self.items)
            + "</svg>"
        )

    def save(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_text(self.svg(), encoding="utf-8")
        return Path(path).stat().st_size


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def convex_hull(pts):
    pts = sorted(set((round(x, 2), round(y, 2)) for x, y in pts))
    if len(pts) <= 2:
        return pts

    def cross(o, a, b):
        return (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])

    lower, upper = [], []
    for q in pts:
        while len(lower) >= 2 and cross(lower[-2], lower[-1], q) <= 0:
            lower.pop()
        lower.append(q)
    for q in reversed(pts):
        while len(upper) >= 2 and cross(upper[-2], upper[-1], q) <= 0:
            upper.pop()
        upper.append(q)
    return lower[:-1] + upper[:-1]


# --------------------------------------------------------------------------
# Glyph outlines from the shipped OFL fonts (DM Mono 500 / Barlow Condensed 700)
_FONTS = {}
ROOT = Path(__file__).resolve().parents[2]
FONT_FILES = {
    "mono": ROOT / "site/assets/fonts/dm-mono-500.woff2",
    "display": ROOT / "site/assets/fonts/barlow-condensed-700.woff2",
    "sans": ROOT / "site/assets/fonts/dm-sans-var.woff2",
}


def glyph_path(text, font="mono"):
    from fontTools.ttLib import TTFont
    from fontTools.pens.svgPathPen import SVGPathPen
    from fontTools.pens.transformPen import TransformPen

    if font not in _FONTS:
        tt = TTFont(str(FONT_FILES[font]))
        _FONTS[font] = (tt, tt.getGlyphSet(), tt.getBestCmap(), tt["head"].unitsPerEm)
    tt, gs, cmap, upm = _FONTS[font]
    sc = 1000.0 / upm
    pen = SVGPathPen(gs, ntos=lambda v: f"{v:.0f}")
    x = 0.0
    for ch in text:
        gn = cmap.get(ord(ch))
        if gn is None:
            gn = cmap.get(ord(" "))
        g = gs[gn]
        tp = TransformPen(pen, (sc, 0, 0, sc, x, 0))
        g.draw(tp)
        x += g.width * sc
    return pen.getCommands(), x


# --------------------------------------------------------------------------
# Composite objects

TEU40 = (12.19, 2.44, 2.59)
TEU20 = (6.06, 2.44, 2.59)


def container(sc: Scene, x, y, z, ramp="steel", along="x", length=12.19, detail=2,
              doors="+", code=None, sw=1.0):
    """ISO container. along='x' (long axis on x) or 'y'.
    detail: 0 plain box, 1 + corner castings/ribs sparse, 2 + corrugation + doors.
    doors: '+' doors on the visible end, '-' on the hidden end."""
    W, H = 2.44, 2.59
    if along == "x":
        dx, dy = length, W
    else:
        dx, dy = W, length
    t, l, r = PAL[ramp]
    sc.box(x, y, z, dx, dy, H, ramp, sw=sw)
    if detail <= 0:
        return
    rib = PAL[ramp][2] if ramp != "graphite" else "#0F1215"
    rib_l = _darker(l)
    rib_r = _darker(r)
    x1, y1, z1 = x + dx, y + dy, z + H
    segs_l, segs_r = [], []
    # long side faces: corrugation
    if along == "x":
        n = int(length / (0.55 if detail >= 2 else 1.2))
        for i in range(1, n):
            xx = x + 0.25 + (length - 0.5) * i / n
            segs_l.append([(xx, y1, z + 0.18), (xx, y1, z1 - 0.18)])
        # end face (x1): doors or front wall ribs
        if doors == "+" and detail >= 2:
            ym = y + W / 2
            segs_r.append([(x1, ym, z + 0.12), (x1, ym, z1 - 0.12)])
            for yy in (y + 0.45, y + 0.85, y + W - 0.85, y + W - 0.45):
                segs_r.append([(x1, yy, z + 0.25), (x1, yy, z1 - 0.25)])
        else:
            for i in range(1, 5):
                yy = y + W * i / 5
                segs_r.append([(x1, yy, z + 0.18), (x1, yy, z1 - 0.18)])
    else:
        n = int(length / (0.55 if detail >= 2 else 1.2))
        for i in range(1, n):
            yy = y + 0.25 + (length - 0.5) * i / n
            segs_r.append([(x1, yy, z + 0.18), (x1, yy, z1 - 0.18)])
        if doors == "+" and detail >= 2:
            xm = x + W / 2
            segs_l.append([(xm, y1, z + 0.12), (xm, y1, z1 - 0.12)])
            for xx in (x + 0.45, x + 0.85, x + W - 0.85, x + W - 0.45):
                segs_l.append([(xx, y1, z + 0.25), (xx, y1, z1 - 0.25)])
        else:
            for i in range(1, 5):
                xx = x + W * i / 5
                segs_l.append([(xx, y1, z + 0.18), (xx, y1, z1 - 0.18)])
    sc.lines(segs_l, stroke=rib_l if detail < 2 else G, sw=0.5 if detail >= 2 else 0.6,
             extra="stroke-opacity:.55" if detail >= 2 else "")
    sc.lines(segs_r, stroke=rib_r if detail < 2 else G, sw=0.5 if detail >= 2 else 0.6,
             extra="stroke-opacity:.55" if detail >= 2 else "")
    # rails (top/bottom side rails as a thin band line)
    if detail >= 2:
        sc.lines([[(x, y1, z + 0.16), (x1, y1, z + 0.16), (x1, y, z + 0.16)],
                  [(x, y1, z1 - 0.12), (x1, y1, z1 - 0.12), (x1, y, z1 - 0.12)]], sw=0.5)
        # corner castings
        c = 0.2
        cz = 0.16
        for (cx, cy) in ((x, y1), (x1, y1)):
            for zz in (z, z1 - cz):
                sc.poly([(cx + (c if cx == x else -c), cy, zz), (cx, cy, zz), (cx, cy, zz + cz),
                         (cx + (c if cx == x else -c), cy, zz + cz)], G, None)
        for (cx, cy) in ((x1, y), (x1, y1)):
            for zz in (z, z1 - cz):
                sc.poly([(cx, cy + (c if cy == y else -c), zz), (cx, cy, zz), (cx, cy, zz + cz),
                         (cx, cy + (c if cy == y else -c), zz + cz)], G, None)
    if code and detail >= 2:
        size = 0.42
        if along == "x":
            sc.text_on(code, (x + length - 0.6, y1, z1 - 0.75), (1, 0, 0), (0, 0, 1 / ZK * ZK), size,
                       anchor="end")
        else:
            sc.text_on(code, (x1, y + length - 0.6, z1 - 0.75), (0, 1, 0), (0, 0, 1), size, anchor="end")


def _darker(hexc, k=0.82):
    hexc = hexc.lstrip("#")
    r, g, b = (int(hexc[i:i + 2], 16) for i in (0, 2, 4))
    return "#%02X%02X%02X" % (int(r * k), int(g * k), int(b * k))


def stack_cells(sc: Scene, x, y, z, along, rows, tiers_by_row, colour_fn, bay_len=12.19,
                detail=0, sw=0.75):
    """A ship bay / yard block of 40ft boxes drawn as visible cells only.
    along='x': boxes' long axis on x; rows step along +y (back to front).
    tiers_by_row: list of tier counts per row. colour_fn(row, tier) -> ramp name."""
    W, H = 2.44, 2.59
    for ri in range(rows):
        nt = tiers_by_row[ri]
        if nt <= 0:
            continue
        if along == "x":
            bx, by = x, y + ri * W
            dx, dy = bay_len, W
        else:
            bx, by = x + ri * W, y
            dx, dy = W, bay_len
        for ti in range(nt):
            zz = z + ti * H
            ramp = colour_fn(ri, ti)
            t, l, r = PAL[ramp]
            # front-facing faces visible only if neighbour lower/absent; painter handles
            if along == "x":
                sc.poly([(bx, by + dy, zz), (bx + dx, by + dy, zz), (bx + dx, by + dy, zz + H), (bx, by + dy, zz + H)], l, G, sw)
                sc.poly([(bx + dx, by, zz), (bx + dx, by + dy, zz), (bx + dx, by + dy, zz + H), (bx + dx, by, zz + H)], r, G, sw)
            else:
                sc.poly([(bx, by + dy, zz), (bx + dx, by + dy, zz), (bx + dx, by + dy, zz + H), (bx, by + dy, zz + H)], l, G, sw)
                sc.poly([(bx + dx, by, zz), (bx + dx, by + dy, zz), (bx + dx, by + dy, zz + H), (bx + dx, by, zz + H)], r, G, sw)
            if detail:
                if along == "x":
                    segs = [[(bx + dx * i / 6, by + dy, zz + 0.3), (bx + dx * i / 6, by + dy, zz + H - 0.3)] for i in range(1, 6)]
                else:
                    segs = [[(bx + dx, by + dy * i / 6, zz + 0.3), (bx + dx, by + dy * i / 6, zz + H - 0.3)] for i in range(1, 6)]
                sc.lines(segs, sw=0.4, extra="stroke-opacity:.45")
        zt = z + nt * H
        ramp = colour_fn(ri, nt - 1)
        sc.poly([(bx, by, zt), (bx + dx, by, zt), (bx + dx, by + dy, zt), (bx, by + dy, zt)], PAL[ramp][0], G, sw)


def plinth(sc: Scene, x, y, dx, dy, t=1.5, top=SEA, z=0.0, sw=1.2):
    """Architectural model base: thin slab, graphite edges, coloured top at height z."""
    sc.box(x, y, z - t, dx, dy, t, (top, "#2C3238", "#181C20"), sw=sw)


def fit(build, w, h, pad=24, a0=4.0, align="center"):
    """Two-pass build: measure at a0, then rebuild scaled/translated into w x h."""
    sc = build(Iso(a=a0, ox=0, oy=0))
    x0, y0, x1, y1 = sc.bb
    k = min((w - 2 * pad) / (x1 - x0), (h - 2 * pad) / (y1 - y0))
    a = a0 * k
    bw, bh = (x1 - x0) * k, (y1 - y0) * k
    offx = (w - bw) / 2 if align == "center" else pad
    ox = offx - x0 * k
    oy = (h - bh) / 2 - y0 * k
    sc2 = build(Iso(a=a, ox=ox, oy=oy))
    sc2.w, sc2.h = w, h
    return sc2
