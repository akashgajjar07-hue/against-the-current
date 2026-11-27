"""Build all Port Signal illustrations. Run: python design/iso/scenes.py [name ...]"""
import sys, random
from pathlib import Path
from iso import plinth, fit, Scene, Iso, PAL, G, SEA, SEA_LINE, SHADOW, SHADOW_SEA, BG, ZK, container, stack_cells, f
import objects as ob

H40c = 2.59
ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "site/assets/img/illustrations"
PREV = ROOT / "design/previews"


def water_plane(sc, x0, y0, x1, y1, z=0.0, lines=True, step=14.0):
    sc.poly([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], SEA, None)
    if lines:
        segs = []
        rnd = random.Random(7)
        yy = y0 + step / 2
        while yy < y1:
            xa = x0 + rnd.uniform(0.05, 0.4) * (x1 - x0)
            xb = xa + rnd.uniform(0.1, 0.35) * (x1 - x0)
            segs.append([(xa, yy, z), (min(xb, x1), yy, z)])
            yy += step
        sc.lines(segs, stroke=SEA_LINE, sw=0.8)


# --------------------------------------------------------------------------
def ship_bays(rnd, profile, rows=9, orange=(), outer_drop=1):
    bays = []
    for bi, top in enumerate(profile):
        tiers = [max(1, top - (outer_drop if r in (0, rows - 1) else 0)) for r in range(rows)]
        bays.append(tiers)
    colours = {}
    for bi, tiers in enumerate(bays):
        for r, nt in enumerate(tiers):
            for t in range(nt):
                v = rnd.random()
                colours[(bi, r, t)] = ("steel" if v < 0.5 else "porcelain" if v < 0.8 else
                                       "concrete" if v < 0.95 else "steeldk")
    for key in orange:
        colours[key] = "orange"
    return bays, (lambda b, r, t: colours.get((b, r, t), "steel"))


def container_ship(iso):
    sc = Scene(1200, 640, "cs", "Container ship (illustration)",
               "Isometric drawing of a generic container ship, MV SALT WIND (fictional), with a graphite hull, "
               "aft accommodation block and deck stacks of steel and white containers. Three containers in "
               "orange belong to the fictional importer. No real company markings.", iso)
    L, B = 150.0, 24.4
    rnd = random.Random(11)
    profile = [5, 6, 6, 6, 6, 6, 5, 4]
    orange = {(4, 8, 4), (4, 7, 5), (5, 8, 4)}
    bays, cf = ship_bays(rnd, profile, orange=orange)
    plinth(sc, -16, -14, L + 40, B + 30, t=2.2)
    water_plane(sc, -16, -14, L + 24, B + 16, lines=True, step=6.5) if False else None
    ob.container_ship(sc, 0, 0, L=L, B=B, F=8.5, bays=bays, colour_fn=cf, detail=1, name="MV SALT WIND")
    return sc


def terrain(sc, layers, ramp="card"):
    """layers: list of (plan, z0, z1) drawn in order (lower first)."""
    for plan, z0, z1 in layers:
        sc.prism(plan, z0, z1, ramp, sw=1.0)


def contour_layers(coast, box, levels, step, h, z0=0.0, simplify=0.6):
    """Terraced model layers: inward mitre-buffers of `coast`, clipped to the plinth `box`."""
    from shapely.geometry import Polygon, box as sbox
    from shapely.geometry.polygon import orient
    base = Polygon(coast)
    clip = sbox(*box)
    out = []
    for k in range(levels):
        g = base.buffer(-k * step, join_style=2, mitre_limit=3.0).intersection(clip)
        if g.is_empty:
            break
        geoms = getattr(g, "geoms", [g])
        for poly in geoms:
            if poly.geom_type != "Polygon" or poly.area < 40:
                continue
            poly = orient(poly.simplify(simplify), 1.0)
            out.append((list(poly.exterior.coords)[:-1], z0 + k * h, z0 + (k + 1) * h))
    return out


