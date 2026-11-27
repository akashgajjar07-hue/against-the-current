# Port Signal — design system

Owner: Design agent. Binding names come from `docs/CONTRACTS.md` §6. This document covers how to use them.
Files: `site/assets/css/tokens.css` (tokens), `site/assets/css/base.css` (reset, type, provenance, status, tables, buttons, states), `site/assets/fonts/` (woff2 + OFL licences), `site/assets/img/` (illustrations, icons sprite, patterns, OG image). Generators: `design/iso/*.py`. Visual QA renders: `design/previews/`, `design/illustrations-contact-sheet.png`.

Load order: `tokens.css` → `base.css` → `site.css`. All URLs are relative, so they work under `/against-the-current/`.

---

## 1. Art direction: "Port Signal"

Industrial editorial × global infrastructure. The reference points are architectural model-making (white card terrain on a graphite plinth), Kinneir/Calvert signage discipline, Isotype counting, and FT/Reuters/Pudding editorial graphics.

It must not read like the owner's aviation project. That project uses dark midnight/teal/copper, Space Grotesk/Inter/IBM Plex Mono, globe arcs and radar pulses.

**Never use:** dark navy, blueprint grids, glow, glassmorphism, gradients, rounded corners, dashboard tiles, decorative motion, real logos or liveries.

### Palette roles (target share ≈ 50/20/15/10/5)

| Token | Hex | Role | Share |
|---|---|---|---|
| `--c-concrete` | #F4F2EC | Page ground, default surface | ≈50% |
| `--c-graphite` | #181C20 | Text, linework, plinths, dark chapters, focus ring on light | ≈20% |
| `--c-porcelain` | #FFFFFF | Panels, tables, raised cards (with hairline), iso top faces | ≈15% |
| `--c-orange` | #FF5A1F | **Signal only.** CTA fill, the one highlighted series, the importer's boxes. Never text on light. | ≈10% |
| `--c-steel` | #A7B8C2 | Fills on light; secondary text **only on graphite** | ≈5% |
| `--c-burnt` | #A8320B | Text-safe orange: links, inline emphasis, thin chart lines, `:active` fills | accent |
| `--c-concrete-2` / `-3` | #E7E4DA / #D6D2C4 | Skeletons, map land, cast shadows, ground slabs | derived |
| `--c-ink-muted` | #4A535B | Secondary text on concrete/porcelain (7.0:1) | derived |

Status colours (`--s-normal|watch|disrupted|recovered`) are **never brand orange**. They always carry a shape glyph and a word.

### Hard rules

1. Orange text on concrete fails (2.79:1). Use `--c-burnt` for text accents.
2. Orange buttons take **graphite** labels (5.49:1), never white (3.12:1).
3. Steel is never text or a line on light grounds (1.83–2.04:1).
4. Concrete vs porcelain is 1.12:1. Interactive panels get a 1px graphite hairline (`.surface-panel`).
5. Orange chart marks on concrete fail 1.4.11. Direct-label them, or give them a 1px graphite edge.
6. `border-radius: 0` everywhere. It is set globally in the reset.
7. No CSS gradients. The hatches in `base.css` are SVG tiles, not `linear-gradient`.

---

## 2. Typography

| Family | Files (woff2, subset) | Size | Use |
|---|---|---|---|
| Barlow Condensed 600 | `barlow-condensed-600.woff2` | 13.0 KB | Display ≥ 28px only, uppercase |
| Barlow Condensed 700 | `barlow-condensed-700.woff2` | 13.0 KB | h1/h2, display |
| DM Sans variable (wght 400–700, opsz 9–40) | `dm-sans-var.woff2` | 34.8 KB | Body, UI, h3/h4, chart labels |
| DM Mono 400 | `dm-mono-400.woff2` | 8.0 KB | IDs, tables, numbers, chips |
| DM Mono 500 | `dm-mono-500.woff2` | 8.1 KB | Kickers, badges, KPI figures |
| **Total** | | **≈ 77 KB** | |

