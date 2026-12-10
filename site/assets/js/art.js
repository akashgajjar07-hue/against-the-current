// Port Signal "architectural scale model" illustration kit. Pure SVG strings, 30-degree axonometric,
// graphite outlines, matte fills. Orange is reserved for the protagonist box (K5) and actions.
// Nothing here carries data: it is decoration with an alt text supplied by the caller.
const C = { g: "#181C20", con: "#F4F2EC", por: "#FFFFFF", steel: "#A7B8C2", water: "#C9D6DA", water2: "#9FB5BC", or: "#FF5A1F", slab: "#E7E4DA", slab2: "#D6D2C4", ivory: "#ECE6D6" };
const COS = Math.cos(Math.PI / 6), SIN = 0.5;
const P = (x, y, z = 0) => [(x - y) * COS, (x + y) * SIN - z];
const pts = (a) => a.map((p) => p.map((n) => n.toFixed(1)).join(",")).join(" ");
const shade = (hex, f) => {
  const n = parseInt(hex.slice(1), 16);
  const c = [(n >> 16) & 255, (n >> 8) & 255, n & 255].map((v) => Math.max(0, Math.min(255, Math.round(v * f))));
  return `#${c.map((v) => v.toString(16).padStart(2, "0")).join("")}`;
};

// Axonometric box with origin at (x, y, z), size w (x), d (y), h (z). Returns three faces.
export function box(x, y, z, w, d, h, fill = C.ivory, o = {}) {
  const sw = o.sw ?? 1.2;
  const top = [P(x, y, z + h), P(x + w, y, z + h), P(x + w, y + d, z + h), P(x, y + d, z + h)];
  const left = [P(x, y + d, z + h), P(x + w, y + d, z + h), P(x + w, y + d, z), P(x, y + d, z)];
  const right = [P(x + w, y, z + h), P(x + w, y + d, z + h), P(x + w, y + d, z), P(x + w, y, z)];
  const ln = `stroke="${C.g}" stroke-width="${sw}" stroke-linejoin="round"`;
  let s = `<g${o.id ? ` id="${o.id}"` : ""}${o.cls ? ` class="${o.cls}"` : ""}>`;
  s += `<polygon points="${pts(left)}" fill="${shade(fill, 0.86)}" ${ln}/>`;
  s += `<polygon points="${pts(right)}" fill="${shade(fill, 0.68)}" ${ln}/>`;
  s += `<polygon points="${pts(top)}" fill="${fill}" ${ln}/>`;
  if (o.ribs) {
    for (let i = 1; i < o.ribs; i++) {
      const t = i / o.ribs;
      s += `<line x1="${P(x + w * t, y + d, z + h)[0].toFixed(1)}" y1="${P(x + w * t, y + d, z + h)[1].toFixed(1)}" x2="${P(x + w * t, y + d, z)[0].toFixed(1)}" y2="${P(x + w * t, y + d, z)[1].toFixed(1)}" stroke="${C.g}" stroke-opacity=".35" stroke-width=".8"/>`;
    }
  }
  return s + "</g>";
}

// Layered contour slab: stacked, slightly inset layers read as a laser-cut topographic model.
function slab(x, y, w, d, layers, fills) {
  let s = "";
  for (let i = 0; i < layers; i++) {
    const inset = i * 8;
    s += box(x + inset, y + inset, 6 + i * 7, w - inset * 2, d - inset * 2, 7, fills[i % fills.length], { sw: 1 });
  }
  return s;
}

export function ship(x, y, z = 0, o = {}) {
  const n = o.boxes ?? 6, rows = o.rows ?? 2;
  let s = box(x, y, z, 120, 34, 12, "#6E7B84");           // hull
  s += box(x + 100, y + 4, z + 12, 20, 26, 22, C.por);    // bridge
  s += box(x + 104, y + 8, z + 34, 12, 18, 6, C.steel);
  const tints = ["#E9DFC9", "#CFC7B4", "#D9D3C2", "#C8B9A0"];
  for (let r = 0; r < rows; r++) for (let i = 0; i < n; i++) {
    const hero = o.hero && r === rows - 1 && i === Math.floor(n / 2);
    s += box(x + 6 + i * 15, y + 3 + (r % 2) * 14, z + 12 + Math.floor(r / 2) * 9, 13, 13, 9, hero ? C.or : tints[(i + r) % 4], { sw: 1, id: hero ? "model-k5" : null });
  }
  return s;
}

export function crane(x, y, z = 0) {
  const line = `stroke="${C.g}" stroke-width="1.4" stroke-linecap="round"`;
  const [a, b] = P(x, y, z), [c, d] = P(x, y, z + 62), [e, f] = P(x + 38, y, z + 62), [g, h] = P(x - 24, y, z + 62);
  const [i, j] = P(x + 12, y, z + 62), [k, l] = P(x + 12, y, z + 36);
  return box(x - 4, y - 3, z, 8, 6, 5, C.steel) +
    `<g ${line} fill="none"><line x1="${a}" y1="${b}" x2="${c}" y2="${d}"/><line x1="${g}" y1="${h}" x2="${e}" y2="${f}"/><line x1="${i}" y1="${j}" x2="${k}" y2="${l}" stroke-dasharray="2 2"/>
    <line x1="${c}" y1="${d}" x2="${e}" y2="${f - 12}" stroke-opacity=".5"/></g>` +
    box(x + 8, y - 2, z + 28, 8, 6, 6, C.ivory, { sw: 1 });
}

export function truck(x, y, z = 0) {
  return box(x, y, z + 3, 26, 11, 3, C.g) + box(x, y, z + 6, 20, 11, 13, C.ivory, { sw: 1 }) + box(x + 20, y, z + 6, 8, 11, 9, C.steel, { sw: 1 });
}