def hero_strait(iso):
    sc = Scene(1600, 700, "hs", "A strait held shut: a container ship waits at anchor",
               "Isometric architectural-model view of a narrow strait between two terraced landmasses on a "
               "graphite plinth. Outside the strait a container ship, MV SALT WIND (fictional), waits at anchor "
               "with a sparse queue of other vessels behind it. Three orange containers on its deck belong to the "
               "fictional importer. A line of floats closes the strait; the water beyond it is empty. Not to scale.", iso)
    K = 0.8
    W, D = 500.0 * K, 290.0 * K
    T = 8.0
    sc.box(0, 0, -T, W, D, T, (SEA, "#2C3238", "#181C20"), sw=1.2)
    sc.poly([(0, D, -2.6), (W, D, -2.6), (W, D, 0), (0, D, 0)], "#A7B8C2", G, 0.8)
    sc.poly([(W, 0, -2.6), (W, D, -2.6), (W, D, 0), (W, 0, 0)], "#81959F", G, 0.8)
    segs = []
    for (x0, x1, yy) in [(14, 70, 274), (100, 180, 284), (20, 60, 236), (400, 470, 150), (430, 490, 128),
                         (150, 210, 128), (390, 440, 196)]:
        segs.append([(x0 * K, yy * K, 0), (x1 * K, yy * K, 0)])
    sc.lines(segs, stroke=SEA_LINE, sw=0.9)
    H = 7.0
    A = [(-30, 58), (66, 58), (86, 78), (148, 78), (168, 98), (226, 98), (246, 116), (288, 116), (318, 146),
         (342, 146), (356, 132), (382, 106), (432, 106), (452, 86), (500 + 30, 86), (500 + 30, -30), (-30, -30)]
    B = [(232, 290 + 30), (232, 262), (262, 232), (300, 232), (320, 212), (338, 194), (366, 194), (386, 174),
         (418, 174), (440, 152), (500 + 30, 152), (500 + 30, 290 + 30)]
    A = [(x * K, y * K) for x, y in A]
    B = [(x * K, y * K) for x, y in B]
    terrain(sc, contour_layers(A, (0, 0, W, D), 5, 12, H))
    # cast shadow of land B onto the water (falls toward the strait: world +x, -y)
    from shapely.geometry import Polygon as _P, box as _box
    from shapely.ops import unary_union
    bl = contour_layers(B, (0, 0, W, D), 5, 11, H)
    sh = []
    for plan, z0, z1 in bl:
        pg = _P(plan)
        k = z1 * 0.55
        sh.append(unary_union([pg, _P([(x + k, y - k) for x, y in plan])]).convex_hull if False else
                  unary_union([pg] + [_P([(x + k * t, y - k * t) for x, y in plan]) for t in (0.5, 1.0)]))
    shg = unary_union(sh).intersection(_box(0, 0, W, D))
    for g in getattr(shg, "geoms", [shg]):
        if g.geom_type == "Polygon":
            sc.poly([(x, y, 0) for x, y in list(g.exterior.coords)[:-1]], SHADOW_SEA, None)
    # closure: a boom line of floats across the strait mouth
    x0, y0, x1, y1 = 334 * K, 148 * K, 350 * K, 190 * K
    n = 8
    sc.lines([[(x0, y0, 0.3), (x1, y1, 0.3)]], sw=1.0)
    for i in range(n + 1):
        u = i / n
        cx, cy = sc.iso.p(x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, 0.6)
        sc.raw(f'<rect x="{cx - 1.7:.1f}" y="{cy - 1.7:.1f}" width="3.4" height="3.4" fill="{G}"/>')
    ob.small_vessel(sc, 6, 74, "tanker", L=80, B=13)
    ob.small_vessel(sc, -2, 158, "box", L=70, B=12.5)
    rnd = random.Random(5)
    profile = [5, 5, 6, 6, 6, 5, 5, 4]
    orange = {(4, 8, 5), (4, 7, 5), (5, 8, 5), (5, 7, 5), (4, 8, 4)}
    bays, cf = ship_bays(rnd, profile, orange=orange)
    ob.container_ship(sc, 46, 118, L=176, B=24.4, F=8.5, bays=bays, colour_fn=cf, detail=0, anchored=True)
    ob.small_vessel(sc, 70, 184, "bulk", L=64, B=11)
    terrain(sc, bl)
    # navigation beacons on the two headlands
    for (bx, by, bz) in [(326 * K, 132 * K, H), (356 * K, 206 * K, H)]:
        sc.box(bx, by, bz, 2.2, 2.2, 9, "graphite", sw=0.8)
        sc.box(bx - 0.6, by - 0.6, bz + 9, 3.4, 3.4, 2.2, "porcelain", sw=0.8)
    return sc


def quay(sc, x0, y0, x1, y_edge, y_water_end, T=4.0, apron_z=2.5):
    """Quay slab (concrete) from y0 to y_edge, water from y_edge to y_water_end, on a graphite plinth."""
    sc.box(x0, y0, -T, x1 - x0, y_water_end - y0, T, (SEA, "#2C3238", "#181C20"), sw=1.2)
    sc.poly([(x0, y_water_end, -1.4), (x1, y_water_end, -1.4), (x1, y_water_end, 0), (x0, y_water_end, 0)],
            "#A7B8C2", G, 0.8)
    sc.poly([(x1, y_edge, -1.4), (x1, y_water_end, -1.4), (x1, y_water_end, 0), (x1, y_edge, 0)], "#81959F", G, 0.8)
    sc.box(x0, y0, 0, x1 - x0, y_edge - y0, apron_z, "concrete", sw=1.0)
    # fenders along the quay face
    segs = []
    xx = x0 + 6
    while xx < x1 - 2:
        segs.append([(xx, y_edge + 0.02, 0.4), (xx, y_edge + 0.02, apron_z - 0.3)])
        xx += 8
    sc.lines(segs, sw=1.6)


def gantry_crane(iso):
    sc = Scene(1000, 860, "gc", "Ship-to-shore gantry crane lifting an orange container",
               "Isometric drawing of a ship-to-shore gantry crane standing on rails at a quay edge, its boom "
               "reaching over a berthed container ship. The trolley and spreader lift a single orange container "
               "belonging to the fictional importer. Generic design, no operator markings.", iso)
    X0, X1 = -44, 66
    quay(sc, X0, -30, X1, 30, 74)
    z = 2.5
    sc.lines([[(X0, -6.0 + 1.2, z), (X1, -6.0 + 1.2, z)], [(X0, 24.0 + 1.2, z), (X1, 24.0 + 1.2, z)]], sw=1.4)
    # parked boxes on the apron (landside, behind the crane)
    ob.sts_crane(sc, 4, -6, z=z, stage="low")
    for (cx, cy, cz, ramp) in [(34, 2, z, "steel"), (34, 2, z + H40c, "concrete"), (34, 4.6, z, "porcelain"),
                               (48, 8, z, "steel")]:
        container(sc, cx, cy, cz, ramp, along="x", detail=1)
    rnd = random.Random(2)
    bays, cf = ship_bays(rnd, [3, 4, 4, 4, 4, 3], rows=9)
    ob.container_ship(sc, X0 + 2, 36, L=X1 - X0 - 4, B=24.4, F=7.5, bays=bays, colour_fn=cf, detail=1,
                      name=None, shadow=False)
    ob.sts_crane(sc, 4, -6, z=z, stage="high", hoist_y=46, box_z=32.0)
    return sc


