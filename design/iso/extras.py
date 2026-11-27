"""patterns.svg (provenance <pattern> defs) and og-image (1200x630)."""
from pathlib import Path
from iso import glyph_path, G
ROOT = Path(__file__).resolve().parents[2]
IMG = ROOT / "site/assets/img"

PATTERNS = f'''<svg xmlns="http://www.w3.org/2000/svg" width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute">
<!-- Port Signal provenance patterns. Inline this file's <defs> once per page
     (external url(file#id) fills are not supported by browsers).
     REAL: solid fill, no pattern. DERIVED: fine 45deg hatch. ASSUMED: dotted outline (stroke-dasharray 1 3) + atc-dots fill optional.
     SIMULATED: dashed outline (6 4) + cross-hatch + text label. Always keep a solid 1px graphite edge on hatched areas. -->
<defs>
  <pattern id="atc-hatch" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="4" height="4" fill="none"/><path d="M0 0V4" stroke="{G}" stroke-width="1" stroke-opacity=".45"/></pattern>
  <pattern id="atc-crosshatch" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <path d="M0 0V6M0 0H6" stroke="{G}" stroke-width="1" stroke-opacity=".4"/></pattern>
  <pattern id="atc-dots" width="5" height="5" patternUnits="userSpaceOnUse">
    <circle cx="2.5" cy="2.5" r=".8" fill="{G}" fill-opacity=".45"/></pattern>
  <pattern id="atc-nodata" width="8" height="8" patternUnits="userSpaceOnUse" patternTransform="rotate(-45)">
    <path d="M0 0V8" stroke="{G}" stroke-width="1" stroke-opacity=".18"/></pattern>
  <pattern id="atc-hatch-inverse" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <path d="M0 0V4" stroke="#A7B8C2" stroke-width="1" stroke-opacity=".6"/></pattern>
  <pattern id="atc-crosshatch-inverse" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <path d="M0 0V6M0 0H6" stroke="#A7B8C2" stroke-width="1" stroke-opacity=".55"/></pattern>
  <!-- Pre-composed fills: pattern over a base colour, for areas/bars -->
  <pattern id="atc-derived-fill" width="4" height="4" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="4" height="4" fill="#A7B8C2"/><path d="M0 0V4" stroke="{G}" stroke-width="1" stroke-opacity=".5"/></pattern>
  <pattern id="atc-simulated-fill" width="6" height="6" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
    <rect width="6" height="6" fill="#FFFFFF"/><path d="M0 0V6M0 0H6" stroke="{G}" stroke-width="1" stroke-opacity=".4"/></pattern>
</defs>
</svg>'''


def outline(text, x, y, size, font, fill=G, anchor="start", track=0.0):
    d, adv = glyph_path(text, font)
    s = size / 1000.0
    shift = {"start": 0, "middle": -adv / 2, "end": -adv}[anchor]
    return f'<path transform="matrix({s:.5f} 0 0 {-s:.5f} {x + shift * s:.2f} {y:.2f})" fill="{fill}" d="{d}"/>'


def og():
    hero = (IMG / "illustrations/hero-strait.svg").resolve()
    W, H = 1200, 630
    parts = [f'<rect width="{W}" height="{H}" fill="#F4F2EC"/>']
    # hero crop on the right, bleeding off the right edge
    import re
    h = hero.read_text()
    vb = re.search(r'viewBox="([^"]+)"', h).group(1)
    inner = h[h.index(">") + 1:h.rindex("</svg>")]
    parts.append(f'<svg x="470" y="168" width="960" height="420" viewBox="{vb}">{inner}</svg>')
    # signage plate (graphite) top-left with title
    parts.append(f'<rect x="0" y="0" width="{W}" height="10" fill="#FF5A1F"/>')
    parts.append(outline("INTERACTIVE INDUSTRIAL RESEARCH  —  HORMUZ 2026", 64, 86, 17, "mono", fill="#181C20"))
    parts.append(outline("AGAINST", 60, 196, 116, "display"))
    parts.append(outline("THE CURRENT", 60, 300, 116, "display"))
    parts.append(f'<rect x="64" y="332" width="120" height="6" fill="#FF5A1F"/>')
    parts.append(outline("One strait closed. Every box came", 64, 386, 26, "sans"))
    parts.append(outline("ashore on the wrong coast.", 64, 420, 26, "sans"))
    parts.append(f'<rect x="64" y="510" width="470" height="1" fill="#181C20"/>')
    parts.append(outline("REAL · DERIVED · ASSUMED · SIMULATED", 64, 544, 15, "mono", fill="#4A535B"))
    parts.append(outline("Every number labelled. Fictional importer.", 64, 570, 15, "mono", fill="#4A535B"))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
           + "".join(parts) + "</svg>")
    out = ROOT / "site/assets/img/illustrations/_og.svg"
    out.write_text(svg)
    return out


if __name__ == "__main__":
    (IMG / "patterns.svg").write_text(PATTERNS)
    src = og()
    from render import render
    render([(IMG / "og-image.png", src, 1200, "#F4F2EC")])
    keep = ROOT / "design/og-image.svg"
    keep.write_text(src.read_text())
    src.unlink()
    print("patterns.svg", (IMG / "patterns.svg").stat().st_size, "og-image.png", (IMG / "og-image.png").stat().st_size)
