"""Six iso icons as an SVG sprite of <symbol>s (inline attributes, no classes)."""
import re
from pathlib import Path
from iso import Scene, Iso, fit, G, PAL, SEA, container
import objects as ob

ROOT = Path(__file__).resolve().parents[2]
SW = 1.3


def tile(sc, s=22.0, top="#E7E4DA"):
    sc.box(-s / 2, -s / 2, -1.6, s, s, 1.6, (top, "#2C3238", "#181C20"), sw=SW)


def ic_ship(iso):
    sc = Scene(96, 96, "i", "Ship", "Container ship icon", iso); sc.inline = True
    tile(sc, top=SEA)
    plan = ob.hull_lines(-10, -2.6, 20, 5.2, bow=6, fine=1.0)
    sc.loft(ob.hull_lines(-10, -2.6, 20, 5.2, bow=7, fine=0.8, rake=-1.2, stern_in=0.3), 0, plan, 2.0,
            ("#5C666E", "#2C3238", "#181C20"), sw=SW)
    sc.box(-9.2, -1.8, 2.0, 2.6, 3.6, 4.2, "porcelain", sw=SW)
    for i, r in enumerate(["steel", "orange", "porcelain"]):
        sc.box(-6.0 + i * 4.2, -2.2, 2.0, 4.0, 4.4, 1.6, r, sw=SW)
    sc.box(-6.0, -2.2, 3.6, 4.0, 4.4, 1.6, "porcelain", sw=SW)
    return sc


def ic_crane(iso):
    sc = Scene(96, 96, "i", "Crane", "Gantry crane icon", iso); sc.inline = True
    tile(sc)
    for yy in (-6.0, 3.0):
        sc.box(-4.5, yy, 0, 1.4, 1.4, 13, "porcelain", sw=SW)
    sc.box(-4.5, -9.0, 13, 1.4, 20.0, 1.6, "porcelain", sw=SW)
    for yy in (-6.0, 3.0):
        sc.box(2.5, yy, 0, 1.4, 1.4, 13, "porcelain", sw=SW)
    sc.box(-4.5, 4.0, 14.6, 8.4, 3.0, 1.2, "graphite", sw=SW)
    sc.lines([[(-0.3, 5.5, 14.6), (-0.3, 5.5, 8.6)]], sw=SW)
    sc.box(-3.6, 4.3, 6.2, 6.6, 2.4, 2.4, "orange", sw=SW)
    sc.box(2.5, -9.0, 13, 1.4, 20.0, 1.6, "porcelain", sw=SW)
    return sc


def ic_truck(iso):
    sc = Scene(96, 96, "i", "Truck", "Truck icon", iso); sc.inline = True
    tile(sc)
    sc.box(-9.5, -1.3, 0.6, 13.5, 2.6, 0.6, "graphite", sw=SW)
    sc.box(-9.5, -1.4, 1.2, 12.0, 2.8, 3.0, "orange", sw=SW)
    sc.box(4.2, -1.4, 0.6, 4.6, 2.8, 4.0, "porcelain", sw=SW)
    sc.poly([(8.8, -1.0, 2.8), (8.8, 1.0, 2.8), (8.8, 1.0, 4.0), (8.8, -1.0, 4.0)], "#2C3238", None)
    for wx in (-7.5, -5.8, 6.6):
        sc.disc((wx, 1.4, 0.6), 0.65, "xz")
    return sc


def ic_train(iso):
    sc = Scene(96, 96, "i", "Train", "Freight train icon", iso); sc.inline = True
    tile(sc)
    sc.lines([[(-11, -0.9, 0.02), (11, -0.9, 0.02)], [(-11, 0.9, 0.02), (11, 0.9, 0.02)]], sw=SW)
    sc.box(-10.5, -1.5, 0.5, 9.5, 3.0, 0.7, "steeldk", sw=SW)
    sc.box(-10.2, -1.3, 1.2, 8.8, 2.6, 2.6, "orange", sw=SW)
    sc.box(-0.5, -1.5, 0.5, 10.5, 3.0, 0.7, "graphite", sw=SW)
    sc.box(-0.3, -1.3, 1.2, 6.2, 2.6, 2.6, "porcelain", sw=SW)
    sc.box(5.9, -1.5, 1.2, 4.0, 3.0, 3.4, "porcelain", sw=SW)
    sc.poly([(9.9, -1.1, 3.4), (9.9, 1.1, 3.4), (9.9, 1.1, 4.2), (9.9, -1.1, 4.2)], "#2C3238", None)
    for wx in (-8.8, -2.8, 1.4, 8.2):
        sc.disc((wx, 1.5, 0.5), 0.5, "xz")
    return sc


def ic_warehouse(iso):
    sc = Scene(96, 96, "i", "Warehouse", "Warehouse icon", iso); sc.inline = True
    tile(sc)
    sc.box(-9, -8, 0, 18, 12, 6.5, "porcelain", sw=SW)
    for k in range(3):
        x0 = -7.0 + k * 5.4
        sc.poly([(x0, 4, 0), (x0 + 3.2, 4, 0), (x0 + 3.2, 4, 3.4), (x0, 4, 3.4)], "#A7B8C2", G, SW)
    sc.box(-9, 4, 4.0, 18, 1.6, 0.4, "porcelain", sw=SW)
    sc.box(3.0, 6.0, 0, 2.4, 2.4, 1.8, "concrete", sw=SW)
    return sc


def ic_plane(iso):
    sc = Scene(96, 96, "i", "Plane", "Freighter aircraft icon", iso); sc.inline = True
    tile(sc)
    ob.aircraft(sc, -11.5, 0.0, 1.0, scale=0.48, sw=SW)
    return sc


ICONS = [("ship", ic_ship), ("crane", ic_crane), ("truck", ic_truck), ("train", ic_train),
         ("warehouse", ic_warehouse), ("plane", ic_plane)]


def build():
    from iso import ZK
    syms = []
    ks = []
    for name, fn in ICONS:
        t = fn(Iso(a=1.0))
        x0, y0, x1, y1 = t.bb
        ks.append(min(88 / (x1 - x0), 88 / (y1 - y0)))
    a = min(ks)
    for name, fn in ICONS:
        oy = 91 - 11 * a - 1.6 * a * ZK
        sc = fn(Iso(a=a, ox=48, oy=oy))
        inner = "".join(sc.items)
        syms.append(f'<symbol id="icon-{name}" viewBox="0 0 96 96"><title>{sc.title}</title>{inner}</symbol>')
    svg = ('<svg xmlns="http://www.w3.org/2000/svg" aria-hidden="true" style="display:none">'
           + "".join(syms) + "</svg>")
    out = ROOT / "site/assets/img/icons.svg"
    out.write_text(svg, encoding="utf-8")
    # preview sheet (uses the symbols)
    uses = "".join(f'<use href="#icon-{n}" x="{i * 112 + 8}" y="8" width="96" height="96"/>' for i, (n, _) in enumerate(ICONS))
    prev = svg.replace('aria-hidden="true" style="display:none"', f'viewBox="0 0 {len(ICONS) * 112 + 8} 112"')
    prev = prev.replace("</svg>", f"{uses}</svg>")
    (ROOT / "design/previews/icons-preview.svg").write_text(prev)
    return out.stat().st_size


if __name__ == "__main__":
    print("icons.svg", round(build() / 1024, 1), "KB")
    from render import render
    render([(ROOT / "design/previews/icons-preview.png", ROOT / "design/previews/icons-preview.svg", 1360, "#F4F2EC")])