def yard_block(sc, x0, y0, bays, rows, heights, colour, z=0.0, pitch=12.8):
    for b in range(bays):
        tiers = [heights(b, r) for r in range(rows)]
        stack_cells(sc, x0 + b * pitch, y0, z, "x", rows, tiers, lambda r, t, b=b: colour(b, r, t), sw=0.75)


def container_yard(iso):
    sc = Scene(1200, 760, "cy", "Container yard: the importer's boxes wait in a stack",
               "Isometric drawing of a container terminal yard: two blocks of stacked containers separated by "
               "truck lanes, with a rubber-tyred gantry crane straddling the front block and lowering an orange "
               "container onto a waiting truck. The orange containers belong to the fictional importer; all "
               "others are generic.", iso)
    X0, X1, Y0, Y1 = -8, 86, -16, 64
    sc.box(X0, Y0, -2.5, X1 - X0, Y1 - Y0, 2.5, ("#E7E4DA", "#2C3238", "#181C20"), sw=1.2)
    rnd = random.Random(8)
    segs = []
    for ly in (51.5,):
        xx = X0 + 3
        while xx < X1 - 4:
            segs.append([(xx, ly, 0), (xx + 4, ly, 0)])
            xx += 7
    sc.lines(segs, stroke="#FFFFFF", sw=2.2)
    sc.lines([[(X0 + 1, 45.5, 0), (X1 - 1, 45.5, 0)], [(X0 + 1, 15.5, 0), (X1 - 1, 15.5, 0)]],
             stroke="#BFBAAC", sw=0.8)
    base = {0: [3, 4, 4, 3, 4, 2], 1: [4, 3, 4, 4, 3, 3]}
    def H(block):
        def h(b, r):
            v = base[block][b] - (1 if (r == 5 and rnd.random() < 0.5) else 0) - (1 if rnd.random() < 0.12 else 0)
            return max(1, v)
        return h
    orange = {(1, 4, 5, 0), (1, 4, 5, 1), (1, 4, 5, 2), (1, 4, 4, 2), (1, 5, 5, 2)}
    cols = {}
    def C(block):
        def c(b, r, t):
            if (block, b, r, t) in orange:
                return "orange"
            key = (block, b, r, t)
            if key not in cols:
                v = rnd.random()
                cols[key] = "steel" if v < 0.52 else "porcelain" if v < 0.84 else "concrete"
            return cols[key]
        return c
    # back block (no RTG): rows 0..5 at y 0..14.6
    hb0 = H(0)
    yard_block(sc, 0, -4 + 0 * 0, 6, 6, lambda b, r: hb0(b, r), C(0), pitch=12.9)
    # front block with RTG
    hb1 = {}
    def h1(b, r):
        if (b, r) not in hb1:
            hb1[(b, r)] = H(1)(b, r)
            if (b, r) in ((4, 5), (4, 4), (5, 5)):
                hb1[(b, r)] = 3
            if (b, r) in ((4, 3), (5, 4)):
                hb1[(b, r)] = 2
        return hb1[(b, r)]
    ob.rtg_crane(sc, 24.0, 19.0, stage="back", span_y=24.5, length_x=14.4, height=17.5)
    yard_block(sc, 0, 21.5, 6, 6, h1, C(1), pitch=12.9)
    _chassis_truck(sc, 23.0, 38.8)
    ob.rtg_crane(sc, 24.0, 19.0, stage="front", span_y=24.5, length_x=14.4, height=17.5, hoist=40.0,
                 box_ramp="orange", box_z=8.0)
    # front lane traffic
    _chassis_truck(sc, -2, 53.5, box="steel")
    _chassis_truck(sc, 56, 53.5, box="porcelain")
    return sc


def _chassis_truck(sc, x, y, box=None):
    """Compact terminal truck: tractor + chassis (+ optional box), heading +x."""
    ob.truck(sc, x, y, box_ramp=box, detail=1 if box else 0, shadow=False)


def road_slab(sc, x0, y0, x1, y1, T=1.6, lanes=()):
    sc.box(x0, y0, -T, x1 - x0, y1 - y0, T, ("#E7E4DA", "#2C3238", "#181C20"), sw=1.2)
    segs = []
    for ly in lanes:
        xx = x0 + 1.5
        while xx < x1 - 2:
            segs.append([(xx, ly, 0), (xx + 3, ly, 0)])
            xx += 5.5
    if segs:
        sc.lines(segs, stroke="#FFFFFF", sw=2.4)


def truck_scene(iso):
    sc = Scene(1000, 560, "tk", "Truck carrying the importer's container",
               "Isometric drawing of a generic tractor unit pulling a 40-foot skeletal chassis loaded with an "
               "orange container marked MGTU 402183 4, the fictional importer's box, on a short section of road. "
               "No brand markings.", iso)
    road_slab(sc, -5, -3.0, 26, 6.6, T=0.45, lanes=(5.0,))
    ob.truck(sc, 0, 0, box_ramp="orange", detail=2, code="MGTU 402183 4")
    return sc


