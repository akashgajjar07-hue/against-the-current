# Design & UX guidance for "Against the Current" within the approved "Port Signal" identity

Scope: contrast maths, semantic and provenance encoding, reference principles, typography, layout concepts, the Domino Effect signature interaction, component specs, accessibility, and recruiter storytelling. All contrast and colour-vision numbers below come from my own Python run (WCAG 2.x relative-luminance formula; Machado et al. 2009 severity-1.0 CVD matrices in linear RGB; CIE76 ΔE in Lab). Scripts: `/home/claude/scripts/contrast.py`, `/home/claude/scripts/cvd2.py`. Anything that comes from the web has a URL. Anything that is my design judgement is listed under "Inferences".

---

## Q1. WCAG 2.2 contrast ratios for the Port Signal palette, and usage rules

### Takeaway
International Orange **fails all text thresholds on Concrete (2.79:1)**. On Porcelain it reaches only large-text/UI level (3.12:1). Orange is therefore a *fill and signal* colour, never a text colour on light surfaces. **Burnt Signal is the text-safe orange** (6.00:1 on Concrete, 6.72:1 on Porcelain). On orange fills, labels must be **Graphite (5.49:1)**, not white (3.12:1).

### Cited Findings (computed; thresholds from W3C)
Thresholds: AA normal text 4.5:1, AA large text 3:1. Under SC 1.4.11, non-text UI and the "parts of graphics required to understand the content" need 3:1 "against adjacent color(s)". That covers each line in a graph and focus indicators. The requirement does not apply if the same information is conveyed another way, such as embedded labels/values — [W3C Understanding 1.4.11](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)

| Pair (fg / bg) | Ratio | AA normal 4.5 | AA large 3.0 | Non-text 3.0 |
|---|---|---|---|---|
| Graphite / Porcelain | 17.13 | PASS (AAA) | PASS | PASS |
| Graphite / Concrete | 15.30 | PASS (AAA) | PASS | PASS |
| Graphite / Steel | 8.38 | PASS (AAA) | PASS | PASS |
| Porcelain (white) / Burnt Signal | 6.72 | PASS | PASS | PASS |
| Burnt Signal / Concrete | 6.00 | PASS | PASS | PASS |
| Orange / Graphite (either way round) | 5.49 | PASS | PASS | PASS |
| Steel / Burnt Signal | 3.29 | FAIL | PASS | PASS |
| Orange / Porcelain (white on orange) | 3.12 | FAIL | PASS | PASS |
| Orange / Concrete | 2.79 | FAIL | FAIL | FAIL |
| Graphite / Burnt Signal | 2.55 | FAIL | FAIL | FAIL |
| Orange / Burnt Signal | 2.15 | FAIL | FAIL | FAIL |
| Steel / Porcelain | 2.04 | FAIL | FAIL | FAIL |
| Steel / Concrete | 1.83 | FAIL | FAIL | FAIL |
| Orange / Steel | 1.53 | FAIL | FAIL | FAIL |
| Concrete / Porcelain | 1.12 | FAIL | FAIL | FAIL |

(Steel on Graphite = 8.38, the same pair as Graphite / Steel.)

