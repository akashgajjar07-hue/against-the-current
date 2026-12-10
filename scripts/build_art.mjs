// Regenerates static illustrations from the art kit (no network, no AI image service).
import { heroModel, ship, truck, plane, box, palette, crane, warehouse } from "../site/assets/js/art.js";
import { writeFileSync } from "node:fs";

const out = (n, s) => writeFileSync(new URL(`../site/assets/img/illustrations/${n}`, import.meta.url), s + "\n");
const svg = (vb, body, title) => `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${vb}" role="img" aria-label="${title}">${body}</svg>`;

out("hero-model.svg", heroModel());
out("opt-wait.svg", svg("-120 -50 240 120", box(-90, -30, -8, 180, 60, 6, palette.water) + ship(-60, -14, -2, { boxes: 5, rows: 2, hero: true }), "A container ship waiting at anchor"));
out("opt-divert.svg", svg("-120 -50 240 120", box(-90, -30, -8, 180, 60, 6, palette.slab) + truck(-50, -6, 0) + box(-20, -4, 9, 16, 12, 10, palette.or, { sw: 1 }) + crane(40, -10, 0), "A box moves from a quay onto a truck"));
out("opt-air.svg", svg("-120 -60 240 120", box(-90, -30, -8, 180, 60, 4, palette.slab) + plane(-30, -4, 4) + box(20, -4, 0, 14, 12, 10, palette.or, { sw: 1 }), "A plane beside the most urgent boxes"));
console.log("wrote illustrations");