def rail_scene(iso):
    sc = Scene(1400, 560, "rw", "Freight train carrying containers inland",
               "Isometric drawing of a generic diesel freight locomotive hauling two flat wagons loaded with "
               "containers on a ballasted track. Two orange containers belong to the fictional importer. "
               "Neutral colours, no railway livery.", iso)
    X0, X1 = -3, 80
    sc.box(X0, -4.0, -1.1, X1 - X0, 11.0, 0.6, ("#E7E4DA", "#2C3238", "#181C20"), sw=1.2)
    ob.track(sc, X0, X1, 0.0, z=0.0)
    z = 0.0
    ob.flat_wagon(sc, 0, 0.2, z, L=26, loads=("steel", "porcelain"))
    ob.flat_wagon(sc, 27, 0.2, z, L=26, loads=("orange", "orange"))
    ob.locomotive(sc, 54, 0.1, z, L=22)
    return sc


def warehouse(iso):
    sc = Scene(1200, 780, "wh", "Distribution warehouse with racking running low",
               "Isometric cutaway of a large distribution warehouse with dock doors along its front. An orange "
               "container, the fictional importer's, is backed up to one door. The cutaway shows pallet racking "
               "inside; many slots are empty, hinting at a coming stock-out. Generic building, no signage.", iso)
    X0, X1, Y0, Y1 = 0.0, 60.0, 0.0, 30.0
    Hh = 10.5
    XC = 30.0              # cutaway starts here
    # site slab
    sc.prism([(-4, -4), (64, -4), (64, 35), (30, 35), (30, 54), (-4, 54)], -1.0, 0.0,
             ("#E7E4DA", "#2C3238", "#181C20"), sw=1.2)
    # truck court markings
    segs = [[(X0 + 2 + i * 6.5, Y1 + 4, 0), (X0 + 2 + i * 6.5, Y1 + 22, 0)] for i in range(5)]
    sc.lines(segs, stroke="#FFFFFF", sw=2.0)
    # --- intact part (x 0..XC) --------------------------------------
    sc.box(X0, Y0, 0, XC - X0, Y1 - Y0, Hh, ("#FFFFFF", "#ECE9E1", "#C6CFD4"), faces="l")
    # cladding seams on the front wall
    segs = [[(X0 + i * 1.5, Y1, 0.2), (X0 + i * 1.5, Y1, Hh - 0.2)] for i in range(1, int((XC - X0) / 1.5))]
    sc.lines(segs, stroke="#BFBAAC", sw=0.6)
    # dock doors + canopy
    doors = [X0 + 2.0 + i * 6.5 for i in range(4)]
    for dx in doors:
        sc.poly([(dx, Y1, 1.2), (dx + 3.2, Y1, 1.2), (dx + 3.2, Y1, 4.6), (dx, Y1, 4.6)], "#A7B8C2", G, 0.8)
        sc.lines([[(dx + 0.1, Y1, 1.2 + k * 0.42), (dx + 3.1, Y1, 1.2 + k * 0.42)] for k in range(1, 8)], sw=0.4,
                 extra="stroke-opacity:.6")
        sc.box(dx - 0.3, Y1, 0, 3.8, 1.6, 1.2, "concrete", sw=0.7)       # dock leveller
    sc.box(X0, Y1, 5.4, XC - X0, 2.2, 0.35, "porcelain", sw=0.8)          # canopy
    # roof of intact part
    sc.box(X0, Y0, Hh, XC - X0, Y1 - Y0, 0.6, ("#FFFFFF", "#ECE9E1", "#C6CFD4"), faces="tl")
    for (rx, ry) in [(6, 6), (14, 6), (22, 6), (6, 18), (14, 18), (22, 18)]:
        sc.box(rx, ry, Hh + 0.6, 2.4, 5.0, 0.5, "steel", sw=0.6)          # skylights
    # --- cutaway part (x XC..X1) -------------------------------------
    # floor
    sc.poly([(XC, Y0, 0.02), (X1, Y0, 0.02), (X1, Y1, 0.02), (XC, Y1, 0.02)], "#EFECE4", G, 0.8)
    # back wall inner face and the section face at x = XC (shows wall/roof thickness)
    sc.poly([(XC, Y0 + 0.4, 0), (X1, Y0 + 0.4, 0), (X1, Y0 + 0.4, Hh), (XC, Y0 + 0.4, Hh)], "#E6E2D7", G, 0.8)
    sc.box(XC, Y0, Hh - 0.2, X1 - XC, 0.4, 0.8, ("#181C20", "#2C3238", "#181C20"), sw=0.8)   # cut wall top
    sc.poly([(XC, Y0, 0), (XC, Y1, 0), (XC, Y1, Hh + 0.6), (XC, Y0, Hh + 0.6)], "#DCD8CC", G, 1.0)
    sc.poly([(XC, Y0, Hh), (XC, Y1, Hh), (XC, Y1, Hh + 0.6), (XC, Y0, Hh + 0.6)], "#2C3238", G, 0.8)
    # racking: 3 rows, front row sparse (stock-out)
    rnd = random.Random(4)
    fill_p = [0.92, 0.55, 0.18]
    for ri, ry in enumerate([3.0, 10.5, 18.0]):
        fp = fill_p[ri]
        cache = {}
        def filled(b, l, k, fp=fp, cache=cache):
            if (b, l, k) not in cache:
                cache[(b, l, k)] = rnd.random() < fp
            return cache[(b, l, k)]
        ob.rack_row(sc, XC + 1.6, ry, 9, 4, filled, goods=lambda b, l, k: rnd.choice(["concrete", "concrete", "porcelain", "steel"]))
        if ri == 2:
            pass
        ob.rack_row(sc, XC + 1.6, ry + 1.2, 9, 4, filled, goods=lambda b, l, k: rnd.choice(["concrete", "porcelain"])) if False else None
    # forklift-ish trolley in the aisle (simple)
    sc.box(XC + 12, 24.5, 0, 2.2, 1.2, 1.3, "steeldk", sw=0.7)
    # low cut walls (section) at the front and right end
    sc.box(XC, Y1 - 0.4, 0, X1 - XC, 0.4, 1.4, ("#181C20", "#ECE9E1", "#2C3238"), sw=0.8)
    sc.box(X1 - 0.4, Y0, 0, 0.4, Y1, 1.4, ("#181C20", "#ECE9E1", "#C6CFD4"), sw=0.8)
    # truck at door 2 with the importer's container
    ob.truck_y(sc, doors[1] + 0.35, Y1 + 1.7, code="MGTU 402183 4")
    return sc