### Inferences — usage rules
1. **Orange as text:** allowed only on Graphite (5.49). Never on Concrete. On Porcelain, only for ≥24px regular or ≥18.66px bold, and better avoided.
2. **Orange buttons and blocks:** Graphite label on Orange fill. Do **not** use white labels on orange for body-size UI text, because 3.12 is large-text only.
3. **Links and inline emphasis on light surfaces:** use Burnt Signal (#A8320B), with an underline so the link is not signalled by colour alone.
4. **White on Burnt Signal (6.72)** works for pressed/active CTA states and "alert" tags.
5. **Graphite on Burnt Signal fails (2.55).** Never put dark text on Burnt.
6. **Harbour Steel** is the *secondary text colour on Graphite* (8.38, AAA): captions, axis labels and metadata on dark chapters. On Concrete or Porcelain it may only be a **fill** with Graphite text on top. Never use it as a line or text on light grounds (1.83 / 2.04).
7. **Concrete vs Porcelain (1.12):** a panel's edge cannot rely on the fill change. Where the boundary identifies a component (inputs, toggles, cards that are controls), add a 1px Graphite hairline. Decorative panel changes are fine without one.
8. **Orange chart marks on Concrete fail 1.4.11 (2.79).** Either direct-label the orange series, which satisfies the "conveyed another way" clause, or give it a 1px Graphite/Burnt outline, or use Burnt Signal for thin lines and Orange only for fat bars/areas with direct labels.
9. **Focus indicator:** on light surfaces use a 2px Graphite outline plus a 2px offset. Optionally add an inner Orange 2px ring for brand, but the Graphite ring is what passes. On Graphite surfaces, an Orange 2px outline passes (5.49).
10. **Distribution check:** the 10% orange budget suits "signal" use (active chapter, the current corridor, the one highlighted series), in the spirit of Datawrapper's advice to colour "only the most important values" — [Datawrapper](https://www.datawrapper.de/blog/colorblindness-part2)

### Gaps
- No APCA (WCAG 3 draft) values computed. WCAG 2.2 is the conformance target.

---

## Q2. Semantic status colours and data-provenance encoding

### Takeaway
Use a **status set that never uses orange hue**, separated mainly by **lightness**, and always paired with a **shape glyph**. Encode provenance with **stroke and fill pattern plus a mono badge**, never hue, so provenance can combine with any status colour.

### Cited Findings
- "You can use any colors you like as long as they vary by lightness." "Blue is the safest hue." Pair blue with orange/red; avoid green with orange/red. Avoid green and pink alongside red or blue. Yellow is light enough to work in mixes. Simulators "aren't 100% correct", so ask colour-blind people to check — [Datawrapper: colorblindness part 2](https://www.datawrapper.de/blog/colorblindness-part2)
- Add a second visual variable: symbols (checkmarks/crosses), at most 3–4 shapes, patterns on maps, line dashes/widths — [Datawrapper](https://www.datawrapper.de/blog/colorblindness-part2)
- Okabe & Ito's Color Universal Design palette is the standard starting point (JFly) — [JFly Color Universal Design](https://jfly.uni-koeln.de/color); [Datawrapper](https://www.datawrapper.de/blog/colorblindness-part2)

**My computed evaluation.** My first candidate set (magenta #B0186E disrupted + teal #1C7A74 recovered) **collapsed under deuteranopia** (ΔE76 = 4.9, effectively the same grey). Ochre watch #B8860B vs brand orange also collapsed (ΔE 6.7 deutan). Rejected.

**Recommended status set (Set B):**

| Status | Hex | L* | on Concrete | on Porcelain | label colour | Glyph |
|---|---|---|---|---|---|---|
| Normal | #5E7686 (deep steel) | 48 | 4.25 (UI pass, text fail) | 4.76 | Graphite text beside it | ● circle |
| Watch | #E8B931 (signal yellow) | 77 | 1.64 (fill only) | 1.84 | Graphite text **on** it (9.31) | ▲ triangle |
| Disrupted | #7A1F5C (port plum) | 29 | 8.61 | 9.64 | White text on it (9.64) | ■ square / ✕ |
| Recovered | #1F6FB2 (harbour blue) | 45 | 4.72 | 5.28 | White on it (5.28) | ✓ check-diamond |

Lowest pairwise ΔE76 including Orange, Burnt and Graphite:
- **Normal vision:** Orange–Burnt 30, Normal–Recovered 31.
- **Deutan:** Watch–Orange 14, Normal–Disrupted 16.
- **Protan:** Orange–Burnt 24, Disrupted–Graphite 25.
- **Tritan:** Normal–Recovered 15.

No pair falls below ~14. Set A's failures were at about 5.

### Inferences
- **Mitigations for the residual weak pairs:**
  - Watch vs Orange (deutan 14): keep Orange out of status meaning entirely. Watch always carries a Graphite outline and ▲.
  - Normal vs Recovered (tritan 15): ✓ glyph plus label.
  - Disrupted vs Graphite: on Graphite backgrounds, give Disrupted marks a Steel 1px outline.
- **Normal should be quiet.** Status palettes read best when "normal" is near-neutral and only exceptions shout. This also protects the 10% orange budget.
- **Yellow watch fails as a thin line on Concrete (1.64).** Use it only as fills/bands with a Graphite edge, or as a ▲ glyph with a Graphite stroke.
- **Provenance encoding** (pattern + badge, typeset in IBM Plex Mono caps, 11–12px, 1px border):

| Provenance | Line marks | Area/bar marks | Badge | Meaning |
|---|---|---|---|---|
| REAL (observed) | solid 2px | solid fill | `REAL` Graphite fill, white text (17:1) | Measured, cited source |
| DERIVED | solid 2px | solid fill + fine 45° hatch (1px @ 4px) | `DERIVED` Graphite outline, solid | Arithmetic on real inputs; formula inspectable |
| ASSUMED | dotted 2px (2–3 gap) | outline only, dotted, no fill | `ASSUMED` dotted outline | Analyst parameter; editable/inspectable |
| SIMULATED | dashed 2px (6–4) | cross-hatch (45°+135°) at 40% ink | `SIM` Graphite outline, dashed border + "SIMULATED" ribbon on panel | Model output; never a fact |

  - Rule: **a chart containing any SIMULATED mark has a persistent panel-level label** ("Simulated scenario — not observed data"). Do not rely only on per-mark encoding.
  - Rule: when real and simulated share an axis, draw a vertical "observed | simulated" divider in Graphite with a mono label (forecast-boundary convention).
- **Hatch fills and 1.4.11:** hatch patterns at 40% ink can drop below 3:1. Keep a solid 1px Graphite outline on every hatched shape so the shape boundary passes.

### Gaps
- Simulation used Machado et al. matrices from memory of the published coefficients; I did not re-fetch the paper. Validate with a tool such as Coblis/Sim Daltonism and with real colour-blind reviewers, per [Datawrapper](https://www.datawrapper.de/blog/colorblindness-part2).
- CIE76 is a crude ΔE. CIEDE2000 would be more rigorous.

---

## Q3. Reference principles (editorial, data-vis, signage, model-making)

### Takeaway
The transferable lessons are discipline, not decoration:
- **Direct labelling** and **one highlighted series** (Datawrapper/FT/Reuters practice).
- **Scroll only where transitions mean something** (Pudding).
- **Countable repeated units instead of scaled icons** (Isotype).
- **Legibility-tested, weight-matched type on contrasting panels** (Kinneir/Calvert).
- **Cutaway/scale-model explanation of physical events** (Washington Post Ever Given).

### Cited Findings
**Scrollytelling — The Pudding** ([Responsive scrollytelling best practices](https://pudding.cool/process/responsive-scrollytelling/)):
- Plan for mobile early.
- Keep the scroll only "if the transitions are truly meaningful", meaning change over time or spatial movement.
- Otherwise stack the charts.
- Avoid steppers and swipe/tap, because they override "default scrolling behavior".
- "don't use vh for scrollytelling"; compute heights from window.innerHeight instead.
- Replace hover with fixed annotations on mobile.
- "short and sweet".
- Related: [scrollytelling-sticky](https://pudding.cool/process/scrollytelling-sticky/), [Introducing Scrollama](https://pudding.cool/process/introducing-scrollama/), [ONS on building scrollytelling](https://digitalblog.ons.gov.uk/2021/06/02/how-we-build-scrollytelling-articles)

**Isotype (Neurath / Reidemeister / Arntz)** ([Wikipedia: Isotype](https://en.wikipedia.org/wiki/Isotype_(picture_language))):
- Greater quantities shown by "a greater number of the same-sized pictogram", not enlarged ones.
- The "transformer" turns complex sources into a self-explanatory chart.
- Standardised symbols avoid perspective.
- "To remember simplified pictures is better than to forget accurate figures."
- See also [Isotype Revisited](https://isotyperevisited.org/2012/08/introduction.php)

**Kinneir & Calvert, Transport** ([Wikipedia: Transport typeface](https://en.wikipedia.org/wiki/Transport_(typeface))):
- Distinctive tails on a/t/l and bar-less fractions "helped legibility".
- "All aspects of signing were investigated and tested, initially on the Preston bypass".
- Heavy weight for dark-on-light, Medium for light-on-dark.
- See also [Thames & Hudson, Calvert on Transport](https://thamesandhudson.com/blogs/all-news-features/designing-the-transport-typeface-margaret-calvert-on-the-making-of-britain-s-road-signs); [Eye Magazine](https://eyemagazine.com/feature/article/a-design-to-sign-roads-by)

**Ever Given explainer:** the Washington Post illustrated how the ship got stuck and how it was freed ("Pulling, digging, and a high tide") — [FlowingData](https://flowingdata.com/?p=63984). FlowingData does not describe the technique, so I did not verify the 3D/cutaway specifics.

**Red Sea coverage examples:**
- Bloomberg's "Red Sea Shipping Chaos, By the Numbers" — [Bloomberg](https://www.bloomberg.com/news/articles/2023-12-19/red-sea-shipping-chaos-in-numbers-as-yemen-houthis-menace-trade)
- ACLED's interactive Red Sea attacks map/dashboard — [ACLED map](https://acleddata.com/platform/interactive-map-red-sea-attacks), [ACLED dashboard](https://acleddata.com/yemen-conflict-observatory/red-sea-attacks-dashboard)
- Axios mapped Houthi vessel attacks — [Axios](https://www.axios.com/2023/12/20/map-houthi-shipping-vessel-attacks-red-sea)
- Reuters' "Escalating emissions" was shortlisted/showcased at the Information is Beautiful Awards — [IIB Awards](https://www.informationisbeautifulawards.com/showcase/7080-escalating-emissions)

**Colour discipline:** colour only key values, use direct labels instead of legends, and keep the number of colours small — [Datawrapper](https://www.datawrapper.de/blog/colorblindness-part2)

### Inferences (transferable principles for Port Signal)
1. **One corridor in Orange, everything else Graphite/Steel.** The "highlight one, grey the rest" editorial idiom fits the 10% orange budget.
2. **Annotation over legend.** Every chart gets 1–3 typeset annotations in DM Sans and direct series labels at line ends.
3. **Geography as protagonist.** Use large, flat, undecorated maps: land in Concrete-darker tint, sea in Porcelain or Concrete, routes as Graphite lines, the disrupted chokepoint in Orange. No bathymetric glow, no dark navy (avoid-list compliant).
4. **Isotype for volumes.** Show TEU diverted as rows of identical container glyphs (1 glyph = N TEU, stated). Never scale a ship icon to show size.
5. **Signage logic for navigation.** Chapter markers behave like route signs: a numbered panel, a high-contrast plate, and consistent placement. Weight-match type to the panel, Heavy-like on light and lighter on dark, echoing Transport's Heavy/Medium rule.
6. **Model-making logic for the isometric scenes.** Architectural models explain by *removal*: cutaway, monochrome base, and a single colour for the subject. Render the infrastructure in Concrete/Steel/Graphite and colour only the element under discussion (Orange) or status colour.
7. **Otl Aicher / DB / Swiss rail:** pictogram grids, a single geometric line weight, and a strict modular grid. *I did not fetch primary sources for Aicher, DB or SBB in this pass. Treat this as a design lineage, not a cited claim.*

### Gaps
- I could not locate specific Reuters Graphics Red Sea or Ever Given interactive URLs. Search returned only wire factboxes. I also could not reach FT visual journalism shipping pieces or the FT Visual Vocabulary repo (robots-blocked on GitHub fetch).
- National Geographic map style, NYT, Awwwards industrial sites, and Aicher/DB/SBB were not fetched. Any principle attributed to them needs a source before publishing.
- No colour-psychology claims made, by design.

---

## Q4. Typography: Barlow Condensed / DM Sans / IBM Plex Mono

### Takeaway
All three are **SIL OFL 1.1**: free to self-host and subset, with the licence included. Barlow draws on California's public (highway) visual style, which fits the infrastructure theme. DM Sans has a full **variable wght + opsz** axis set. Use Plex Mono only for IDs and tabular numerics, never paragraphs.

### Cited Findings
- **Barlow:**
  - SIL OFL 1.1.
  - "three widths and nine weights" (54 styles incl. italics).
  - Inspired by California's public visual style.
  - Variable GX file included, but "Variable font support is currently experimental."
  - Source: [GitHub jpt/Barlow](https://github.com/jpt/Barlow); also [Google Fonts: Barlow Condensed](https://fonts.google.com/specimen/Barlow%2BCondensed/about), [Fontsource](https://fontsource.org/fonts/barlow-condensed/about)
- **DM Sans:**
  - OFL-1.1, by Colophon Foundry, based on the Latin of ITF's Poppins.
  - Variable axes: wght 100–1000, **opsz 9–40**, ital.
  - Latin Extended glyph set.
  - Variable TTF 235 KB (normal), 278 KB (italic), uncompressed and unsubset.
  - Source: [Fontsource DM Sans](https://fontsource.org/fonts/dm-sans/about)
- **IBM Plex:**
  - Licensed "only under the SIL Open Font License".
  - Designed by Mike Abbink at IBM with Bold Monday.
  - Replaced Helvetica as IBM's corporate face in 2017.
  - The source does not state whether Plex Mono has a variable version (Plex Sans Variable exists).
  - Source: [Wikipedia: IBM Plex](https://en.wikipedia.org/wiki/IBM_Plex); [Google Fonts: Plex Mono](https://fonts.google.com/specimen/IBM+Plex+Mono/about)

### Inferences
- **Readability risks.**
  - Barlow Condensed is for display only (≥28px). Its narrow counters hurt legibility at small sizes and in long all-caps strings. Allow all-caps only for ≤4-word kickers with +0.04em tracking.
  - DM Sans carries body, nav and chart labels. Its opsz axis automatically tightens and sharpens small sizes for chart labels.
  - Plex Mono's slashed/dotted zero and distinct 1/l/I suit vessel IMO numbers, container IDs and port codes.
- **Load plan.** Self-host woff2 and subset to Latin plus `₹ € £ $ → – — ° ± × ÷ ≈ ▲ ●`.
  - Barlow Condensed: static 600 + 700 only. The variable font is "experimental", so prefer statics.
  - DM Sans: one variable file (wght + opsz), roman. Add italic only if used.
  - Plex Mono: 400 + 500 statics.
  - `font-display: swap`. Preload only DM Sans and the Barlow 700 used above the fold.
- **Fallback stacks** (match metrics with `size-adjust` / `ascent-override` to limit CLS):
  - Display: `"Barlow Condensed", "Arial Narrow", "Roboto Condensed", "Helvetica Neue Condensed", sans-serif-condensed, Arial, sans-serif`
  - Body: `"DM Sans", system-ui, -apple-system, "Segoe UI", Roboto, Arial, sans-serif`
  - Mono: `"IBM Plex Mono", ui-monospace, "SFMono-Regular", Menlo, Consolas, "Liberation Mono", monospace`
  - Always `font-variant-numeric: tabular-nums` on DM Sans numerals in tables and KPI strips.
- **Type scale** (1rem = 16px; major third ≈1.25 for UI, with a jump for display):

| Token | Font | Size desktop / mobile | Line-height | Use |
|---|---|---|---|---|
| display-xl | Barlow Cond 700 | clamp(3.5rem, 7vw, 6rem) = 56→96px | 0.95 | Landing statement |
| display-l | Barlow Cond 700 | clamp(2.5rem, 4.5vw, 4rem) = 40→64px | 1.0 | Chapter titles |
| display-m | Barlow Cond 600 | 2.25rem / 1.75rem (36/28) | 1.05 | Section heads |
| h3 | DM Sans 600 | 1.5rem / 1.25rem (24/20) | 1.25 | Panel titles |
| kicker | Barlow Cond 600 caps +0.06em | 0.875rem (14) | 1.2 | Chapter numbers ("03 — DOMINO") |
| body-l | DM Sans 400 opsz auto | 1.25rem (20) | 1.5 | Lead paragraphs, max 60ch |
| body | DM Sans 400 | 1.0625rem / 1rem (17/16) | 1.55 | Running text, 60–72ch |
| label | DM Sans 500 | 0.875rem (14) | 1.3 | Nav, chart labels, buttons |
| caption | DM Sans 400 | 0.8125rem (13) | 1.4 | Sources, notes (≥ 4.5:1 always) |
| data-l | Plex Mono 500 | 2rem (32) | 1.1 | KPI figures |
| data | Plex Mono 400 | 0.875rem (14) | 1.4 | IDs, manifest rows, tables |
| badge | Plex Mono 500 caps | 0.6875–0.75rem (11–12) | 1 | Provenance badges |

### Gaps
- I could not measure real woff2 subset sizes: the Google Fonts CSS fetch returned no response through the proxy. Verify with `pyftsubset` and report the actual KB before committing a performance budget. I have no verified per-file numbers.
- Whether IBM Plex Mono ships a variable version is unconfirmed.

---

## Q5. Three layout concepts within Port Signal

### Takeaway
Use **(a) editorial landing** for the 60-second story and Methodology, **(b) map-led** for the Disruption Observatory, and **(c) isometric spatial** for the Domino Effect. The Response Lab/frontier is a hybrid of (a)'s grid with analytical charts. All three share one horizontal chapter bar.

### Cited Findings
- Scroll-driven transitions are justified for "change over time or spatial movement". Otherwise stack the charts, avoid swipe/stepper overrides, and replace hover with annotations on mobile — [Pudding](https://pudding.cool/process/responsive-scrollytelling/)
- Targets ≥24×24 CSS px (AA), with spacing, inline, equivalent and essential exceptions — [W3C 2.5.8](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)

### Inferences

**Shared chrome:** a 56px horizontal chapter bar, sticky.

```
[AGAINST THE CURRENT]  01 Story  02 Observatory  03 Domino  04 Response Lab  05 Method   [Sources]
                                   ▀▀▀▀▀▀▀▀▀▀▀ (4px orange underline = current; aria-current="page")
```

#### (a) Industrial editorial landing — 12-col asymmetric (7/5 then 4/8)
```
DESKTOP 1440
┌───────────────────────────────────────────────────────────────────────────────┐
│ chapter bar                                                                   │
├──────────────────────────────────────────────┬────────────────────────────────┤
│ KICKER 00 — THE 60-SECOND STORY              │  [isometric hero: container    │
│ ONE STRAIT CLOSED.                           │   ship + crane, cut at waterline│
│ 6,000 EXTRA NAUTICAL MILES. (display-xl)     │   Concrete/Steel, ship hull     │
│ Lead paragraph 60ch .....................    │   in Orange]                    │
│ [Read the 2-min case →] [Skip to the model]  │                                │
├──────────────┬───────────────────────────────┴────────────────────────────────┤
│ FACT STRIP   │ 3 annotated figures in Plex Mono, each with REAL/DERIVED badge │
│ (4 col)      │ + source line (no tiles, no icons, hairline separators)        │
├──────────────┴────────────────────────────────────────────────────────────────┤
│ Full-bleed route map: Suez route (dotted, steel) vs Cape route (orange)       │
└───────────────────────────────────────────────────────────────────────────────┘
MOBILE 390
┌───────────────────────┐
│ ≡ AGAINST THE CURRENT │  chapter bar collapses to horizontally scrollable chips
│ 01 02 03 04 05  →     │  (each ≥44px tall; overflow-x with visible scroll cue)
│ KICKER                │
│ ONE STRAIT CLOSED.    │
│ lead (3 lines)        │
│ [isometric hero crop] │
│ fact 1  [REAL]        │
│ fact 2  [DERIVED]     │
│ fact 3  [REAL]        │
│ map (static, labelled)│
│ [Read the case →]     │
└───────────────────────┘
```
Interactions: none required to understand. CTA buttons are Graphite on Orange. The map is a static SVG with direct labels.

#### (b) Interactive map-led research (Observatory)
```
DESKTOP
┌───────────────────────────────────────────────────────────────────────────────┐
│ chapter bar                                                                   │
├───────────────────────────────────────────────────────┬───────────────────────┤
│                                                       │ CORRIDOR: BAB-EL-MANDEB│
│      LARGE FLAT MAP (8 col)                           │ status ■ DISRUPTED     │
│      corridors as Graphite lines, chokepoints as      │ ─────────────────────  │
│      status glyphs (●▲■✓); selected corridor Orange   │ transits/week small-   │
│                                                       │ multiple sparkline     │
│   [time scrubber ◀ ▮▮▮▮▮▮▮▮▯▯ ▶  2023-W48 … 2025-W10] │ [REAL] source line     │
│                                                       │ "What changed" 3 bullets│
├───────────────────────────────────────────────────────┴───────────────────────┤
│ SMALL MULTIPLES: 6 chokepoints × weekly transits, shared y, Orange = selected │
│ [View as table]                                                               │
└───────────────────────────────────────────────────────────────────────────────┘
MOBILE
┌───────────────────────┐
│ chapter chips         │
│ Corridor <select> ▾   │  ← keyboard/screen-reader primary control
│ map (pan disabled,    │
│  fixed extent, tap    │
│  glyph = select)      │
│ status + sparkline    │
│ week stepper ◀ ▶ (44px)│
│ small multiples 2×3   │
│ [View as table]       │
└───────────────────────┘
```
Interactions:
- Select corridor via map glyph or `<select>` (equivalent control satisfies 2.5.8).
- Time scrubber is a native `<input type=range>` with arrow-key steps and a visible week label.
- No scroll-jacking. No hover-only info.

#### (c) Spatial isometric cutaway (Domino Effect)
```
DESKTOP
┌───────────────────────────────────────────────────────────────────────────────┐
│ chapter bar                                                                   │
├───────────────────────────────────────────────────────────────────────────────┤
│ STAGE RAIL: ①─②─③─④─⑤─⑥─⑦─⑧─⑨─⑩   (solid = REAL-backed, dashed = SIM)     │
├────────────────────────────────────────────────┬──────────────────────────────┤
│  ISOMETRIC STRIP SCENE (left→right flow):      │ STAGE 6: FREIGHT RATE        │
│  strait → ship at sea → port cranes → yard →   │ value  +X%  [REAL]           │
│  rail/truck → warehouse → store                │ inputs (Plex Mono table)     │
│  current stage element in Orange; upstream     │ formula: …                   │
│  in status colours; downstream Steel/ghosted   │ [Open assumptions ▸]         │
│                                                │ ◀ Prev stage   Next stage ▶  │
├────────────────────────────────────────────────┴──────────────────────────────┤
│ DELAY LEDGER (Gantt-like): planned vs realised days per stage, cumulative     │
└───────────────────────────────────────────────────────────────────────────────┘
MOBILE
┌───────────────────────┐
│ Stage 6 of 10  ◀ ▶    │
│ iso vignette (single  │
│  stage crop)          │
│ value + badge         │
│ inputs table          │
│ [Assumptions ▸]       │
│ cumulative ledger bar │
└───────────────────────┘
```
Interactions: Prev/Next buttons and the stage rail are both keyboard reachable. URL hash per stage (`#stage-6`) for shareable deep links. Scroll is optional, never required.

**Recommended composition per workspace:**

| Workspace | Concept | Why |
|---|---|---|
| Landing / 60-sec story | (a) | Statement + 3 facts + 1 map; zero interaction needed |
| Disruption Observatory | (b) | Spatial + temporal; Pudding's "spatial movement" justification |
| Domino Effect | (c) | Physical chain is the story; cutaway explains links |
| Response Lab / frontier | (a) grid + frontier scatter + slope charts | Analytical comparison is chart-led, not map-led |
| Methodology | (a), text-led with tables | Credibility = readable prose, source tables, provenance legend |

### Gaps
- No user testing. The layouts are design proposals.

---

## Q6. Signature interaction: "The Domino Effect"

### Takeaway
Keep the Domino Effect, but make it a **ledger, not a toy**. Each domino is a row with **value, provenance badge, inputs, formula and source**, and the physical scene illustrates it. The visual rule: **the dominoes physically change from solid to dashed at the first SIMULATED stage**, so the observed/modelled boundary is the hero moment.

### Cited Findings
- Use line dashes/patterns as a second variable — [Datawrapper](https://www.datawrapper.de/blog/colorblindness-part2)
- Scroll transitions justified when showing change over time/spatial movement — [Pudding](https://pudding.cool/process/responsive-scrollytelling/)
- Example of an observed-event data source for stage 1 (attack events) — [ACLED Red Sea map](https://acleddata.com/platform/interactive-map-red-sea-attacks)

### Inferences — the 10 stages and their default provenance
The data sources are other researchers' scope; the provenance shown here is the *expected* class, to be confirmed.

| # | Stage | Physical scene element | Typical provenance | Inspectable intermediate |
|---|---|---|---|---|
| 1 | Corridor disruption (Bab-el-Mandeb/Red Sea) | Strait with Orange hazard bar | REAL (event data) | event count, dates, source |
| 2 | Carrier routing decision | Ship turning south | REAL (transit counts/announcements) | % transits diverted |
| 3 | Voyage distance & time | Longer route line | DERIVED | nm added ÷ speed (kn) × 24 = days |
| 4 | Effective capacity absorbed | Fewer ships per loop | DERIVED | extra vessels = added days ÷ weekly frequency |
| 5 | Schedule reliability / blank sailings | Calendar blocks missing | REAL (if licensed) else ASSUMED | on-time %, sailings cancelled |
| 6 | Freight rate / surcharges | Rate gauge on container | REAL (index) | index value, date, base |
| 7 | Destination port bunching | Cranes, queue at berth | REAL/DERIVED | arrivals variance, dwell days |
| 8 | Inland transfer (rail/truck/yard) | Yard stacks, rail wagons, trucks | ASSUMED | dwell days, truck availability parameter |
| 9 | DC inventory & replenishment | Warehouse racks emptying | SIMULATED | days-of-cover = stock ÷ daily demand |
| 10 | Customer fulfilment (OTIF/stock-out) | Store shelf | SIMULATED | fill-rate %, lost sales units |

Marking rules at every stage:
1. The stage rail node is solid for REAL/DERIVED, dotted for ASSUMED, and dashed for SIMULATED. The connector line style changes at the boundary.
2. Each value carries a mono badge.
3. Iso illustrations past the boundary are rendered as **wireframe/ghosted** (outline only, Steel). REAL stages are solid-shaded.
4. A persistent label sits in the side panel whenever stage ≥ first SIM stage: "From here on: modelled scenario."
5. **Assumption drawer** per stage lists each parameter with: value, unit, range, rationale, source/"analyst judgement", and an *editable* control. Changing a value re-computes downstream stages and highlights changed numbers for 1.5s (static under reduced-motion).
6. **"Show the maths" toggle** reveals the formula with live numbers (Plex Mono). Example: `3,500 nm ÷ 16 kn ÷ 24 = 9.1 days [DERIVED]`. *The numbers here are illustrative, not research findings.*

**Possibly better signature interaction: "Follow one box".** Track one illustrative container (ID in Plex Mono, e.g. `ATCU 000000-0`, clearly fictional) through the 10 stages. The ledger accumulates *days late* and *cost added*, and the ending is the customer outcome.
- It has the same evidence model, but it gives a narrative protagonist and suits a recruiter's 2-minute path.
- It also reflects a planner's lens (retail floor → planning desk), matching the portfolio's other projects.
- **Recommendation:** ship the Domino ledger as the analytical view and "Follow one box" as its default narrative mode (a toggle between the two).

### Gaps
- Real data availability per stage, especially reliability and rates licensing, is not verified here.

---

## Q7. Component specs, illustration specs, motion, states, accessibility

### Takeaway
Components should read as **signage and manifests, not dashboards**: hairlines, mono IDs, direct labels, sharp corners, and no tiles with icons. Accessibility hinges on 1.4.11 (graphics 3:1 or labelled), 2.5.8 (24px targets), visible focus, and table alternatives for every chart.

### Cited Findings
- 2.5.8 Target Size (Minimum), AA: 24×24 CSS px with the spacing/inline/equivalent/essential exceptions — [W3C](https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html)
- 1.4.11: graph lines and focus indicators need 3:1 against adjacent colours unless the information is conveyed another way. Text inside graphics must meet 1.4.3 — [W3C](https://www.w3.org/WAI/WCAG22/Understanding/non-text-contrast.html)
- Direct labels over keys; limit shapes to 3–4; hover highlight plus tooltips on web, but not as the only path — [Datawrapper](https://www.datawrapper.de/blog/colorblindness-part2)
- Hover triggers accidentally on mobile, so replace it with fixed annotations — [Pudding](https://pudding.cool/process/responsive-scrollytelling/)

### Inferences — specs

**Chapter nav**
- 56px bar on Concrete with a 1px Graphite bottom rule.
- Items in DM Sans 500 14px with a Plex Mono number prefix ("03").
- Current item: 4px Orange underline plus Graphite 600 weight plus `aria-current`. Not colour alone.
- Targets ≥44×44. Focus is a Graphite 2px outline with 2px offset.
- Mobile: horizontal scroll chips with right-edge fade replaced by a visible "→" (no gradients per brand), and a `<nav aria-label="Chapters">`.

**Evidence chip**
- Inline `[REAL · UNCTAD 2024]` in Plex Mono 12px, 1px border in the provenance style, 24px min height.
- Click/Enter opens a popover with source title, date, URL and the exact figure.
- On Concrete: Graphite text and border.

**Assumption drawer**
- Right-side panel, 400px desktop, full-sheet on mobile. `role="dialog"` with focus trap and Esc to close.
- Rows show parameter name (DM Sans), value plus unit (Plex Mono), range, rationale (2 lines), and an ASSUMED badge.
- "Reset to default" button. Edits log to a visible "Changed assumptions (2)" chip.

**Shipment manifest row** (table semantics)
- `ID | Origin → Dest | Mode | ETA planned | ETA modelled | Δ days | Status | Provenance`
- Plex Mono for ID, dates and Δ.
- Status shown as glyph plus word ("▲ Watch"). Δ is right-aligned with tabular-nums.
- Rows have a 1px Steel separator, which is decorative, so 1.83 is acceptable. Zebra stripes off.

**KPI strip (anti-dashboard)**
- A horizontal *sentence-like* strip: big Plex Mono number, a DM Sans clause, then a provenance badge and source.
- Example layout: `+9.1 days | added voyage time, Shanghai→Rotterdam via Cape | DERIVED`.
- No boxes, no icons, no sparkline-in-tile, no up/down arrows in red/green. Max 3–4 items. Hairline dividers.

**Charts**
- *Small multiples:* shared axes, same scale, one highlighted in Orange (with direct label), others Graphite 1.5px. Order by magnitude of change, not alphabetically.
- *Slope charts* (before/after, e.g. transits pre/post): two columns, direct labels both ends, Orange for focus, Graphite for others, Steel for context (fill/band only).
- *Frontier scatter* (Response Lab: cost vs service level):
  - Points are shapes per strategy family, ≤4 shapes.
  - The efficient frontier is a Graphite solid line. Simulated points are dashed-outline, unfilled.
  - The dominated region gets a light Steel fill.
  - The selected strategy is an Orange fill with Graphite outline (outline gives the 3:1 boundary).
- *Gantt-like timeline* (Delay Ledger):
  - Planned bar is a Graphite outline; realised is a solid fill in status colour; simulated is cross-hatch with Graphite outline.
  - Today/observation boundary is a vertical Graphite line labelled "observed | modelled".
- All charts: `<figure>` + `<figcaption>` (title + takeaway sentence), source line, a "View data table" toggle revealing a real `<table>`, and a CSV download.

**Isometric illustration spec**
- Projection: true isometric, axes at 30° from horizontal. For crisp pixel rendering at small sizes, a 2:1 pixel isometric (~26.57°) is a common alternative. Pick one and never mix.
- Line weights at 1× (1440 layout): 1.5px outer silhouette, 1px internal edges, 0.75px detail. All strokes Graphite, no outlines in colour.
- Faces: top = Porcelain, left = Concrete, right = Steel. Fixed light from top-left, and no gradients, ever.
- Colour accent: the single subject in Orange (the diverted ship, the congested berth). Status colours appear only on status-bearing elements (a queue of ships ▲ watch).
- Simulated stages: outline-only (Steel stroke, no fills).
- Scale truth: within one scene, keep relative scale honest or label "not to scale" in a caption. Use Isotype repetition for counts (e.g. 10 identical containers = 1,000 TEU), never enlarged icons.
- Relationships each illustration must communicate:

  | Illustration | Physical relationship it explains |
  |---|---|
  | Ship at strait | narrow chokepoint ↔ global route dependence |
  | Ship on Cape route | distance ↔ time ↔ fuel |
  | Quay cranes + berth queue | arrival bunching ↔ berth capacity |
  | Container yard stacks | dwell time ↔ yard density/reshuffles |
  | Rail wagons / trucks | inland capacity as a second bottleneck |
  | Warehouse cutaway (racks) | days of cover ↔ replenishment lead time |
  | Store shelf | the customer-visible outcome |

- Originality: draw all assets from scratch. Do not trace news-graphic or stock isometric assets.
- Accessibility: `role="img"` with an `aria-label` describing the relationship, not the drawing.

**Motion principles**
- Motion only to show *causation or change of state* (a stage advancing, a value updating). Never decorative.
- Durations 150–250ms for UI, ≤400ms for scene transitions. Easing is standard ease-out. No parallax, no autoplay loops, no scroll-jacking (Pudding: don't override default scrolling).
- `@media (prefers-reduced-motion: reduce)`: replace transitions with instant state change, disable value count-ups, and keep the changed-value highlight as a static outline.

**Loading / empty / error states**
- Loading: a skeleton in Concrete-darker blocks matching the final layout. Use a typeset "Loading AIS transits…" status line (`aria-live="polite"`). No spinners over maps, no shimmer animation (reduced motion by default).
- Empty: say *why* and *what is real*, e.g. "No observed transits for this corridor in this week — data source reports zero, not missing." Missing data is a distinct state shown as a gap in lines (never interpolated) with a "NO DATA" mono label.
- Error: a plain sentence plus retry button plus a link to the static fallback figure.

**WCAG 2.2 AA checklist (project-specific)**
- [ ] Text contrast ≥4.5 (orange text only on Graphite; Burnt for links on light)
- [ ] Non-text ≥3:1, or the information conveyed by labels/patterns (1.4.11)
- [ ] Not colour-only: glyph + word for status, pattern + badge for provenance (1.4.1)
- [ ] Focus visible, Graphite 2px + offset; not obscured by the sticky chapter bar (2.4.11 Focus Not Obscured; set `scroll-padding-top: 72px`)
- [ ] Targets ≥24×24 (aim 44 on touch) (2.5.8)
- [ ] Map keyboard alternative: corridor `<select>`, list of chokepoints as buttons, arrow-key time stepping
- [ ] Dragging alternatives: the time scrubber has ◀ ▶ buttons (2.5.7 Dragging Movements)
- [ ] Every chart has a data table + text takeaway; every illustration has alt text
- [ ] Reduced motion honoured; nothing flashes
- [ ] Reflow at 320px, zoom 200% without loss
- [ ] Drawer/dialog focus management; Esc closes; focus returns to trigger
- [ ] Language and headings structure; one `h1` per workspace

### Gaps
- 2.4.11 and 2.5.7 are named from my knowledge of WCAG 2.2. I did not fetch their Understanding pages this pass.

---

## Q8. Recruiter storytelling paths and opening statements

### Takeaway
Design three explicit entry paths from the landing. Each ends with "what I did / what it shows about me". Lead with the physical event and the candidate's *method*, not the tech stack.

### Cited Findings
- "short and sweet" pacing; a few steps make the point and then end — [Pudding](https://pudding.cool/process/responsive-scrollytelling/)
- "To remember simplified pictures is better than to forget accurate figures" (Isotype motto) argues for one memorable visual per path — [Wikipedia: Isotype](https://en.wikipedia.org/wiki/Isotype_(picture_language))

### Inferences
- **30-second path (landing only):**
  1. Headline statement.
  2. One route map (Suez vs Cape).
  3. Three facts with badges.
  4. One sentence on what the model does.
  5. Buttons: "2-minute case" / "Contact / CV".
- **2-minute path:** Landing → Observatory (one corridor pre-selected, one annotated small multiple) → "Follow one box" through the 10 stages, with an auto-generated summary of days late and cost added → one Response Lab slope chart (best response vs do-nothing) → "What this shows about how I work" (3 bullets).
- **Deep-dive path:** Full Observatory with table views → Domino ledger with assumption drawer → Response Lab frontier → Methodology (sources table, provenance legend, limitations, what is simulated and why) → repo link.
- **Opening statement options** (display-xl, Barlow Condensed):
  1. "One strait closed. Every shelf felt it."
  2. "Ships went the long way round. I measured how far the delay travelled."
  3. "From a missile in the Red Sea to an empty shelf: ten dominoes, each one sourced."
  4. "Against the current: how a 30-km chokepoint reroutes global retail."
  - Check the chokepoint width figure against research notes before use; it is not verified here.
- Every path ends on the same "What's real, what's modelled" summary card. It signals analytical honesty, which is a hiring differentiator for planning/analytics roles.

### Gaps
- No recruiter user research cited. These paths are design proposals.
