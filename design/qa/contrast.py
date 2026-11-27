"""WCAG 2.x contrast check for every text/background pair defined in tokens.css / base.css.
Run: python design/qa/contrast.py  -> prints a markdown table (pasted into docs/design-system.md)."""

def lum(h):
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    c = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def ratio(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


def blend(fg, bg, alpha):
    f = [int(fg.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    b = [int(bg.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)]
    return "#%02X%02X%02X" % tuple(round(alpha * x + (1 - alpha) * y) for x, y in zip(f, b))


T = dict(orange="#FF5A1F", graphite="#181C20", concrete="#F4F2EC", steel="#A7B8C2", porcelain="#FFFFFF",
         burnt="#A8320B", normal="#5E7686", watch="#E8B931", disrupted="#7A1F5C", recovered="#1F6FB2",
         concrete2="#E7E4DA", inkmuted="#4A535B", graphite2="#2A3036")
# hatch line colours behind badge text (worst case: text sits on a hatch line)
T["hatch_derived"] = blend(T["graphite"], T["porcelain"], 0.22)
T["hatch_sim"] = blend(T["graphite"], T["porcelain"], 0.18)
T["hatch_derived_dark"] = blend(T["steel"], T["graphite"], 0.40)

# (use, fg, bg, kind) kind: text | large | ui
PAIRS = [
    ("Body text", "graphite", "concrete", "text"),
    ("Body text on panels/tables", "graphite", "porcelain", "text"),
    ("Secondary text (--c-ink-muted)", "inkmuted", "concrete", "text"),
    ("Secondary text on panels", "inkmuted", "porcelain", "text"),
    ("Links / emphasis (burnt)", "burnt", "concrete", "text"),
    ("Links on panels", "burnt", "porcelain", "text"),
    ("Link :active / btn :active", "porcelain", "burnt", "text"),
    ("Primary button label", "graphite", "orange", "text"),
    ("Primary button :hover", "orange", "graphite", "text"),
    ("Text on dark chapters", "porcelain", "graphite", "text"),
    ("Secondary text on dark", "steel", "graphite", "text"),
    ("Links on dark (orange)", "orange", "graphite", "text"),
    ("Text on steel fill", "graphite", "steel", "text"),
    ("Skip link", "porcelain", "graphite", "text"),
    ("Disabled button label", "inkmuted", "concrete2", "text"),
    ("Skeleton/neutral fill text", "graphite", "concrete2", "text"),
    ("REAL badge", "porcelain", "graphite", "text"),
    ("DERIVED badge text vs hatch line", "graphite", "hatch_derived", "text"),
    ("SIMULATED badge text vs hatch line", "graphite", "hatch_sim", "text"),
    ("DERIVED badge on dark vs hatch", "porcelain", "hatch_derived_dark", "text"),
    ("Status chip label (outline chip)", "graphite", "porcelain", "text"),
    ("Status fill: Normal", "porcelain", "normal", "text"),
    ("Status fill: Watch", "graphite", "watch", "text"),
    ("Status fill: Disrupted", "porcelain", "disrupted", "text"),
    ("Status fill: Recovered", "porcelain", "recovered", "text"),
    ("Display text (≥28px) graphite on concrete", "graphite", "concrete", "large"),
    ("Focus ring on concrete", "graphite", "concrete", "ui"),
    ("Focus ring on porcelain", "graphite", "porcelain", "ui"),
    ("Focus ring on graphite (orange)", "orange", "graphite", "ui"),
    ("Hairline graphite on concrete", "graphite", "concrete", "ui"),
    ("Status glyph Normal on concrete", "normal", "concrete", "ui"),
    ("Status glyph Recovered on concrete", "recovered", "concrete", "ui"),
    ("Status glyph Disrupted on concrete", "disrupted", "concrete", "ui"),
    ("Status glyph Watch fill on concrete (edge carries it)", "watch", "concrete", "ui"),
    ("Burnt chart line on concrete", "burnt", "concrete", "ui"),
    ("Orange bar on concrete (needs graphite edge/label)", "orange", "concrete", "ui"),
    ("Steel separator on porcelain (decorative only)", "steel", "porcelain", "ui"),
    ("NEVER: orange text on concrete", "orange", "concrete", "text"),
    ("NEVER: white text on orange", "porcelain", "orange", "text"),
    ("NEVER: graphite on burnt", "graphite", "burnt", "text"),
    ("NEVER: steel text on concrete", "steel", "concrete", "text"),
]


def verdict(r, kind):
    if kind == "text":
        return "AAA" if r >= 7 else "AA" if r >= 4.5 else "FAIL"
    if kind == "large":
        return "AA large" if r >= 3 else "FAIL"
    return "PASS 3:1" if r >= 3 else "FAIL 3:1"


if __name__ == "__main__":
    print("| Use | Foreground | Background | Ratio | Requirement | Result |")
    print("|---|---|---|---|---|---|")
    fails = 0
    for use, fg, bg, kind in PAIRS:
        r = ratio(T[fg], T[bg])
        v = verdict(r, kind)
        req = {"text": "4.5:1 (text)", "large": "3:1 (large text)", "ui": "3:1 (non-text)"}[kind]
        print(f"| {use} | `{T[fg]}` | `{T[bg]}` | {r:.2f}:1 | {req} | {v} |")
        if "FAIL" in v and not use.startswith(("NEVER", "Steel separator", "Orange bar", "Status glyph Watch")):
            fails += 1
    print(f"\n<!-- unexpected failures: {fails} -->")