from contextlib import contextmanager
import iso as _iso


@contextmanager
def ghost(keep=("orange",)):
    """Temporarily render every ramp as a white 'card' (simulated / wireframe look)."""
    saved = dict(_iso.PAL)
    for k in list(_iso.PAL):
        if k not in keep:
            _iso.PAL[k] = ("#FFFFFF", "#FFFFFF", "#F4F2EC")
    try:
        yield
    finally:
        _iso.PAL.clear(); _iso.PAL.update(saved)


def icon(sc, kind, cx, cy, z, sim=False):
    """Tiny model pieces (Isotype-simple) centred on (cx, cy) at height z. Units: slab top is 16 x 16."""
    b = sc.box
    if kind == "strait":
        sc.poly([(cx - 6.5, cy - 6.5, z + 0.05), (cx + 6.5, cy - 6.5, z + 0.05), (cx + 6.5, cy + 6.5, z + 0.05),
                 (cx - 6.5, cy + 6.5, z + 0.05)], SEA if not sim else "#FFFFFF", G, 0.8)
        b(cx - 6.5, cy - 6.5, z, 13, 4.2, 2.6, "card", sw=0.9)
        b(cx - 6.5, cy - 6.5, z + 2.6, 8, 2.4, 1.6, "card", sw=0.9)
        b(cx - 6.5, cy + 2.6, z, 13, 3.9, 1.8, "card", sw=0.9)
        sc.lines([[(cx - 1, cy - 2.3, z + 0.2), (cx + 1, cy + 2.6, z + 0.2)]], sw=1.6, extra="stroke-dasharray:2 1.5")
    elif kind == "vessel":
        sc.poly([(cx - 6.5, cy - 6.5, z + 0.05), (cx + 6.5, cy - 6.5, z + 0.05), (cx + 6.5, cy + 6.5, z + 0.05),
                 (cx - 6.5, cy + 6.5, z + 0.05)], SEA if not sim else "#FFFFFF", G, 0.8)
        plan = [(cx - 6.5, cy - 1.6), (cx + 4, cy - 1.6), (cx + 6.5, cy), (cx + 4, cy + 1.6), (cx - 6.5, cy + 1.6)]
        sc.prism(plan, z, z + 1.3, ("#5C666E", "#2C3238", "#181C20") if not sim else "porcelain", sw=0.9)
        b(cx - 6, cy - 1.1, z + 1.3, 1.6, 2.2, 3.0, "porcelain", sw=0.8)
        for i, r in enumerate(["steel", "orange", "steel"]):
            b(cx - 3.8 + i * 2.6, cy - 1.2, z + 1.3, 2.4, 2.4, 1.3, r, sw=0.7)
        b(cx - 1.2, cy - 1.2, z + 2.6, 2.4, 2.4, 1.3, "porcelain", sw=0.7)
    elif kind == "port":
        b(cx - 6.5, cy - 6.5, z, 13, 6.5, 1.0, "concrete", sw=0.8)
        # crane: two legs + boom
        b(cx - 2.5, cy - 4.5, z + 1, 0.7, 0.7, 6.5, "porcelain", sw=0.7)
        b(cx - 2.5, cy - 1.0, z + 1, 0.7, 0.7, 6.5, "porcelain", sw=0.7)
        b(cx - 2.5, cy - 6.0, z + 7.5, 0.7, 11.0, 0.8, "porcelain", sw=0.7)
        b(cx - 3.0, cy + 2.4, z + 3.0, 1.8, 0.9, 0.9, "orange", sw=0.6)
        sc.lines([[(cx - 2.1, cy + 2.85, z + 7.5), (cx - 2.1, cy + 2.85, z + 3.9)]], sw=0.6)
        # waiting ships (queue)
        for k in range(2):
            b(cx + 1.5 - k * 5.5, cy + 3.5, z, 4.2, 1.6, 0.9, "steeldk" if not sim else "porcelain", sw=0.7)
    elif kind == "fork":
        b(cx - 1.2, cy - 1.2, z, 2.4, 2.4, 1.6, "orange", sw=0.8)
        for (dx, dy) in [(6.0, 0.0), (0.0, 6.0), (4.2, -4.2)]:
            sc.lines([[(cx + 1.2 * (dx > 0), cy + 1.2 * (dy > 0) - 1.2 * (dy < 0), z + 0.05),
                       (cx + dx, cy + dy, z + 0.05)]], sw=1.4)
            b(cx + dx - 0.6, cy + dy - 0.6, z, 1.2, 1.2, 0.6, "porcelain", sw=0.6)
    elif kind == "truck":
        b(cx - 6, cy - 1.0, z, 8.5, 2.0, 0.5, "graphite", sw=0.6)
        b(cx - 6, cy - 1.1, z + 0.5, 8.0, 2.2, 2.2, "orange", sw=0.8)
        b(cx + 3.0, cy - 1.1, z, 2.6, 2.2, 2.6, "porcelain", sw=0.8)
        sc.disc((cx - 4.5, cy + 1.0, z + 0.45), 0.45, "xz"); sc.disc((cx + 4.2, cy + 1.1, z + 0.45), 0.45, "xz")
        sc.disc((cx - 3.3, cy + 1.0, z + 0.45), 0.45, "xz")
    elif kind == "customs":
        b(cx - 5.5, cy - 4.5, z, 1.0, 1.0, 4.0, "graphite" if not sim else "porcelain", sw=0.7)
        b(cx - 5.0, cy - 4.5, z + 3.0, 11.0, 0.6, 0.6, "porcelain", sw=0.7)
        b(cx - 4.0, cy + 0.5, z, 8.0, 2.4, 2.4, "orange", sw=0.8)
        # seal tag on the door end
        b(cx + 4.0, cy + 1.0, z + 0.6, 0.15, 0.5, 0.9, "graphite", sw=0.4)
    elif kind == "calendar":
        hs = [1.2, 2.0, 0, 1.5, 2.6, 1.0, 0, 2.2, 1.4, 0.6, 1.8, 0]
        for i in range(3):
            for j in range(4):
                h = hs[i * 4 + j]
                x0 = cx - 6 + j * 3.1; y0 = cy - 4.5 + i * 3.1
                if h:
                    b(x0, y0, z, 2.6, 2.6, h, "porcelain" if (i + j) % 3 else "steel", sw=0.7)
                else:
                    sc.poly([(x0, y0, z + .02), (x0 + 2.6, y0, z + .02), (x0 + 2.6, y0 + 2.6, z + .02), (x0, y0 + 2.6, z + .02)],
                            None, G, 0.7, "stroke-dasharray:1.5 1")
    elif kind == "warehouse":
        b(cx - 6, cy - 4.5, z, 12, 8, 4.0, "porcelain", sw=0.9)
        for k in range(3):
            sc.poly([(cx - 4.8 + k * 3.6, cy + 3.5, z), (cx - 2.8 + k * 3.6, cy + 3.5, z),
                     (cx - 2.8 + k * 3.6, cy + 3.5, z + 2.2), (cx - 4.8 + k * 3.6, cy + 3.5, z + 2.2)], "#A7B8C2", G, 0.6)
    elif kind == "shelf":
        # shelf unit with partial stock
        sc.lines([[(cx - 5, cy + 0.5, z), (cx - 5, cy + 0.5, z + 7)], [(cx + 5, cy + 0.5, z), (cx + 5, cy + 0.5, z + 7)],
                  [(cx - 5, cy - 1.5, z), (cx - 5, cy - 1.5, z + 7)], [(cx + 5, cy - 1.5, z), (cx + 5, cy - 1.5, z + 7)]], sw=0.9)
        stock = [[1, 1, 1, 0, 1], [1, 0, 0, 0, 1], [0, 0, 1, 0, 0]]
        for lv in range(3):
            zz = z + lv * 2.4
            b(cx - 5, cy - 1.5, zz, 10, 2.0, 0.2, "steel", sw=0.6)
            for k in range(5):
                if stock[lv][k]:
                    b(cx - 4.6 + k * 1.9, cy - 1.2, zz + 0.2, 1.4, 1.4, 1.5, "concrete", sw=0.5)
        b(cx - 5, cy - 1.5, z + 7.2, 10, 2.0, 0.2, "steel", sw=0.6)
    elif kind == "frontier":
        for k, h in enumerate([5.5, 3.6, 2.4, 1.9]):
            b(cx - 5.5 + k * 3.0, cy - 1.2, z, 2.2, 2.4, h, "orange" if k == 1 else "porcelain", sw=0.8)