**Subset.** Basic Latin, Latin-1, Œœ Šš Žž Ÿ, dashes, quotes, bullets, ellipsis, ‰ ′ ″, €, ™, arrows ← ↑ → ↓ ⇒, − ≈ ≠ ≤ ≥ ± × ·.
- Source: google/fonts `ofl/` (TTF), converted with `pyftsubset --flavor=woff2`.
- DM Sans was instanced to wght 400–700 before subsetting.
- The OFL licences are in `site/assets/fonts/licenses/`.

**Font coverage note.**
- None of the three families contains ▲ ■ ● ✓. Status glyphs are therefore drawn as SVG (see §5) and never rely on font coverage.
- Barlow and DM Mono lack the arrows. The display stack falls back to DM Sans, which has them.

**Preload** only `barlow-condensed-700.woff2` and `dm-sans-var.woff2`. All faces use `font-display: swap`.

### Type scale (tokens)

| Token | Size | Family / weight | Use |
|---|---|---|---|
| `--fs-display-1` | 56 → 96px (clamp) | Barlow 700 caps, lh 0.95 | `h1`, landing statement |
| `--fs-display-2` | 44 → 72px | Barlow 700 caps | Chapter openers |
| `--fs-display-3` | 36 → 56px | Barlow 700 caps | `h2`, section heads |
| `--fs-display-4` | 32 → 40px | Barlow 600 caps | Sub-section |
| `--fs-display-5` | 28px | Barlow 600 caps | Smallest Barlow size allowed |
| `--fs-body-l` | 17px | DM Sans 400, lh 1.55, 66ch | Running text (body default) |
| `--fs-body` | 16px | DM Sans | UI, short text, buttons |
| `--fs-body-s` | 14px | DM Sans | Captions, nav labels, chips |
| `--fs-mono-l` | 13px | DM Mono | Table numbers, IDs, kickers |
| `--fs-mono` | 12px | DM Mono | Evidence chips, source lines |
| `--fs-mono-s` | 11px | DM Mono 500 caps +0.06em | Provenance badges, table headers |
| `--fs-kpi` | 32 → 48px | DM Mono 500 | KPI figures |

**Type rules.**
- `h3`/`h4` are DM Sans 700, so Barlow never drops below 28px.
- The kicker (`.t-kicker`) is DM Mono caps for the same reason.
- Numbers in tables use `td.num` (right-aligned, tabular, slashed zero).

---

## 3. Contrast results (WCAG 2.x, computed)

Script: `python design/qa/contrast.py`. It covers every text/background pair defined in `base.css`.
- Rows marked NEVER are forbidden pairings, listed for reference.
- "Watch fill" and "orange bar" are fills that rely on a graphite edge or label.
- "Steel separator" is decorative only.

Unexpected failures: **0**.

