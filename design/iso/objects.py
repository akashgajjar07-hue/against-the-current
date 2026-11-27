"""Composite infrastructure objects built from iso.py primitives."""
from iso import Scene, PAL, G, SEA, SHADOW, SHADOW_SEA, ZK, stack_cells, container, convex_hull
import math, random

W40, H40 = 2.44, 2.59


# --------------------------------------------------------------------------
def hull_plan(x, y, L, B, bow=26.0, stern_taper=0.6):
    """Plan of a container-ship hull, bow at +x."""
    return [
        (x, y + stern_taper), (x + L - bow, y), (x + L - bow * 0.38, y + B * 0.12),
        (x + L, y + B / 2),
        (x + L - bow * 0.38, y + B * 0.88), (x + L - bow, y + B), (x, y + B - stern_taper),
    ]


def hull_lines(x, y, L, B, bow=30.0, n=7, fine=1.0, rake=0.0, stern_in=0.0):
    """Half-breadth polygon for a hull at one waterline. Returns plan points CCW from stern-port.
    fine<1 makes the bow sharper; rake shifts the stem forward (deck) or back (waterline)."""
    import math as _m
    xs_side = []
    pb = L - bow
    for k in range(n + 1):
        u = k / n
        xi = pb + u * (bow + rake) - (bow + rake) * 0  # station
        xi = pb + u * (bow + rake)
        hb = (B / 2) * (1 - u ** (1.9 * fine)) ** 0.62 if u < 1 else 0.0
        xs_side.append((x + xi, hb))
    side_a = [(x + stern_in, y + stern_in * 0.6)] + [(px, y + B / 2 - hb) for px, hb in xs_side[:-1]]
    tip = (xs_side[-1][0], y + B / 2)
    side_b = [(px, y + B / 2 + hb) for px, hb in reversed(xs_side[:-1])] + [(x + stern_in, y + B - stern_in * 0.6)]
    return side_a + [tip] + side_b