DOMINO = [("strait", "REAL"), ("vessel", "REAL"), ("port", "SIM"), ("fork", "SIM"), ("truck", "SIM"),
          ("customs", "SIM"), ("calendar", "SIM"), ("warehouse", "SIM"), ("shelf", "SIM"), ("frontier", "SIM")]


def domino_chain(iso):
    p = "dc"
    sc = Scene(1600, 240, p, "The Domino Effect: ten stages from strait to shelf",
               "A row of ten isometric slabs like architectural model pieces, each topped by a tiny model of one "
               "stage: the strait, the held vessel, east-coast port pressure, the importer's options, inland "
               "trucking, customs and bonded transit, arrival uncertainty, warehouse inventory, the store shelf, "
               "and the recommended response. Slabs 1 and 2 are solid (observed data); slabs 3 to 10 are drawn "
               "with dashed outlines and cross-hatching (simulated). The orange box is the importer's container.", iso)
    sc.defs.append(
        f'<pattern id="{p}-xh" width="6" height="6" patternUnits="userSpaceOnUse">'
        f'<path d="M0 0L6 6M6 0L0 6" stroke="{G}" stroke-width=".6" stroke-opacity=".38"/></pattern>')
    S, Hs, step = 14.0, 4.0, 15.4
    # ground path linking the slabs: solid for observed, dashed for simulated
    for i in range(9):
        x0, y0 = i * step + S / 2, -i * step + S / 2
        x1, y1 = x0 + step, y0 - step
        dash = "" if i == 0 else "stroke-dasharray:4 3"
        sc.lines([[(x0 + S / 2, y0 - S / 2 + S / 2, 0), (x1 - S / 2, y1 + S / 2 - S / 2 + 0, 0)]], sw=1.2, extra=dash)
    for i, (kind, prov) in enumerate(DOMINO):
        x, y = i * step, -i * step
        sim = prov == "SIM"
        if not sim:
            sc.box(x, y, 0, S, S, Hs, ("#4A5259", "#2C3238", "#181C20"), sw=1.2)
            top = (x + S / 2, y + S / 2)
            # solid porcelain top plate so the icon reads
            sc.poly([(x + 0.8, y + 0.8, Hs), (x + S - 0.8, y + 0.8, Hs), (x + S - 0.8, y + S - 0.8, Hs),
                     (x + 0.8, y + S - 0.8, Hs)], "#F4F2EC", G, 0.8)
            icon(sc, kind, *top, Hs)
            num_fill = "#FFFFFF"
        else:
            faces = [
                [(x, y + S, 0), (x + S, y + S, 0), (x + S, y + S, Hs), (x, y + S, Hs)],
                [(x + S, y, 0), (x + S, y + S, 0), (x + S, y + S, Hs), (x + S, y, Hs)],
                [(x, y, Hs), (x + S, y, Hs), (x + S, y + S, Hs), (x, y + S, Hs)],
            ]
            for fpts, fill in zip(faces, ["#FFFFFF", "#F4F2EC", "#FFFFFF"]):
                sc.poly(fpts, fill, None)
            for fpts in faces[:2]:
                sc.poly(fpts, f"url(#{p}-xh)", None)
            for fpts in faces:
                sc.poly(fpts, None, G, 1.1, "stroke-dasharray:5 3")
            with ghost():
                icon(sc, kind, x + S / 2, y + S / 2, Hs, sim=True)
            num_fill = G
        # stage number on the left (+y) face
        sc.text_on(f"{i + 1:02d}", (x + 1.4, y + S, 0.9), (1, 0, 0), (0, 0, 1), 2.4, font="mono", fill=num_fill)
    return sc