| Use | Foreground | Background | Ratio | Requirement | Result |
|---|---|---|---|---|---|
| Body text | `#181C20` | `#F4F2EC` | 15.30:1 | 4.5:1 (text) | AAA |
| Body text on panels/tables | `#181C20` | `#FFFFFF` | 17.13:1 | 4.5:1 (text) | AAA |
| Secondary text (--c-ink-muted) | `#4A535B` | `#F4F2EC` | 7.00:1 | 4.5:1 (text) | AAA |
| Secondary text on panels | `#4A535B` | `#FFFFFF` | 7.84:1 | 4.5:1 (text) | AAA |
| Links / emphasis (burnt) | `#A8320B` | `#F4F2EC` | 6.00:1 | 4.5:1 (text) | AA |
| Links on panels | `#A8320B` | `#FFFFFF` | 6.72:1 | 4.5:1 (text) | AA |
| Link :active / btn :active | `#FFFFFF` | `#A8320B` | 6.72:1 | 4.5:1 (text) | AA |
| Primary button label | `#181C20` | `#FF5A1F` | 5.49:1 | 4.5:1 (text) | AA |
| Primary button :hover | `#FF5A1F` | `#181C20` | 5.49:1 | 4.5:1 (text) | AA |
| Text on dark chapters | `#FFFFFF` | `#181C20` | 17.13:1 | 4.5:1 (text) | AAA |
| Secondary text on dark | `#A7B8C2` | `#181C20` | 8.38:1 | 4.5:1 (text) | AAA |
| Links on dark (orange) | `#FF5A1F` | `#181C20` | 5.49:1 | 4.5:1 (text) | AA |
| Text on steel fill | `#181C20` | `#A7B8C2` | 8.38:1 | 4.5:1 (text) | AAA |
| Skip link | `#FFFFFF` | `#181C20` | 17.13:1 | 4.5:1 (text) | AAA |
| Disabled button label | `#4A535B` | `#E7E4DA` | 6.16:1 | 4.5:1 (text) | AA |
| Skeleton/neutral fill text | `#181C20` | `#E7E4DA` | 13.47:1 | 4.5:1 (text) | AAA |
| REAL badge | `#FFFFFF` | `#181C20` | 17.13:1 | 4.5:1 (text) | AAA |
| DERIVED badge text vs hatch line | `#181C20` | `#CCCDCE` | 10.76:1 | 4.5:1 (text) | AAA |
| SIMULATED badge text vs hatch line | `#181C20` | `#D5D6D7` | 11.77:1 | 4.5:1 (text) | AAA |
| DERIVED badge on dark vs hatch | `#FFFFFF` | `#515A61` | 7.04:1 | 4.5:1 (text) | AAA |
| Status chip label (outline chip) | `#181C20` | `#FFFFFF` | 17.13:1 | 4.5:1 (text) | AAA |
| Status fill: Normal | `#FFFFFF` | `#5E7686` | 4.76:1 | 4.5:1 (text) | AA |
| Status fill: Watch | `#181C20` | `#E8B931` | 9.31:1 | 4.5:1 (text) | AAA |
| Status fill: Disrupted | `#FFFFFF` | `#7A1F5C` | 9.64:1 | 4.5:1 (text) | AAA |
| Status fill: Recovered | `#FFFFFF` | `#1F6FB2` | 5.28:1 | 4.5:1 (text) | AA |
| Display text (≥28px) graphite on concrete | `#181C20` | `#F4F2EC` | 15.30:1 | 3:1 (large text) | AA large |
| Focus ring on concrete | `#181C20` | `#F4F2EC` | 15.30:1 | 3:1 (non-text) | PASS 3:1 |
| Focus ring on porcelain | `#181C20` | `#FFFFFF` | 17.13:1 | 3:1 (non-text) | PASS 3:1 |
| Focus ring on graphite (orange) | `#FF5A1F` | `#181C20` | 5.49:1 | 3:1 (non-text) | PASS 3:1 |
| Hairline graphite on concrete | `#181C20` | `#F4F2EC` | 15.30:1 | 3:1 (non-text) | PASS 3:1 |
| Status glyph Normal on concrete | `#5E7686` | `#F4F2EC` | 4.25:1 | 3:1 (non-text) | PASS 3:1 |
| Status glyph Recovered on concrete | `#1F6FB2` | `#F4F2EC` | 4.72:1 | 3:1 (non-text) | PASS 3:1 |
| Status glyph Disrupted on concrete | `#7A1F5C` | `#F4F2EC` | 8.61:1 | 3:1 (non-text) | PASS 3:1 |
| Status glyph Watch fill on concrete (edge carries it) | `#E8B931` | `#F4F2EC` | 1.64:1 | 3:1 (non-text) | FAIL 3:1 |
| Burnt chart line on concrete | `#A8320B` | `#F4F2EC` | 6.00:1 | 3:1 (non-text) | PASS 3:1 |
| Orange bar on concrete (needs graphite edge/label) | `#FF5A1F` | `#F4F2EC` | 2.79:1 | 3:1 (non-text) | FAIL 3:1 |
| Steel separator on porcelain (decorative only) | `#A7B8C2` | `#FFFFFF` | 2.04:1 | 3:1 (non-text) | FAIL 3:1 |
| NEVER: orange text on concrete | `#FF5A1F` | `#F4F2EC` | 2.79:1 | 4.5:1 (text) | FAIL |
| NEVER: white text on orange | `#FFFFFF` | `#FF5A1F` | 3.12:1 | 4.5:1 (text) | FAIL |
| NEVER: graphite on burnt | `#181C20` | `#A8320B` | 2.55:1 | 4.5:1 (text) | FAIL |
| NEVER: steel text on concrete | `#A7B8C2` | `#F4F2EC` | 1.83:1 | 4.5:1 (text) | FAIL |

