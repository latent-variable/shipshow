// The computed pictures for outside-the-hull: the band (convex hull) around the nails and sites, and the random-line
// tallies of 05 and 05a. Run from the repo root:
//   node videos/outside-the-hull/art/compute.mjs
// It prints every number and writes them into scenes.html between the ART:BEGIN and ART:END markers, where the scene
// script reads them. The random lines use mulberry32 here and in scenes.html, seeded the same, so the lines a viewer
// sees falling are the first lines of the run tallied here (scenes.html checks its own count against these).
// Coordinates are SVG units (y down); 100 units = 1 on the board's ruler.
import { readFileSync, writeFileSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const SCENES = join(HERE, "..", "scenes.html");

function mulberry32(a) {
  return () => {
    a |= 0; a = (a + 0x6d2b79f5) | 0;
    let t = Math.imul(a ^ (a >>> 15), 1 | a);
    t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t;
    return ((t ^ (t >>> 14)) >>> 0) / 4294967296;
  };
}

// Andrew's monotone chain: the hull's vertices, counter-clockwise on screen order is irrelevant here (indices returned).
function hull(pts) {
  const idx = pts.map((_, i) => i).sort((a, b) => pts[a][0] - pts[b][0] || pts[a][1] - pts[b][1]);
  const cross = (o, a, b) => (pts[a][0] - pts[o][0]) * (pts[b][1] - pts[o][1]) - (pts[a][1] - pts[o][1]) * (pts[b][0] - pts[o][0]);
  const lower = [], upper = [];
  for (const i of idx) { while (lower.length >= 2 && cross(lower.at(-2), lower.at(-1), i) <= 0) lower.pop(); lower.push(i); }
  for (const i of idx.slice().reverse()) { while (upper.length >= 2 && cross(upper.at(-2), upper.at(-1), i) <= 0) upper.pop(); upper.push(i); }
  return lower.slice(0, -1).concat(upper.slice(0, -1));
}
const perim = (pts, h) => h.reduce((s, i, k) => { const j = h[(k + 1) % h.length]; return s + Math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1]); }, 0);
const r2 = (x) => Math.round(x * 100) / 100;

// The board: the same nails in 01, 02 and 05b (as sites), and in 08b and 08e. One point inside, one outside.
const NAILS = [[150, 300], [260, 140], [470, 90], [690, 150], [780, 320], [640, 460], [370, 480], [420, 270], [560, 300], [290, 340], [520, 180]];
const INSIDE = [600, 240];
const OUTSIDE = [900, 210];
const H0 = hull(NAILS);
const Hin = hull([...NAILS, INSIDE]);
const Hout = hull([...NAILS, OUTSIDE]);
const band = { hull: H0, hullIn: Hin, hullOut: Hout, length: r2(perim(NAILS, H0) / 100), lengthIn: r2(perim([...NAILS, INSIDE], Hin) / 100), lengthOut: r2(perim([...NAILS, OUTSIDE], Hout) / 100) };
// 05b's shadow: the length of the band's projection on a line, averaged over 3,600 directions; times pi/2 (the constant
// that gives a segment its length) it is the shared bit's price, half the band.
{
  const pts = H0.map((i) => NAILS[i]);
  let s = 0;
  const M = 3600;
  for (let k = 0; k < M; k++) { const a = (k / M) * Math.PI, pr = pts.map((p) => p[0] * Math.cos(a) + p[1] * Math.sin(a)); s += Math.max(...pr) - Math.min(...pr); }
  band.meanShadow = r2(s / M / 100);
  band.bit = r2(band.length / 2);
  band.bitFromShadow = r2((s / M / 100) * Math.PI / 2);
  band.bitOut = r2(band.lengthOut / 2);
}
if (Hin.includes(NAILS.length)) throw new Error("INSIDE is not inside the hull");
if (!Hout.includes(NAILS.length)) throw new Error("OUTSIDE is not outside the hull");

// Lines thrown at random: direction uniform in [0, pi), signed offset uniform in [-R, R] from the centre C: the measure
// that does not change when the plane is turned or shifted (Crofton). A segment is split when its ends are on opposite sides.
const line = (rnd, C, R) => { const th = rnd() * Math.PI, p = (rnd() * 2 - 1) * R; return [th, p]; };
const side = ([th, p], C, q) => (q[0] - C[0]) * Math.cos(th) + (q[1] - C[1]) * Math.sin(th) - p;
const splits = (L, C, a, b) => side(L, C, a) * side(L, C, b) < 0;