def band(sc, pts, w=3.0, fill="#FFFFFF", sw=1.0, dash=""):
    """Flat route band along a 2D polyline at z=0.05 with an arrowhead at the end."""
    import math as m
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        if i == 0:
            dx, dy = pts[1][0] - x, pts[1][1] - y
        elif i == len(pts) - 1:
            dx, dy = x - pts[i - 1][0], y - pts[i - 1][1]
        else:
            dx, dy = pts[i + 1][0] - pts[i - 1][0], pts[i + 1][1] - pts[i - 1][1]
        L = m.hypot(dx, dy); nx, ny = -dy / L, dx / L
        left.append((x + nx * w / 2, y + ny * w / 2)); right.append((x - nx * w / 2, y - ny * w / 2))
    poly = left + right[::-1]
    sc.poly([(x, y, 0.06) for x, y in poly], fill, G, sw, dash)
    # arrowhead
    (x1, y1), (x0, y0) = pts[-1], pts[-2]
    dx, dy = x1 - x0, y1 - y0; L = m.hypot(dx, dy); ux, uy = dx / L, dy / L; nx, ny = -uy, ux
    tip = (x1 + ux * 4.0, y1 + uy * 4.0)
    sc.poly([(x1 + nx * w * 1.1, y1 + ny * w * 1.1, 0.07), tip + (0.07,), (x1 - nx * w * 1.1, y1 - ny * w * 1.1, 0.07)],
            G, G, sw)


def intervention_point(iso):
    sc = Scene(1300, 760, "ip", "The intervention point: three ways to move one box",
               "Isometric model of a decision point. The importer's orange container sits on a small plinth at "
               "a fork. Three routes lead to three model plinths: wait at the anchorage aboard the held ship; "
               "divert to an east-coast port and truck the box inland; or fly the most urgent goods on a generic "
               "freighter aircraft. Generic vehicles, no real markings. Not to scale.", iso)
    PAD = (0.0, 0.0)
    WAITc, AIRc, DIVc = (-64.0, 12.0), (-50.0, -50.0), (12.0, -64.0)
    S = 40.0
    # routes printed on the page (under everything)
    band(sc, [(PAD[0] - 4, PAD[1] + 2), (WAITc[0] + S / 2 + 6, WAITc[1] + 2)], w=2.6)
    band(sc, [(PAD[0] - 4, PAD[1] - 4), (AIRc[0] + S / 2 + 5, AIRc[1] + S / 2 + 5)], w=2.6)
    band(sc, [(PAD[0] + 2, PAD[1] - 4), (DIVc[0] + 2, DIVc[1] + S / 2 + 6)], w=2.6)
    # --- AIR plinth (back) ---------------------------------------------------
    ax, ay = AIRc[0] - S / 2, AIRc[1] - S / 2
    sc.box(ax, ay, -2.0, S, S, 2.0, ("#E7E4DA", "#2C3238", "#181C20"), sw=1.2)
    sc.poly([(ax + 3, ay + 14, 0.03), (ax + S - 3, ay + 14, 0.03), (ax + S - 3, ay + 26, 0.03), (ax + 3, ay + 26, 0.03)],
            "#D6D2C4", G, 0.8)
    sc.lines([[(ax + 6 + i * 6, ay + 20, 0.04), (ax + 9 + i * 6, ay + 20, 0.04)] for i in range(5)], stroke="#FFFFFF", sw=1.8)
    ob.aircraft(sc, ax + 5, ay + 20, 1.4, scale=0.62)
    # --- WAIT plinth (left) --------------------------------------------------
    wx, wy = WAITc[0] - S / 2, WAITc[1] - S / 2
    sc.box(wx, wy, -2.0, S, S, 2.0, (SEA, "#2C3238", "#181C20"), sw=1.2)
    sc.lines([[(wx + 4, wy + 33, 0), (wx + 18, wy + 33, 0)], [(wx + 22, wy + 7, 0), (wx + 34, wy + 7, 0)]],
             stroke=SEA_LINE, sw=0.9)
    _anchored_feeder(sc, wx + 4, wy + 15)
    # --- DIVERT plinth (right) -----------------------------------------------
    dx, dy = DIVc[0] - S / 2, DIVc[1] - S / 2
    sc.box(dx, dy, -2.0, S, S, 2.0, (SEA, "#2C3238", "#181C20"), sw=1.2)
    sc.box(dx, dy, 0, S, 22, 1.2, "concrete", sw=0.9)                       # quay
    CR = dict(z=1.2, rail_gauge=12.0, height=15.0, outreach=17.0, backreach=4.0, span=7.0, leg=1.2, k=0.38)
    ob.sts_crane(sc, dx + 4, dy + 6, stage="low", **CR)
    ob.truck(sc, dx + 16, dy + 2.5, z=1.2, box_ramp="orange", detail=1, shadow=False)
    ob.sts_crane(sc, dx + 4, dy + 6, stage="high", box_ramp=None, hoist_y=dy + 28, **CR)
    # --- the fork pad (front) ------------------------------------------------
    sc.box(PAD[0] - 9, PAD[1] - 7, -2.0, 18, 14, 2.0, ("#4A5259", "#2C3238", "#181C20"), sw=1.2)
    sc.poly([(PAD[0] - 8, PAD[1] - 6, 0.02), (PAD[0] + 8, PAD[1] - 6, 0.02), (PAD[0] + 8, PAD[1] + 6, 0.02),
             (PAD[0] - 8, PAD[1] + 6, 0.02)], "#F4F2EC", G, 0.8)
    container(sc, PAD[0] - 6.1, PAD[1] - 1.22, 0.0, "orange", along="x", length=12.19, detail=2,
              code="MGTU 402183 4")
    return sc


