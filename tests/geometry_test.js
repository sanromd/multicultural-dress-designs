// Node test for webapp/geometry.js (run: node tests/geometry_test.js). Exit code 1 on failure.
const G = require("../webapp/geometry.js");
const src = [[0, 0], [40, 0], [40, 30], [0, 30]];
const dst = [[100, 120], [900, 90], [960, 700], [60, 680]];
const H = G.homography(src, dst);
let worst = 0;
src.forEach((p, i) => { const q = G.apply(H, p); worst = Math.max(worst, Math.hypot(q[0] - dst[i][0], q[1] - dst[i][1])); });
const p = [13.7, 21.2], b = G.apply(G.invert(H), G.apply(H, p));
const v = { tx: 5, ty: -7, rot: 270, mirror: true }, r = G.invViewMap(v)(G.viewMap(v)([3, 4]));
const ok = worst < 1e-6 && Math.hypot(b[0] - p[0], b[1] - p[1]) < 1e-9 && Math.hypot(r[0] - 3, r[1] - 4) < 1e-9;
console.log(ok ? "geometry ok" : "geometry FAILED", worst);
process.exit(ok ? 0 : 1);