// 05: two wires, of length 1 and 2 (drawn at 160 units per unit of length), and 4,000 lines.
const CUTS = { seed: 20261124, n: 4000, C: [500, 290], R: 420, unit: 160, w1: [[200, 360], [338.6, 280]], w2: [[540, 400], [840.7, 290.6]] };
{
  const rnd = mulberry32(CUTS.seed);
  let h1 = 0, h2 = 0;
  CUTS.at = {};
  for (let i = 0; i < CUTS.n; i++) {
    const L = line(rnd, CUTS.C, CUTS.R); if (splits(L, CUTS.C, ...CUTS.w1)) h1++; if (splits(L, CUTS.C, ...CUTS.w2)) h2++;
    if ([100, 300, 600, 1000, 1500, 2000, 3000].includes(i + 1)) CUTS.at[i + 1] = [h1, h2, r2(h2 / h1)];
  }
  const len = (w) => Math.hypot(w[1][0] - w[0][0], w[1][1] - w[0][1]) / CUTS.unit;
  CUTS.len1 = r2(len(CUTS.w1)); CUTS.len2 = r2(len(CUTS.w2));
  CUTS.hits1 = h1; CUTS.hits2 = h2; CUTS.ratio = r2(h2 / h1);
  // Expected hits for a segment of length L: n * 2L / (2 pi R) = n L / (pi R)
  CUTS.expect1 = r2(CUTS.n * CUTS.len1 * CUTS.unit / (Math.PI * CUTS.R));
  CUTS.expect2 = r2(CUTS.n * CUTS.len2 * CUTS.unit / (Math.PI * CUTS.R));
}

// 05a: the 3-4-5 triangle, 120 units per unit; a line splits the shared bit when it crosses the triangle, and then it
// crosses exactly two of its sides. In the same run, a wire of length 6 (perimeter 12 as a thin shape, there and back, the
// same as the triangle's 3 + 4 + 5) is hit about as often as the triangle.
const TRI = { seed: 345, n: 4000, unit: 120, A: [180, 560], B: [660, 560], Cc: [180, 200], W6: [[90, 90], [810, 90]], C: [450, 340], R: 490 };
{
  const rnd = mulberry32(TRI.seed);
  let cross = 0, sides = 0, wire6 = 0;
  const S = [[TRI.A, TRI.B], [TRI.B, TRI.Cc], [TRI.Cc, TRI.A]];
  TRI.at = {};
  for (let i = 0; i < TRI.n; i++) {
    const L = line(rnd, TRI.C, TRI.R);
    const k = S.filter(([a, b]) => splits(L, TRI.C, a, b)).length;
    if (k) cross++;
    sides += k;
    if (splits(L, TRI.C, ...TRI.W6)) wire6++;
    if ([50, 200, 1000].includes(i + 1)) TRI.at[i + 1] = [cross, sides, wire6];
  }
  TRI.cross = cross; TRI.sides = sides; TRI.wire6 = wire6;
  TRI.w6len = r2(Math.hypot(TRI.W6[1][0] - TRI.W6[0][0], TRI.W6[1][1] - TRI.W6[0][1]) / TRI.unit);
  TRI.sideLens = [[TRI.A, TRI.B], [TRI.B, TRI.Cc], [TRI.Cc, TRI.A]].map(([a, b]) => r2(Math.hypot(a[0] - b[0], a[1] - b[1]) / TRI.unit));
}

const ART = { NAILS, INSIDE, OUTSIDE, band, CUTS, TRI };
console.log(JSON.stringify(ART, null, 1));
const src = readFileSync(SCENES, "utf8");
const re = /(\/\* ART:BEGIN[^*]*\*\/)[\s\S]*?(\/\* ART:END \*\/)/;
if (!re.test(src)) throw new Error("scenes.html has no ART:BEGIN ... ART:END markers");
writeFileSync(SCENES, src.replace(re, `$1\n  const ART = ${JSON.stringify(ART)};\n  $2`));
console.log("wrote ART into scenes.html");