def container_ship(sc: Scene, x, y, L=150.0, B=24.4, F=7.0, bays=None, colour_fn=None,
                   detail=1, sw=1.0, shadow=True, anchored=False, name=None, z=0.0):
    """Mainline/feeder container ship along x, bow at +x. Water plane at z.
    bays: list of tier-count lists (one per bay; each list per row)."""
    rows = int(B // W40)
    deck = z + F
    plan = hull_plan(x, y, L, B)
    wl = hull_lines(x, y, L, B, bow=34, fine=0.75, rake=-5.0, stern_in=1.2)
    dk = hull_lines(x, y, L, B, bow=30, fine=1.25, rake=0.0, stern_in=0.0)
    plan = dk
    if shadow:
        sc.shadow(dk, F + 8, z=z, k=0.35, fill=SHADOW_SEA)
    HULL = ("#5C666E", "#2C3238", "#181C20")
    sc.loft(wl, z, dk, deck, HULL, sw=sw)
    # sheer line + waterline band (thin, steel) on visible flanks
    yb = y + B
    sc.lines([[(x, yb - 0.6, deck - 0.9), (x + L - 26, yb, deck - 0.9)]], stroke="#81959F", sw=0.75)
    sc.lines([[(x, yb - 0.6, z + 1.2), (x + L - 26, yb, z + 1.2)]], stroke="#81959F", sw=0.6,
             extra="stroke-dasharray:1 0")
    # forecastle (raised bow)
    fc = [q for q in dk if q[0] >= x + L - 31]
    # hatch-cover deck area colour
    # accommodation + funnel aft
    ax0 = x + 5
    acc_len, acc_w = 11.0, B - 6
    ay0 = y + 3
    # funnel (behind accommodation, toward stern)
    sc.box(x + 1.2, y + B / 2 - 2.2, deck, 4.0, 4.4, 18.5, "steel", sw=sw)
    sc.box(x + 1.2, y + B / 2 - 2.2, deck + 18.5, 4.0, 4.4, 2.2, "graphite", sw=sw)
    # accommodation block
    tiers = 5
    th = 2.9
    sc.box(ax0 + 1.5, ay0, deck, acc_len, acc_w, tiers * th, "porcelain", sw=sw)
    # window strips on +y and +x faces
    segs_l, segs_r = [], []
    for k in range(tiers):
        zz = deck + k * th + th * 0.55
        segs_l.append([(ax0 + 2.3, ay0 + acc_w, zz), (ax0 + 1.5 + acc_len - 0.8, ay0 + acc_w, zz)])
        segs_r.append([(ax0 + 1.5 + acc_len, ay0 + 0.8, zz), (ax0 + 1.5 + acc_len, ay0 + acc_w - 0.8, zz)])
    sc.lines(segs_l, sw=1.1 if detail else 0.9)
    sc.lines(segs_r, sw=1.1 if detail else 0.9)
    # bridge deck with wings + wheelhouse
    bz = deck + tiers * th
    sc.box(ax0 + 2.5, y - 0.6, bz, 8.0, B + 1.2, 1.2, "porcelain", sw=sw)
    sc.box(ax0 + 3.0, ay0 + 1.5, bz + 1.2, 7.0, acc_w - 3, 3.0, "porcelain", sw=sw)
    # wheelhouse glazing band on the forward (+x) face and +y face
    gz0, gz1 = bz + 1.9, bz + 3.4
    sc.poly([(ax0 + 10.0, ay0 + 2.1, gz0), (ax0 + 10.0, ay0 + acc_w - 2.1, gz0),
             (ax0 + 10.0, ay0 + acc_w - 2.1, gz1 - 0.3), (ax0 + 10.0, ay0 + 2.1, gz1 - 0.3)], "#2C3238", None)
    sc.poly([(ax0 + 3.6, ay0 + acc_w - 1.5, gz0), (ax0 + 9.4, ay0 + acc_w - 1.5, gz0),
             (ax0 + 9.4, ay0 + acc_w - 1.5, gz1 - 0.3), (ax0 + 3.6, ay0 + acc_w - 1.5, gz1 - 0.3)], "#2C3238", None)
    # radar mast
    mx, my = ax0 + 6.0, y + B / 2
    sc.lines([[(mx, my, bz + 4.2), (mx, my, bz + 9.5)]], sw=1.2)
    sc.lines([[(mx - 1.6, my, bz + 8.2), (mx + 1.6, my, bz + 8.2)]], sw=1.0)
    # cargo bays
    bx = x + 19.5
    gap = 1.4
    if bays is None:
        bays = [[4] * rows] * 9
    if colour_fn is None:
        colour_fn = lambda b, r, t: "steel"
    for bi, tiers_by_row in enumerate(bays):
        if bx + 12.19 > x + L - 28:
            break
        # keep stacks inside the hull beam (tapering near bow handled by caller)
        n = len(tiers_by_row)
        off = (B - n * W40) / 2
        stack_cells(sc, bx, y + off, deck + 0.4, "x", n, tiers_by_row,
                    lambda r, t, bi=bi: colour_fn(bi, r, t), detail=0, sw=0.6 if detail == 0 else 0.75)
        bx += 12.19 + gap
    # forecastle drawn last (it is in front of bays toward +x)
    sc.prism(fc, deck, deck + 2.0, ("#5C666E", "#2C3238", "#181C20"), sw=sw, seams=False)
    # fore mast
    fx = x + L - 14
    sc.lines([[(fx, y + B / 2, deck + 2.4), (fx, y + B / 2, deck + 13)]], sw=1.2)
    sc.lines([[(fx - 1.2, y + B / 2, deck + 11), (fx + 1.2, y + B / 2, deck + 11)]], sw=1.0)
    if anchored:
        # anchor chain from hawse pipe to water, angled forward
        hx, hy = x + L - 7, y + B * 0.80
        sc.lines([[(hx, hy, deck - 1.2), (hx + 9, hy + 2, z)]], sw=1.1)
        # anchor ball (day shape for a vessel at anchor) on the fore mast
        cx, cy = sc.iso.p(fx, y + B / 2, deck + 13.6)
        r = max(2.0, sc.iso.a * 0.9)
        sc.raw(f'<circle cx="{cx:.1f}" cy="{cy:.1f}" r="{r:.1f}" fill="{G}"/>')
    if name and detail:
        sc.text_on(name, (x + L - 34, y + B - 0.02 + (0.0), deck - 2.6), (1, 0, 0), (0, 0, 1), 1.6,
                   font="display", fill="#C6CFD4", anchor="end")
    return plan


# --------------------------------------------------------------------------
def small_vessel(sc: Scene, x, y, kind="tanker", L=90, B=15, F=5.0, sw=0.9, z=0.0):
    """Generic queue vessel (no livery)."""
    plan = hull_plan(x, y, L, B, bow=18)
    sc.shadow(plan, F + 6, z=z, k=0.35, fill=SHADOW_SEA)
    sc.prism(plan, z, z + F, ("#5C666E", "#2C3238", "#181C20"), sw=sw)
    deck = z + F
    # aft superstructure
    sc.box(x + 2.5, y + 2.5, deck, 9, B - 5, 9, "porcelain", sw=sw)
    sc.box(x + 3.5, y + 1.6, deck + 9, 6, B - 3.2, 1.0, "porcelain", sw=sw)
    sc.box(x + 0.8, y + B / 2 - 1.3, deck, 2.4, 2.6, 13, "steel", sw=sw)
    if kind == "tanker":
        # deck piping trunk + manifold
        sc.box(x + 14, y + B / 2 - 0.9, deck, L - 34, 1.8, 1.2, "steel", sw=0.6)
        sc.box(x + L * 0.5, y + 2, deck, 2.0, B - 4, 2.0, "steel", sw=0.6)
    elif kind == "bulk":
        hx = x + 15
        while hx + 9 < x + L - 18:
            sc.box(hx, y + 2.6, deck, 9, B - 5.2, 1.6, "concrete", sw=0.6)
            hx += 11
    elif kind == "box":
        bx = x + 13.5
        rows = int((B - 1) // W40)
        while bx + 12.2 < x + L - 18:
            stack_cells(sc, bx, y + (B - rows * W40) / 2, deck + 0.3, "x", rows, [2] * rows,
                        lambda r, t: "steel" if (r + t) % 3 else "porcelain", sw=0.5)
            bx += 13.2
    fc = [(x + L - 22, y + 0.3), (x + L - 18, y), (x + L - 18 * 0.38, y + B * 0.12), (x + L, y + B / 2),
          (x + L - 18 * 0.38, y + B * 0.88), (x + L - 18, y + B), (x + L - 22, y + B - 0.3)]
    sc.prism(fc, deck, deck + 1.8, ("#5C666E", "#2C3238", "#181C20"), sw=sw)
    return plan


# --------------------------------------------------------------------------
def sts_crane(sc: Scene, x, y, z=0.0, rail_gauge=30.0, height=44.0, outreach=50.0, backreach=16.0,
              ramp="porcelain", sw=1.0, hoist_y=None, box_z=None, box_ramp="orange", detail=2,
              stage="all", span=17.0, leg=2.4, k=1.0):
    """Ship-to-shore gantry crane. Rails run along x. Landside legs at y, waterside legs at
    y + rail_gauge. Portal frames at x and x + span. Boom girders along +y (toward the water).
    stage: 'low' (legs, sills, bogies), 'high' (girders, machinery, A-frame, trolley, load), 'all'."""
    y0, y1 = y, y + rail_gauge
    gz, t = z + height, 3.0 * k                  # girder bottom, girder depth
    ys, ye = y0 - backreach, y1 + outreach
    xa, xb = x, x + span
    gw = leg                                 # girder width
    if stage in ("low", "all"):
        for xx in (xa, xb):
            for yy in (y0, y1):
                sc.box(xx - 1.4 * k, yy - 0.5 * k, z, leg + 2.8 * k, leg + 1.0 * k, 1.8 * k, "graphite", sw=sw)   # bogie
        # back frame (xa) legs, then the sill beams along x, then front frame (xb)
        for yy in (y0, y1):
            sc.box(xa, yy, z + 1.8, leg, leg, height - 1.8, ramp, sw=sw)
        sc.box(xa, y0 + leg, z + 15.0 * k, leg, rail_gauge - leg, 2.4 * k, ramp, sw=sw)     # portal tie (y)
        # diagonal brace on landside frame (as a slim prism)
        sc.poly([(xa + leg, y0 + leg, z + 17.4 * k), (xa + leg, y0 + leg + 3 * k, z + 17.4 * k),
                 (xa + leg, y1, gz - 6 * k), (xa + leg, y1 - 3 * k, gz - 6 * k)], PAL[ramp][2], G, sw)
        for yy in (y0, y1):
            sc.box(xa + leg, yy, z + 13.0 * k, span - leg, leg, 2.0 * k, ramp, sw=sw)        # sill beams (x)
        for yy in (y0, y1):
            sc.box(xb, yy, z + 1.8 * k, leg, leg, height - 1.8 * k, ramp, sw=sw)
        sc.box(xb, y0 + leg, z + 15.0 * k, leg, rail_gauge - leg, 2.4 * k, ramp, sw=sw)
    if stage in ("high", "all"):
        ty = (y1 + outreach * 0.45) if hoist_y is None else hoist_y
        # back girder
        sc.box(xa, ys, gz, gw, ye - ys, t, ramp, sw=sw)
        # machinery house on the backreach
        sc.box(xa, ys + 0.8 * k, gz + t, span + gw, 11.0 * k, 5.5 * k, "porcelain", sw=sw)
        sc.lines([[(xa + 1.5 * k, ys + 11.8 * k, gz + t + 3.6 * k), (xa + span + gw - 1.5 * k, ys + 11.8 * k, gz + t + 3.6 * k)]], sw=1.0)
        # cross girders at the landside & waterside legs
        sc.box(xa + gw, y0, gz, span - gw, leg, t, ramp, sw=sw)
        sc.box(xa + gw, y1, gz, span - gw, leg, t, ramp, sw=sw)
        # A-frame posts above waterside legs (back post first)
        apex = gz + t + 20.0 * k
        sc.box(xa + 0.5 * k, y1 + 0.2, gz + t, 1.4 * k, 1.4 * k, 20.0 * k, ramp, sw=sw)
        # trolley riding on the girders
        sc.box(xa - 0.3 * k, ty - 3.0 * k, gz + t, span + gw + 0.6 * k, 6.0 * k, 2.4 * k, "graphite", sw=sw)
        # operator cab under trolley (seaside)
        sc.box(xa + span / 2 - 0.4 * k, ty + 3.2 * k, gz - 3.4 * k, 3.2 * k, 2.8 * k, 3.0 * k, "porcelain", sw=0.8)
        cxm = xa + (span + gw) / 2
        if box_ramp:
            bz = (z + 10) if box_z is None else box_z
            sp_z = bz + H40
            ropes = []
            for dx in (-1.2, 1.2):
                for dy in (-0.8, 0.8):
                    ropes.append([(cxm + dx, ty + dy, gz), (cxm + dx * 3.6, ty + dy, sp_z + 0.9)])
            sc.lines(ropes, sw=0.6)
            # headblock
            sc.box(cxm - 2.0, ty - 1.0, sp_z + 0.9, 4.0, 2.0, 0.9, "graphite", sw=0.7)
            container(sc, cxm - 6.095, ty - 1.22, bz, box_ramp, along="x", detail=detail, sw=sw)
            sc.box(cxm - 6.2, ty - 1.3, sp_z, 12.4, 2.6, 0.9, "graphite", sw=0.8)   # spreader
        # front girder
        sc.box(xb, ys, gz, gw, ye - ys, t, ramp, sw=sw)
        # front A-frame post + apex beam
        sc.box(xb + 0.5 * k, y1 + 0.2, gz + t, 1.4 * k, 1.4 * k, 20.0 * k, ramp, sw=sw)
        sc.box(xa + 0.5 * k, y1 + 0.2, apex, span + 1.4 * k, 1.4 * k, 1.4 * k, ramp, sw=sw)
        # stays: forestays to the boom (two points), backstay to the backreach end
        stays = []
        for xx in (xa + 1.2, xb + 1.2):
            stays.append([(xx, y1 + 0.9, apex), (xx, ye - 2, gz + t)])
            stays.append([(xx, y1 + 0.9, apex), (xx, y1 + outreach * 0.5, gz + t)])
            stays.append([(xx, y1 + 0.9, apex), (xx, ys + 1.0, gz + t + 5.5 * k)])
        sc.lines(stays, sw=1.0)
        # boom tip cap
        sc.box(xa, ye - 1.0 * k, gz + t, span + gw, 1.0 * k, 0.8 * k, ramp, sw=0.8)
    return (ys, ye)


# --------------------------------------------------------------------------
def truck(sc: Scene, x, y, z=0.0, along="x", box_ramp="orange", cab_ramp="porcelain", detail=2,
          code=None, sw=1.0, shadow=True):
    """Tractor unit + 40ft skeletal chassis + container. Cab at +x (heading +x)."""
    # chassis along x from x to x+13; cab from x+13.6 to x+19.6
    W = 2.5
    yy = y
    wheel_r = 0.55
    if shadow:
        sc.shadow([(x, yy), (x + 19.8, yy), (x + 19.8, yy + W), (x, yy + W)], 3.6, z=z, k=0.45)

    def wheels(xs, ycoord):
        for wx in xs:
            sc.wheel((wx, ycoord, z + wheel_r), wheel_r)
    # rear axles (tri-axle) & chassis frame
    sc.box(x + 0.3, yy + 0.35, z + 0.9, 13.0, W - 0.7, 0.45, "graphite", sw=0.8)
    if box_ramp:
        container(sc, x + 0.4, yy + 0.03, z + 1.35, box_ramp, along="x", detail=detail, code=code, sw=sw, doors="-")
    # landing legs
    sc.box(x + 9.0, yy + W - 0.4, z + 0.1, 0.25, 0.25, 0.8, "graphite", sw=0.6)
    # tractor
    cx0 = x + 13.7
    sc.box(cx0, yy + 0.35, z + 0.75, 5.8, W - 0.7, 0.5, "graphite", sw=0.8)   # tractor frame
    sc.box(cx0 + 3.1, yy, z + 1.0, 2.6, W, 2.7, cab_ramp, sw=sw)               # cab
    sc.box(cx0 + 3.1, yy + 0.1, z + 3.7, 2.0, W - 0.2, 0.55, cab_ramp, sw=0.8)  # roof fairing step
    # windscreen on +x face, side window on +y face
    xw = cx0 + 5.7
    sc.poly([(xw, yy + 0.25, z + 2.3), (xw, yy + W - 0.25, z + 2.3), (xw, yy + W - 0.25, z + 3.4),
             (xw, yy + 0.25, z + 3.4)], "#2C3238", None)
    sc.poly([(cx0 + 4.4, yy + W, z + 2.4), (cx0 + 5.5, yy + W, z + 2.4), (cx0 + 5.5, yy + W, z + 3.4),
             (cx0 + 4.4, yy + W, z + 3.4)], "#2C3238", None)
    # grille + door seam
    sc.lines([[(xw, yy + 0.5, z + 1.35 + k * 0.28), (xw, yy + W - 0.5, z + 1.35 + k * 0.28)] for k in range(3)], sw=0.6)
    sc.lines([[(cx0 + 4.2, yy + W, z + 1.2), (cx0 + 4.2, yy + W, z + 3.5)]], sw=0.6)
    # bumper
    sc.box(cx0 + 5.7, yy + 0.1, z + 0.6, 0.25, W - 0.2, 0.5, "graphite", sw=0.6)
    # exhaust stack
    sc.box(cx0 + 2.7, yy + W - 0.35, z + 1.2, 0.25, 0.25, 3.4, "steel", sw=0.6)
    wheels([x + 1.6, x + 2.9, x + 4.2, cx0 + 1.0, cx0 + 2.3, cx0 + 4.7], yy + W)


# --------------------------------------------------------------------------
def locomotive(sc: Scene, x, y, z=0.0, L=22.0, ramp="porcelain", sw=1.0):
    W = 3.0
    sc.box(x + 1.5, y + 0.3, z + 0.4, 4.6, W - 0.6, 0.9, "graphite", sw=0.8)     # rear bogie
    sc.box(x + 7.0, y + 0.45, z + 0.55, L - 14.0, W - 0.9, 0.75, "steeldk", sw=0.8)  # fuel tank
    sc.box(x + L - 6.1, y + 0.3, z + 0.4, 4.6, W - 0.6, 0.9, "graphite", sw=0.8)  # front bogie
    sc.box(x, y, z + 1.3, L, W, 0.5, "graphite", sw=0.8)                         # underframe
    sc.box(x, y + 0.2, z + 1.8, 2.2, W - 0.4, 2.2, ramp, sw=sw)                  # rear short hood
    sc.box(x + 2.2, y + 0.2, z + 1.8, L - 6.2, W - 0.4, 2.8, ramp, sw=sw)        # long hood
    sc.box(x + L - 4.0, y, z + 1.8, 4.0, W, 3.4, ramp, sw=sw)                    # cab (front at +x)
    sc.box(x + L - 3.8, y + 0.2, z + 5.2, 3.6, W - 0.4, 0.3, ramp, sw=0.8)       # cab roof lip
    # windows on front (+x) face
    xf = x + L
    for (ya, yb) in ((y + 0.35, y + 1.35), (y + 1.65, y + 2.65)):
        sc.poly([(xf, ya, z + 3.9), (xf, yb, z + 3.9), (xf, yb, z + 4.8), (xf, ya, z + 4.8)], "#2C3238", None)
    sc.poly([(x + L - 3.4, y + W, z + 3.9), (x + L - 1.0, y + W, z + 3.9), (x + L - 1.0, y + W, z + 4.8),
             (x + L - 3.4, y + W, z + 4.8)], "#2C3238", None)
    # hood louvres
    segs = [[(x + 4.0 + i * 1.1, y + W - 0.2, z + 2.3), (x + 4.0 + i * 1.1, y + W - 0.2, z + 4.0)] for i in range(12)]
    sc.lines(segs, sw=0.5, extra="stroke-opacity:.6")
    # single steel band along the side and front (neutral, no livery)
    sc.poly([(x + 2.2, y + W - 0.2, z + 2.05), (x + L - 4.0, y + W - 0.2, z + 2.05),
             (x + L - 4.0, y + W - 0.2, z + 2.45), (x + 2.2, y + W - 0.2, z + 2.45)], "#81959F", G, 0.5)
    sc.poly([(x + L - 4.0, y + W, z + 2.05), (x + L, y + W, z + 2.05), (x + L, y + W, z + 2.45),
             (x + L - 4.0, y + W, z + 2.45)], "#81959F", G, 0.5)
    sc.poly([(x + L, y, z + 2.05), (x + L, y + W, z + 2.05), (x + L, y + W, z + 2.45), (x + L, y, z + 2.45)],
            "#5C6E78", G, 0.5)

    _bogie_wheels(sc, [x + 2.8, x + 4.6, x + L - 4.6, x + L - 2.8], y + W, z)


def _bogie_wheels(sc, xs, yface, z, r=0.48):
    for wx in xs:
        sc.wheel((wx, yface, z + r), r, hub="#5C6E78")


def flat_wagon(sc: Scene, x, y, z=0.0, L=26.0, loads=("steel", "porcelain"), sw=1.0):
    W = 2.8
    sc.box(x + 0.4, y + 0.3, z + 0.9, L - 0.8, W - 0.6, 0.35, "graphite", sw=0.8)  # centre sill
    sc.box(x, y, z + 1.25, L, W, 0.35, "steeldk", sw=0.8)                          # deck
    n = len(loads)
    if n == 2:
        xs = [x + 0.6, x + L - 0.6 - 12.19]
    else:
        xs = [x + (L - 12.19) / 2]
    for xx, ramp in zip(xs, loads):
        if ramp:
            container(sc, xx, y + 0.18, z + 1.6, ramp, along="x", detail=1, sw=sw)
    _bogie_wheels(sc, [x + 1.6, x + 3.4, x + L - 3.4, x + L - 1.6], y + W, z)


def track(sc: Scene, x0, x1, y, z=0.0, gauge=1.435):
    """Ballast bed + rails along x."""
    sc.box(x0, y - 0.8, z - 0.5, x1 - x0, 4.6, 0.5, "concrete", sw=0.8)
    segs = []
    for i in range(int((x1 - x0) / 1.2)):
        xx = x0 + 0.6 + i * 1.2
        segs.append([(xx, y + 0.2, z), (xx, y + 2.8, z)])
    sc.lines(segs, stroke="#BFBAAC", sw=0.6)
    sc.lines([[(x0, y + 0.8, z), (x1, y + 0.8, z)], [(x0, y + 0.8 + gauge, z), (x1, y + 0.8 + gauge, z)]], sw=0.9)


# --------------------------------------------------------------------------
def rtg_crane(sc: Scene, x, y, z=0.0, span_y=26.0, length_x=14.0, height=20.0, ramp="porcelain", sw=1.0,
              stage="back", hoist=None, box_ramp=None, box_z=None):
    """Rubber-tyred gantry. Legs at (x | x+length_x) x (y | y+span_y). Straddles rows along y.
    stage 'back': legs on the y side (behind the block). 'front': legs on y+span_y + girders + trolley."""
    leg = 1.3
    yb, yf = y, y + span_y
    if stage == "back":
        for xx in (x, x + length_x):
            sc.box(xx - 1.2, yb - 0.6, z, leg + 2.4, leg + 1.2, 1.5, "graphite", sw=0.8)
            sc.box(xx, yb, z + 1.5, leg, leg, height - 1.5, ramp, sw=sw)
        sc.box(x + leg, yb, z + 1.5, length_x - leg, leg, 1.2, ramp, sw=sw)
        sc.box(x + leg, yb, z + height - 2.2, length_x - leg, leg, 2.2, ramp, sw=sw)
        return
    # top girders along y at both x, then trolley; then front legs
    sc.box(x, yb, z + height, leg, span_y + leg, 2.0, ramp, sw=sw)
    ty = hoist if hoist is not None else yb + span_y * 0.5
    sc.box(x - 0.3, ty - 2.0, z + height + 2.0, length_x + leg + 0.6, 4.0, 1.6, "graphite", sw=0.8)
    if box_ramp:
        bz = box_z if box_z is not None else z + 8
        cx = x + (length_x + leg) / 2
        sc.lines([[(cx - 1.0, ty - 0.6, z + height), (cx - 4.0, ty - 0.6, bz + H40 + 0.7)],
                  [(cx + 1.0, ty - 0.6, z + height), (cx + 4.0, ty - 0.6, bz + H40 + 0.7)],
                  [(cx - 1.0, ty + 0.6, z + height), (cx - 4.0, ty + 0.6, bz + H40 + 0.7)],
                  [(cx + 1.0, ty + 0.6, z + height), (cx + 4.0, ty + 0.6, bz + H40 + 0.7)]], sw=0.6)
        container(sc, cx - 6.095, ty - 1.22, bz, box_ramp, along="x", detail=2, sw=sw)
        sc.box(cx - 6.2, ty - 1.3, bz + H40, 12.4, 2.6, 0.7, "graphite", sw=0.7)
    sc.box(x + length_x, yb, z + height, leg, span_y + leg, 2.0, ramp, sw=sw)
    for xx in (x, x + length_x):
        sc.box(xx - 1.2, yf - 0.6, z, leg + 2.4, leg + 1.2, 1.5, "graphite", sw=0.8)
        sc.box(xx, yf, z + 1.5, leg, leg, height - 1.5, ramp, sw=sw)
    sc.box(x + leg, yf, z + 1.5, length_x - leg, leg, 1.2, ramp, sw=sw)
    sc.box(x + leg, yf, z + height - 2.2, length_x - leg, leg, 2.2, ramp, sw=sw)
    # cab hanging off the front leg frame
    sc.box(x + length_x - 2.6, yf - 2.8, z + height - 5.0, 2.4, 2.4, 2.6, "porcelain", sw=0.8)


# --------------------------------------------------------------------------
def aircraft(sc: Scene, x, y, z, scale=1.0, ramp="porcelain", sw=1.0):
    """Generic twin-engine freighter heading +x. Built from boxes/prisms."""
    s = scale
    L = 48 * s
    R = 2.8 * s
    # tail fin (back) first
    fin = [(x + 1 * s, y - 0.25 * s), (x + 8 * s, y - 0.25 * s), (x + 8 * s, y + 0.25 * s), (x + 1 * s, y + 0.25 * s)]
    # wing (far side, -y) first
    wing_far = [(x + 18 * s, y - 0.2 * s), (x + 27 * s, y - 0.2 * s), (x + 22 * s, y - 20 * s), (x + 19.5 * s, y - 20 * s)]
    sc.prism(wing_far, z + 0.6 * R, z + 0.6 * R + 0.5 * s, ramp, sw=sw)
    # far engine
    sc.box(x + 19 * s, y - 8.0 * s, z + 0.6 * R - 2.2 * s, 5 * s, 2.0 * s, 2.0 * s, "steel", sw=sw)
    # tailplane far
    tp_far = [(x + 1 * s, y), (x + 6.5 * s, y), (x + 3.5 * s, y - 8 * s), (x + 1.2 * s, y - 8 * s)]
    sc.prism(tp_far, z + R * 1.2, z + R * 1.2 + 0.35 * s, ramp, sw=sw)
    # fuselage: octagonal-ish prism along x approximated by box + nose
    fus = [(x, y - R * 0.7), (x + L - 6 * s, y - R), (x + L - 1.5 * s, y - R * 0.55), (x + L, y),
           (x + L - 1.5 * s, y + R * 0.55), (x + L - 6 * s, y + R), (x + 6 * s, y + R), (x, y + R * 0.3)]
    sc.prism(fus, z, z + 2 * R, ramp, sw=sw)
    # cockpit windows on nose
    sc.poly([(x + L - 5.2 * s, y + R * 0.95, z + 1.45 * R), (x + L - 2.4 * s, y + R * 0.66, z + 1.45 * R),
             (x + L - 2.6 * s, y + R * 0.68, z + 1.75 * R), (x + L - 5.2 * s, y + R * 0.95, z + 1.75 * R)], "#2C3238", None)
    # fin
    fin_pl = [(x + 0.5 * s, y - 0.25 * s), (x + 7 * s, y - 0.25 * s), (x + 7 * s, y + 0.25 * s), (x + 0.5 * s, y + 0.25 * s)]
    sc.poly([(x + 0.5 * s, y + 0.25 * s, z + 2 * R), (x + 8 * s, y + 0.25 * s, z + 2 * R),
             (x + 3.5 * s, y + 0.25 * s, z + 2 * R + 9 * s), (x + 0.2 * s, y + 0.25 * s, z + 2 * R + 9 * s)],
            PAL[ramp][1], G, sw)
    # near wing
    wing = [(x + 18 * s, y + 0.2 * s), (x + 27 * s, y + 0.2 * s), (x + 22 * s, y + 20 * s), (x + 19.5 * s, y + 20 * s)]
    sc.prism(wing, z + 0.6 * R, z + 0.6 * R + 0.5 * s, ramp, sw=sw)
    tp = [(x + 1 * s, y), (x + 6.5 * s, y), (x + 3.5 * s, y + 8 * s), (x + 1.2 * s, y + 8 * s)]
    sc.prism(tp, z + R * 1.2, z + R * 1.2 + 0.35 * s, ramp, sw=sw)
    # near engine (under wing)
    sc.box(x + 19 * s, y + 6.0 * s, z + 0.6 * R - 2.2 * s, 5 * s, 2.0 * s, 2.0 * s, "steel", sw=sw)
    # cargo door outline on fuselage side (+y)
    sc.lines([[(x + 34 * s, y + R, z + 0.5 * R), (x + 39 * s, y + R, z + 0.5 * R),
               (x + 39 * s, y + R, z + 1.7 * R), (x + 34 * s, y + R, z + 1.7 * R), (x + 34 * s, y + R, z + 0.5 * R)]], sw=0.7)


# --------------------------------------------------------------------------
def truck_y(sc: Scene, x, y, z=0.0, box_ramp="orange", cab_ramp="porcelain", sw=1.0, detail=2, code=None):
    """Tractor + chassis heading +y (cab toward the viewer-left); trailer rear at y."""
    W = 2.5
    sc.shadow([(x, y), (x + W, y), (x + W, y + 19.8), (x, y + 19.8)], 3.6, z=z, k=0.45)
    sc.box(x + 0.35, y + 0.3, z + 0.9, W - 0.7, 13.0, 0.45, "graphite", sw=0.8)
    if box_ramp:
        container(sc, x + 0.03, y + 0.4, z + 1.35, box_ramp, along="y", detail=detail, sw=sw, doors="-",
                  code=code)
    c0 = y + 13.7
    sc.box(x + 0.35, c0, z + 0.75, W - 0.7, 5.8, 0.5, "graphite", sw=0.8)
    sc.box(x, c0 + 3.1, z + 1.0, W, 2.6, 2.7, cab_ramp, sw=sw)
    sc.box(x + 0.1, c0 + 3.1, z + 3.7, W - 0.2, 2.0, 0.55, cab_ramp, sw=0.8)
    yw = c0 + 5.7
    sc.poly([(x + 0.25, yw, z + 2.3), (x + W - 0.25, yw, z + 2.3), (x + W - 0.25, yw, z + 3.4),
             (x + 0.25, yw, z + 3.4)], "#2C3238", None)
    sc.poly([(x + W, c0 + 4.4, z + 2.4), (x + W, c0 + 5.5, z + 2.4), (x + W, c0 + 5.5, z + 3.4),
             (x + W, c0 + 4.4, z + 3.4)], "#2C3238", None)
    sc.box(x + 0.1, yw, z + 0.6, W - 0.2, 0.25, 0.5, "graphite", sw=0.6)
    for wy in (y + 1.6, y + 2.9, y + 4.2, c0 + 1.0, c0 + 2.3, c0 + 4.7):
        sc.wheel((x + W, wy, z + 0.55), 0.55, plane="yz")


def pallet(sc: Scene, x, y, z, dx=1.2, dy=1.0, h=1.3, ramp="concrete", sw=0.6):
    sc.box(x, y, z, dx, dy, 0.15, "steeldk", sw=0.4)
    sc.box(x + 0.04, y + 0.04, z + 0.15, dx - 0.08, dy - 0.08, h, ramp, sw=sw)


def rack_row(sc: Scene, x0, y0, bays, levels, filled, bay_w=2.8, depth=1.1, lev_h=2.2, ramp=None,
             goods=lambda b, l, k: "concrete"):
    """Pallet racking along x, drawn as linework (uprights + beams) with boxed pallets.
    filled(b, l, k) -> bool for pallet slot k (0/1) in bay b, level l."""
    top = levels * lev_h + 0.2
    yb, yf = y0, y0 + depth
    # back frame
    sc.lines([[(x0 + b * bay_w, yb, 0), (x0 + b * bay_w, yb, top)] for b in range(bays + 1)], stroke="#5C6E78", sw=0.9)
    sc.lines([[(x0, yb, l * lev_h), (x0 + bays * bay_w, yb, l * lev_h)] for l in range(1, levels + 1)],
             stroke="#5C6E78", sw=0.9)
    for l in range(levels):
        for b in range(bays):
            bx = x0 + b * bay_w
            for k in range(2):
                if filled(b, l, k):
                    pallet(sc, bx + 0.2 + k * 1.3, yb + 0.05, l * lev_h, ramp=goods(b, l, k), sw=0.5)
    # front frame + beams + side braces
    sc.lines([[(x0 + b * bay_w, yf, 0), (x0 + b * bay_w, yf, top)] for b in range(bays + 1)], sw=1.0)
    sc.lines([[(x0, yf, l * lev_h), (x0 + bays * bay_w, yf, l * lev_h)] for l in range(1, levels + 1)], sw=1.0)
    sc.lines([[(x0 + b * bay_w, yb, l * lev_h), (x0 + b * bay_w, yf, l * lev_h)] for b in (0, bays)
              for l in range(0, levels + 1)], sw=0.8)