def _anchored_feeder(sc, x, y):
    """Small feeder at anchor carrying the importer's box (WAIT option)."""
    L, B = 30.0, 7.0
    plan = ob.hull_lines(x, y, L, B, bow=8, fine=1.0)
    sc.shadow(plan, 4, k=0.35, fill=SHADOW_SEA)
    sc.loft(ob.hull_lines(x, y, L, B, bow=9, fine=0.8, rake=-1.5, stern_in=0.4), 0, plan, 2.6,
            ("#5C666E", "#2C3238", "#181C20"), sw=0.9)
    sc.box(x + 1.0, y + 1.2, 2.6, 4.0, B - 2.4, 5.0, "porcelain", sw=0.8)
    sc.box(x + 1.5, y + 0.6, 7.6, 3.0, B - 1.2, 0.5, "porcelain", sw=0.7)
    for i, r in enumerate(["steel", "orange"]):
        container(sc, x + 6.0 + i * 6.3, y + 1.06, 2.6, r, along="x", length=6.06, detail=1)
    container(sc, x + 6.0, y + 3.5, 2.6, "porcelain", along="x", length=6.06, detail=1)
    container(sc, x + 12.3, y + 3.5, 2.6, "steel", along="x", length=6.06, detail=1)
    sc.lines([[(x + L - 3, y + B * 0.8, 1.8), (x + L + 2.5, y + B * 0.8 + 1, 0)]], sw=1.0)


def _mini_crane(sc, x, y, z):
    """Compact quay crane for vignettes (boom over the basin toward -y)."""
    leg, Hc = 1.3, 18.0
    for yy in (y + 9.0,):
        for xx in (x, x + 8):
            sc.box(xx, yy, z, leg, leg, Hc, "porcelain", sw=0.9)
    sc.box(x, y - 14, z + Hc, leg, 26, 1.6, "porcelain", sw=0.9)
    for xx in (x, x + 8):
        sc.box(xx, y + 1.0, z, leg, leg, Hc, "porcelain", sw=0.9)
    sc.box(x + leg, y + 1.0, z + 8, 8 - leg, leg, 1.2, "porcelain", sw=0.9)
    sc.box(x + 8, y - 14, z + Hc, leg, 26, 1.6, "porcelain", sw=0.9)
    sc.box(x - 0.2, y - 6, z + Hc + 1.6, 9.7, 3.0, 1.4, "graphite", sw=0.8)
    sc.box(x + leg, y + 9.0, z + 8, 8 - leg, leg, 1.2, "porcelain", sw=0.9)


SCENES = {
    "intervention-point": (intervention_point, 1300, 820),
    "domino-chain": (domino_chain, 1600, 240),
    "warehouse": (warehouse, 1200, 780),
    "rail-wagon": (rail_scene, 1200, 640),
    "truck": (truck_scene, 1000, 560),
    "container-yard": (container_yard, 1200, 760),
    "gantry-crane": (gantry_crane, 1000, 900),
    "hero-strait": (hero_strait, 1600, 700),
    "container-ship": (container_ship, 1200, 640),
}


def main(names):
    from render import render
    jobs = []
    for n in names or SCENES:
        fn, w, h = SCENES[n]
        sc = fit(fn, w, h, pad=28)
        size = sc.save(OUT / f"{n}.svg")
        print(f"{n}.svg {size/1024:.1f} KB")
        jobs.append((PREV / f"{n}.png", OUT / f"{n}.svg", None, BG))
    PREV.mkdir(parents=True, exist_ok=True)
    render(jobs)


if __name__ == "__main__":
    main(sys.argv[1:])