<!-- unexpected failures: 0 -->

---

## 4. Grid and layout

**12-column grid.** Use `.grid` with `--grid-max: 1440px`, a fluid gutter of 16–32px and a fluid margin of 16–64px.

At ≥ 64rem, children use the editorial spans:
- **7/5** — `.span-major` + `.span-minor` (statement | illustration).
- **8/4** — `.span-wide` + `.span-rail` (chart | annotation rail).
- **Full** — `.span-full`.

Below 64rem everything stacks to full width.

**Composition.**
- Prefer asymmetric splits. Never use three equal tiles.
- Separate sections with a 1px graphite hairline (`--hairline`), not cards.
- Use `--rule-heavy` (4px graphite) for chapter breaks and the active nav underline (in orange).

**Spacing.** `--sp-1` … `--sp-10` = 4, 8, 12, 16, 24, 32, 48, 64, 96, 128px. `.flow` gives vertical rhythm inside text blocks.

**Sticky chrome.** The chapter bar is `--nav-height` 56px. `html { scroll-padding-top: 72px }` keeps focused targets visible (WCAG 2.4.11).

---

## 5. Base components (shipped in base.css)

### Provenance

Use `.prov` plus a modifier. Encoding is by stroke and pattern plus a mono word, **never by hue**.

| Class | Look | Meaning |
|---|---|---|
| `.prov-real` | Solid graphite badge, white text | Observed, sourced |
| `.prov-derived` | Solid 1px outline + fine 45° hatch | Computed from REAL |
| `.prov-assumed` | 2px dotted outline | Documented modelling assumption |
| `.prov-simulated` | Dashed outline + cross-hatch | Model output, never a fact |

**Block variants** for panels and rows: `.prov-block-real|derived|assumed|simulated`.

**Panel label.** `.sim-ribbon` ("Simulated scenario — not observed data"). It is **mandatory** on any figure that contains a SIMULATED mark.

**SVG charts.**
- Inline `site/assets/img/patterns.svg` once per page. Browsers do not resolve `fill="url(file.svg#id)"` across files.
- Then use these fills: `#atc-hatch`, `#atc-crosshatch`, `#atc-dots`, `#atc-nodata`, `#atc-derived-fill`, `#atc-simulated-fill`, `#atc-hatch-inverse`, `#atc-crosshatch-inverse`.

| Provenance | Lines | Areas / bars |
|---|---|---|
| REAL | Solid 2px | Solid fill |
| DERIVED | Solid 2px | Solid + `#atc-hatch` |
| ASSUMED | `stroke-dasharray: 1 3` | Outline only, optional `#atc-dots` |
| SIMULATED | `stroke-dasharray: 6 4` | `#atc-simulated-fill` + label |

Every hatched shape keeps a **solid 1px graphite edge**.

### Status chips

- Classes: `.status.status-normal|watch|disrupted|recovered`.
- Glyphs: ● normal, ▲ watch, ■ disrupted, ✓ recovered. They are drawn as SVG data URIs with a graphite edge.
- `.status-fill` puts the label on the status colour.
- The chip always shows the word. Colour is never used alone.

### Buttons

| Class | Default | Hover | Active |
|---|---|---|---|
| `.btn-primary` | Orange, graphite label | Graphite, orange label | Burnt, white label |
| `.btn-secondary` | 2px graphite outline | — | — |

- Disabled buttons get a dashed border on concrete-2.
- Minimum height is 44px.
- Buttons must be `<a>`/`<button>` with `.btn`. Dark surfaces do not recolour `.btn`.

### Other base pieces

