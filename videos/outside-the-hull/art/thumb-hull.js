// Shared by the three thumbnails (thumbnail.html, -b, -c): a seeded cloud of sites (violet dots) and the convex hull
// around them (the blue band), computed here, so the band each page draws is the true hull of the dots it draws.
window.Hull = (() => {
  const NS = "http://www.w3.org/2000/svg";

  function rng(seed) {
    let s = seed >>> 0;
    return () => { s = (Math.imul(s, 1664525) + 1013904223) >>> 0; return s / 4294967296; };
  }

  /** n points inside the ellipse (cx, cy, rx, ry), no two closer than gap, none inside any box in avoid ([x0, y0, x1, y1]). */
  function cloud({ cx, cy, rx, ry, n, seed, gap = 40, avoid = [] }) {
    const r = rng(seed), pts = [];
    for (let tries = 0; pts.length < n && tries < 20000; tries++) {
      const x = r() * 2 - 1, y = r() * 2 - 1;
      if (x * x + y * y > 1) continue;
      const p = [cx + x * rx, cy + y * ry];
      if (avoid.some(([x0, y0, x1, y1]) => p[0] > x0 && p[0] < x1 && p[1] > y0 && p[1] < y1)) continue;
      if (pts.some((q) => Math.hypot(q[0] - p[0], q[1] - p[1]) < gap)) continue;
      pts.push(p);
    }
    return pts;
  }

  /** The convex hull, counter-clockwise (Andrew's monotone chain). */
  function hull(points) {
    const p = [...points].sort((a, b) => a[0] - b[0] || a[1] - b[1]);
    const cross = (o, a, b) => (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0]);
    const lower = [], upper = [];
    for (const q of p) { while (lower.length >= 2 && cross(lower.at(-2), lower.at(-1), q) <= 0) lower.pop(); lower.push(q); }
    for (const q of p.reverse()) { while (upper.length >= 2 && cross(upper.at(-2), upper.at(-1), q) <= 0) upper.pop(); upper.push(q); }
    return lower.slice(0, -1).concat(upper.slice(0, -1));
  }

  function el(tag, attrs, parent) {
    const e = document.createElementNS(NS, tag);
    for (const [k, v] of Object.entries(attrs)) e.setAttribute(k, v);
    if (parent) parent.appendChild(e);
    return e;
  }

  const poly = (pts) => pts.map((p) => p.map((v) => v.toFixed(1)).join(",")).join(" ");

  return { cloud, hull, el, poly };
})();