export function warehouse(x, y, z = 0) {
  let s = box(x, y, z, 70, 46, 24, C.por);
  s += box(x + 6, y + 46, z, 14, 1, 14, C.steel, { sw: 1 }) + box(x + 26, y + 46, z, 14, 1, 14, C.steel, { sw: 1 });
  return s + box(x + 4, y + 2, z + 24, 62, 42, 4, C.slab2);
}

export function plane(x, y, z = 0) {
  return box(x, y, z + 3, 40, 7, 7, C.por) + box(x + 10, y - 20, z + 5, 10, 47, 2, C.steel, { sw: 1 }) + box(x - 3, y + 1, z + 6, 6, 5, 12, C.steel, { sw: 1 });
}

// Hero: laser-cut land either side of a narrow resin channel; the ship waits in the open basin with one orange box.
export function heroModel() {
  const Z = 34; // top of the slabs
  let g = "";
  g += box(-24, -24, -16, 508, 348, 16, C.slab2);                              // studio plinth
  g += box(0, 0, 0, 460, 300, 6, C.water);                                     // resin water
  g += box(196, 0, 6, 68, 196, 0.5, C.water2, { sw: 0.6 });                    // channel tint
  g += slab(0, 0, 196, 196, 4, [C.por, C.slab, C.por, C.slab]);                // port side
  g += slab(264, 0, 196, 196, 4, [C.slab, C.por, C.slab, C.por]);              // east side
  g += warehouse(30, 18, Z);
  for (let i = 0; i < 3; i++) g += box(30 + i * 17, 90, Z, 15, 11, 9, ["#E9DFC9", "#CFC7B4", "#D9D3C2"][i], { sw: 1 });
  for (let i = 0; i < 3; i++) g += box(30 + i * 17, 104, Z, 15, 11, 9, ["#D9D3C2", "#E9DFC9", "#CFC7B4"][i], { sw: 1 });
  g += truck(30, 140, Z) + truck(70, 150, Z);
  g += crane(158, 70, Z) + crane(158, 120, Z);
  g += box(294, 30, Z, 60, 120, 1, C.slab2, { sw: 0.8 });                      // airstrip
  g += plane(300, 70, Z + 1);
  g += ship(150, 214, 6, { boxes: 6, rows: 2, hero: true });
  g += box(330, 215, 6, 70, 30, 14, C.por, { sw: 1 }) + box(338, 222, 20, 30, 16, 8, C.steel, { sw: 1 }); // distant tanker/pier
  return `<svg class="scale-model" viewBox="-315 -49 769 483" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="hm-t"><title id="hm-t">An architectural scale model: a ship waits in the open water beside a narrow channel with one orange box among its cargo, while cranes, trucks and a warehouse stand on laser-cut land.</title><g class="sm-body">${g}</g></svg>`;
}
export function fitHero(svg) {
  const b = svg.querySelector(".sm-body").getBBox(); const pad = 14;
  svg.setAttribute("viewBox", `${(b.x - pad).toFixed(0)} ${(b.y - pad).toFixed(0)} ${(b.width + pad * 2).toFixed(0)} ${(b.height + pad * 2).toFixed(0)}`);
}

// Small journey scenes for the K5 strip (five stages). Each returns an <svg> string, 160x110 viewBox.
const wrap = (b, t) => `<svg viewBox="0 0 200 130" xmlns="http://www.w3.org/2000/svg" aria-hidden="true" focusable="false"><g transform="translate(100,70)">${b}</g></svg>`;
export const stageArt = {
  wait: () => wrap(box(-60, -20, -14, 120, 40, 4, C.water) + ship(-40, -4, -8, { boxes: 4, rows: 1, hero: true }).replace(/<g id="model-k5"/, "<g"), "wait"),
  request: () => wrap(box(-50, -22, -14, 100, 44, 4, C.water) + ship(-34, -2, -8, { boxes: 3, rows: 1, hero: true }).replace(/<g id="model-k5"/, "<g") + plane(-6, -34, 4).replace(/#FFFFFF/g, C.por), "request"),
  slots: () => wrap(box(-52, -14, -14, 104, 32, 3, C.slab) + [0, 1, 2].map((i) => box(-44 + i * 34, -2, -11, 28, 14, 2, i === 2 ? C.or : i === 0 ? C.steel : C.por, { sw: 1 })).join("") + truck(-20, -6, -6), "slots"),
  stock: () => wrap(warehouse(-35, -22, -14) + box(-8, 8, -12, 14, 12, 9, C.or, { sw: 1 }), "stock"),
  orders: () => wrap(box(-40, -14, -14, 80, 28, 3, C.slab) + [0, 1, 2, 3].map((i) => box(-34 + i * 18, -6, -11, 12, 12, 14 - i * 3, i === 0 ? C.or : C.por, { sw: 1 })).join(""), "orders"),
};

// Products for shelves (used by the shelf countdown): returns small isometric item stacks as SVG fragments.
export function product(kind, n = 1) {
  const fills = { drill: "#3B4651", adhesive: "#D9C9A3", led: "#EEF3F5" };
  let s = "";
  for (let i = 0; i < n; i++) {
    if (kind === "led") s += box(0, 0, i * 4, 24, 14, 3, fills.led, { sw: 1 });
    else if (kind === "adhesive") s += box(0, 0, i * 7, 18, 12, 6, fills.adhesive, { sw: 1 });
    else s += box(0, 0, i * 9, 16, 12, 8, fills.drill, { sw: 1 }) + box(3, 2, i * 9 + 8, 6, 5, 2, C.steel, { sw: 0.8 });
  }
  return s;
}
export { C as palette };