- **Tables.** Mono uppercase headers over a 2px graphite rule. Steel hairline rows (decorative). `td.num` and `td.id` cells. Wrap wide tables in `.table-scroll` (give it `tabindex="0"` and a label).
- **Focus.** `:focus-visible` draws a 2px graphite outline with 2px offset. Inside `.surface-dark` the outline is orange.
- **Skip link.** `.skip-link`, the first element in `<body>`.
- **Screen-reader text.** `.sr-only`.

**Surfaces.**

| Class | Use |
|---|---|
| `.surface-concrete` | Default ground |
| `.surface-porcelain` | Raised, non-interactive |
| `.surface-panel` | Porcelain + hairline, for interactive panels |
| `.surface-dark` | Graphite chapter: steel muted text, orange links, inverted badges |

**States.**

| Class | Use |
|---|---|
| `.skeleton` | Static concrete-2 block. No shimmer. |
| `.no-data` | Hatched mono label |
| `.is-changed` | Orange outline that fades over 1.5s. Static under reduced motion. |

---

## 6. Components for the site agent to build

### Chapter nav

- `<nav aria-label="Chapters">`: 56px, sticky (`--z-sticky`), concrete with a 1px graphite bottom rule.
- Items: DM Sans 500 14px with a DM Mono number prefix ("02").
- **Current item:** 4px orange underline + weight 700 + `aria-current="page"`.
- Targets ≥ 44×44.
- **Mobile:** horizontally scrollable chips with a visible "→" cue. No fade gradient.
- **Chapters:** 00 The Breaking Point · 01 Port Signal · 02 The Domino Effect · 03 Response Lab · 04 Evidence Room.

### Evidence chip

- Inline `<button class="prov prov-real">REAL · PortWatch 2026-10-11</button>`, min-height 24px.
- Enter or click opens a popover (`--z-popover`) with source title, date, URL and the exact figure.
- Esc closes it, and focus returns to the chip.

### Provenance badge

- `.prov` as above, beside every number.
- Give it an accessible name, e.g. `<span class="prov prov-simulated"><span class="sr-only">Provenance: </span>Simulated</span>`.

### Assumption drawer

- Right panel, 400px on desktop, full sheet on mobile.
- `role="dialog" aria-modal="true"`, focus trap, Esc closes, focus returns to the trigger.
- `--z-drawer`, with a flat graphite scrim at 40% opacity.
- **Row:** name (DM Sans), value + unit (DM Mono), range, two-line rationale, `.prov-assumed` badge.
- Includes a "Reset to default" `.btn-secondary` and a "Changed assumptions (n)" chip.
- Recomputed values get `.is-changed`.

### Manifest row

- `<table>` columns: `ID | SKU | Option | ETA planned | ETA modelled | Δ days | Status | Provenance`.
- `td.id` holds container codes. Fictional only, e.g. `MGTU 402183 4`.
- `td.num` holds Δ, with tabular numerals and an explicit sign.
- Status is shown as a `.status` chip.

### KPI sentence strip

- Max 3–4 items separated by vertical hairlines. No boxes, icons, sparklines or red/green arrows.
- Each item: `.t-kpi` figure → DM Sans clause (≤ 12 words) → `.prov` badge → `.source-line`.

### Charts (all)

- Wrap each chart in a `<figure>` with a `<figcaption>`: title + one-sentence takeaway.
- Add a `.source-line`, a "View data table" toggle (a real `<table>`) and a CSV download.
- **Direct labels instead of legends.** Highlight one series in orange with a direct label; draw the rest in graphite 1.5px, context in steel fills.
- Axes and ticks: DM Mono 11–12px, graphite. Gridlines in steel 1px on porcelain only (decorative).
- An "observed | modelled" divider (graphite 1px, mono label) appears wherever REAL and SIMULATED share an axis.
- Missing data is a **gap**, never interpolated, with a `NO DATA` label.

### Refusal Frontier chart (Response Lab)

