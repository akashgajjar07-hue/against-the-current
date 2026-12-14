// Code-generated isometric container token (Port Signal guide §10). Used for the
// selection workbench only — never as flagship scene art. Pure function → SVG string.
// Geometry: common isometric projection; long side faces front-left, door end faces front-right.

const SKINS = {
  neutral: { top: "#E4E7E6", side: "#BFC9CE", end: "#A3B2BA", rib: "#8E9DA6", ribHi: "#EEF1F1", line: "#1B4A5C" },
  orange:  { top: "#F48A52", side: "#E8642B", end: "#C9501D", rib: "#B84316", ribHi: "#F9A274", line: "#1B4A5C" },
  fixed:   { top: "#4FA3AA", side: "#12868D", end: "#006970", rib: "#00585E", ribHi: "#8CC9CD", line: "#123746" },
  locked:  { top: "#E2DFD6", side: "#CFCBC0", end: "#BCB7AA", rib: "#A9A497", ribHi: "#ECE9E1", line: "#6A6F72" },
};

const L = 120, W = 46, H = 50, S = 1;
const P = (x, y, z = 0) => [0.866 * (x - y) * S, 0.5 * (x + y) * S - z * S];
const pt = (a) => a.map((v) => v.toFixed(1)).join(",");
const poly = (pts, fill, extra = "") => `<polygon points="${pts.map((p) => pt(P(...p))).join(" ")}" fill="${fill}" ${extra}/>`;
const line = (a, b, stroke, w = 1, extra = "") => { const [x1, y1] = P(...a), [x2, y2] = P(...b); return `<line x1="${x1.toFixed(1)}" y1="${y1.toFixed(1)}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="${stroke}" stroke-width="${w}" ${extra}/>`; };

/**
 * @param {{skin?: "neutral"|"orange"|"fixed"|"locked", plate?: string, hatch?: boolean}} o
 * @returns {string} an <svg> string, aria-hidden (the ID is always given in HTML beside it)
 */
export function containerSVG({ skin = "neutral", plate = "", hatch = false } = {}) {
  const c = SKINS[skin];
  const parts = [];
  // contact shadow
  const [sx, sy] = P(L / 2 + 6, W / 2 + 6, 0);
  parts.push(`<ellipse cx="${sx.toFixed(1)}" cy="${(sy + 4).toFixed(1)}" rx="${(L * 0.62).toFixed(1)}" ry="${(W * 0.42).toFixed(1)}" fill="#123746" opacity=".10"/>`);
  // faces
  parts.push(poly([[0, W, 0], [L, W, 0], [L, W, H], [0, W, H]], c.side));
  parts.push(poly([[L, 0, 0], [L, W, 0], [L, W, H], [L, 0, H]], c.end));
  parts.push(poly([[0, 0, H], [L, 0, H], [L, W, H], [0, W, H]], c.top));
  // corrugation on the long side: paired dark/light ribs
  for (let x = 6; x < L - 4; x += 5.2) {
    parts.push(line([x, W, 4], [x, W, H - 4], c.rib, 1.1));
    parts.push(line([x + 1.6, W, 4], [x + 1.6, W, H - 4], c.ribHi, 0.7, 'opacity=".7"'));
  }
  // roof ribs (across the width)
  for (let x = 7; x < L - 4; x += 6) parts.push(line([x, 2, H], [x, W - 2, H], c.rib, 0.8, 'opacity=".75"'));
  // door end: two leaves, locking bars, cam keepers
  parts.push(line([L, W / 2, 2], [L, W / 2, H - 2], c.line, 1.2));
  for (const y of [W * 0.16, W * 0.34, W * 0.66, W * 0.84]) {
    parts.push(line([L, y, 6], [L, y, H - 6], "#E9ECEC", 1.8));
    parts.push(line([L, y - 2, 12], [L, y + 2, 12], c.line, 1.6), line([L, y - 2, H - 12], [L, y + 2, H - 12], c.line, 1.6));
  }
  // frame rails and corner posts
  const rails = [
    [[0, W, 0], [L, W, 0]], [[0, W, H], [L, W, H]], [[L, 0, 0], [L, W, 0]], [[L, 0, H], [L, W, H]],
    [[0, 0, H], [L, 0, H]], [[0, 0, H], [0, W, H]], [[0, W, 0], [0, W, H]], [[L, W, 0], [L, W, H]], [[L, 0, 0], [L, 0, H]],
  ];
  for (const [a, b] of rails) parts.push(line(a, b, c.line, 2.2, 'stroke-linecap="round"'));
  // corner castings
  for (const p of [[0, W, 0], [L, W, 0], [L, 0, 0], [0, W, H], [L, W, H], [L, 0, H], [0, 0, H]]) {
    const [x, y] = P(...p); parts.push(`<rect x="${(x - 2.2).toFixed(1)}" y="${(y - 2.2).toFixed(1)}" width="4.4" height="4.4" fill="${c.line}"/>`);
  }
  if (hatch) for (let x = 10; x < L; x += 14) parts.push(line([x, W, 2], [Math.min(L, x + 12), W, H - 2], c.line, 0.9, 'opacity=".35"'));
  if (plate) {
    const [px, py] = P(L * 0.5, W, H * 0.5);
    parts.push(`<g transform="translate(${px.toFixed(1)} ${py.toFixed(1)}) skewY(30)"><rect x="-15" y="-8" width="30" height="16" rx="2" fill="#FFFFFF" stroke="${c.line}" stroke-width="1"/><text x="0" y="4.2" text-anchor="middle" font-family="DM Mono, monospace" font-size="11" font-weight="500" fill="#123746">${plate}</text></g>`);
  }
  // view box from projected extents
  const xs = [P(0, W)[0], P(L, 0)[0]], top = P(0, 0, H)[1], bot = P(L, W, 0)[1];
  const vb = [xs[0] - 6, top - 6, xs[1] - xs[0] + 12, bot - top + 18].map((v) => v.toFixed(1)).join(" ");
  return `<svg class="ctoken" viewBox="${vb}" aria-hidden="true" focusable="false" xmlns="http://www.w3.org/2000/svg">${parts.join("")}</svg>`;
}