**Axes.**
- x = refusal probability *q*, 0–100%, ticks every 10%.
- y = paired cost difference, **P5r(q) − best heuristic(q)**, in AED. A zero line in graphite 1.5px. Negative = optimiser cheaper.

**Marks.**
- Mean difference: a line with point markers at each q (graphite, 2px, dashed 6/4 because it is SIMULATED).
- **CI band:** the 95% CI as an area in `#atc-simulated-fill` with a 1px graphite edge.
- Small multiples for the refusal models `independent` and `correlated`: two panels on a shared y. Or a toggle, with the second shown as a steel line.

**Regions** (from `frontier.json` labels), shaded behind the band:
- `optimiser_material` (CI entirely below 0): steel fill + `#atc-hatch`.
- `no_material_difference` (CI spans 0): no fill.
- `heuristic_better` (CI above 0): concrete-2 + `#atc-dots`.

Label each region with a mono caps label inside the region.

**Crossover.**
- Mark q\* with a vertical graphite line and a burnt label "q* ≈ 0.xx" (burnt text passes on concrete).
- The selected/inspected q gets an orange marker with a graphite outline.

**Furniture.**
- A persistent `.sim-ribbon` above the plot.
- Keyboard: arrow keys step q, and announce the value plus label via `aria-live="polite"`.

### Other charts

| Chart | Spec |
|---|---|
| Delay & cost ledger (Gantt-like) | Planned = graphite outline bar. Modelled = cross-hatch bar with graphite edge. Cumulative AED on the right rail. |
| Small multiples (Port Signal) | Shared y. Selected chokepoint in orange, direct-labelled. Status glyph per panel. |
| Policy slope / ladder | Mean cost vs P2 with paired-CI whiskers. "Beats P2 in x% of scenarios" as a direct label. |

---

## 7. Illustrations

All illustrations are generated by `design/iso/scenes.py`, using the helpers in `iso.py` and objects in `objects.py`.

| Property | Spec |
|---|---|
| Projection | 2:1 dimetric (26.565°). z foreshortened ×1.2247. |
| Light | From top-left: top faces lightest, left (+y) mid, right (+x) darkest |
| Cast shadows | Flat polygons falling screen-right |
| Linework | Graphite 0.5–1.2px |
| Fills | Palette and its flat tints only. No gradients, filters or blur. |
| Orange | Reserved for the importer's containers (and, in the Domino and intervention scenes, the recommended/protagonist element) |
| Text in drawings | Outlined glyph paths from the shipped DM Mono / Barlow (no runtime font dependency). Fictional codes only: `MGTU 402183 4`, `MV SALT WIND`. |

**Regenerate:** `python design/iso/scenes.py [name]`, then `python design/iso/icons.py`, `python design/iso/extras.py` and `python design/iso/contact.py`.

| File | Size | Use |
|---|---|---|
| `illustrations/hero-strait.svg` (1600×700) | 81 KB | Chapter 00 hero. A graphite plinth model: terraced headlands, a float line closing the strait, MV SALT WIND at anchor with five orange boxes, a sparse queue. Left third is calm space for the headline on desktop. On mobile, crop with `object-fit: cover; object-position: 60% 50%` or show full width. |
| `illustrations/domino-chain.svg` (1600×240) | 31 KB | Chapter 02 stage rail art (see the stage table below). Slabs 01–02 are solid graphite (REAL); 03–10 are dashed, cross-hatched and ghosted white (SIMULATED). Stage numbers are on the slab faces. Titles live in HTML from `domino.json`. |
| `illustrations/container-ship.svg` | 64 KB | Vessel stage / story inline |
| `illustrations/gantry-crane.svg` | 39 KB | Port stage: STS crane lifting the orange box off a berthed ship |
| `illustrations/container-yard.svg` | 63 KB | Yard dwell (ASSUMED): RTG placing the orange box on a truck; orange stack in the front block |
| `illustrations/truck.svg` | 12 KB | Inland capacity, close-up with the container code |
| `illustrations/rail-wagon.svg` | 17 KB | Rail alternative (generic loco, no livery) |
| `illustrations/warehouse.svg` | 74 KB | DC inventory: cutaway, rack fill falling from back (≈90%) to front (≈20%), orange box at dock door 2 |
| `illustrations/intervention-point.svg` | 27 KB | Chapter 03 opener: orange box on a pad, three bands to WAIT (anchorage), DIVERT (east-coast port + truck) and AIR (freighter) plinths |
| `icons.svg` | 19 KB | `<symbol>`s `icon-ship`, `icon-crane`, `icon-truck`, `icon-train`, `icon-warehouse`, `icon-plane` (viewBox 96). Inline attributes, so `<use href="assets/img/icons.svg#icon-ship">` works. Use at 48–96px with `aria-hidden="true"` next to a text label. |
| `patterns.svg` | 2 KB | Provenance pattern defs (inline once per page) |
| `og-image.png` | 1200×630, 136 KB | Social card. Source: `design/og-image.svg`. |

**Domino slab stages** (left to right):
1. strait
2. held vessel
3. east-coast port pressure
4. option fork
5. inland truck
6. customs/bonded seal
7. arrival-uncertainty calendar
8. warehouse
9. shelf
10. recommended response (bars)

This follows the report §18.1 Hormuz chain. If the engine's `domino.json` changes titles, the art still maps 1:1 by position.

### Usage

- Use them as `<img src="assets/img/illustrations/x.svg" alt="…">`.
  - Write the alt text about the **relationship**, e.g. "Diversion moves the queue from the strait to the east-coast berth". Do not describe the drawing.
  - Each SVG also has a `<title>`/`<desc>` and `role="img"`.
- If you inline an illustration, its classes and ids are already prefixed (`hs*`, `cs*`, `gc*`, `cy*`, `tk*`, `rw*`, `wh*`, `ip*`, `dc*`, `dc-xh`), so they will not collide.
- Do not recolour, mirror (that breaks the light direction) or stretch them. Scale proportionally.
- Do not place text over the drawing except in the hero's empty left/top area.
- Caption scenes "Illustrative, not to scale" where scale might be read literally (hero, intervention point).
- Isotype rule for counts: repeat identical container glyphs (state "1 box = N TEU"). Never enlarge one icon.

---

## 8. Motion

- Motion is allowed only to show causation or a change of state: a stage advancing, a value recomputing, a drawer opening.
- **Durations:** `--dur-fast` 150ms, `--dur-ui` 200ms, `--dur-scene` 360ms (≤ 400ms), `--dur-highlight` 1500ms.
- **Easing:** `--ease-out`.
- No parallax, autoplay, loops, scroll-jacking or count-up animations on load.
- `prefers-reduced-motion: reduce`:
  - Duration tokens go to 0.
  - `base.css` clamps all animations and transitions.
  - `.is-changed` becomes a static orange outline.
  - Smooth scrolling is disabled.

---

## 9. Loading, empty, NO DATA, stale and error states

| State | Treatment |
|---|---|
| Loading | `.skeleton` blocks matching the final layout. Typeset status line ("Loading PortWatch transits…") in `aria-live="polite"`. No spinner over maps, no shimmer. |
| Empty (true zero) | Say why and what is real: "Source reports zero transits this week — zero, not missing." |
| NO DATA | `meta.status: "NOT_FETCHED"` or `data: null` → `.no-data` label + `#atc-nodata` hatched plot area. Lines break at gaps; never interpolate or invent. |
| Stale | "Data as of YYYY-MM-DD" `.prov` badge whenever the lag exceeds the threshold (PortWatch lags). |
| Error | Plain sentence + `.btn-secondary` "Retry" + link to the static fallback figure. |

---

## 10. Accessibility checklist (design side)

- Text ≥ 4.5:1 (table above). Non-text ≥ 3:1, or the information is carried by a label.
- Status = glyph + word. Provenance = pattern + word.
- Focus is visible and not hidden by the sticky bar.
- Targets ≥ 24px (44px on touch).
- Every chart has a table and a takeaway. Every illustration has relationship alt text.
- Reduced motion is respected.
- Layout reflows at 320px and works at 200% zoom.
