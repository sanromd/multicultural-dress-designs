// Geometry for the projector: a homography from the cutting table (cm) to the screen (px),
// and the view transform that places a pattern piece on the table (pan, rotate, mirror).
// Plain functions, no dependencies; loaded by index.html and by the Node tests.
(function (root) {
  "use strict";

  // Solve A x = b (n x n) by Gaussian elimination with partial pivoting.
  function solve(A, b) {
    const n = b.length;
    const M = A.map((row, i) => row.concat([b[i]]));
    for (let c = 0; c < n; c++) {
      let p = c;
      for (let r = c + 1; r < n; r++) if (Math.abs(M[r][c]) > Math.abs(M[p][c])) p = r;
      if (Math.abs(M[p][c]) < 1e-12) throw new Error("singular system: corners are collinear");
      [M[c], M[p]] = [M[p], M[c]];
      for (let r = 0; r < n; r++) {
        if (r === c) continue;
        const f = M[r][c] / M[c][c];
        for (let k = c; k <= n; k++) M[r][k] -= f * M[c][k];
      }
    }
    return M.map((row, i) => row[n] / row[i]);
  }

  // Homography H (3x3, row-major array of 9) with H * [x, y, 1] ~ [u, v, 1] for the 4 point pairs.
  function homography(src, dst) {
    const A = [], b = [];
    for (let i = 0; i < 4; i++) {
      const [x, y] = src[i], [u, v] = dst[i];
      A.push([x, y, 1, 0, 0, 0, -u * x, -u * y]); b.push(u);
      A.push([0, 0, 0, x, y, 1, -v * x, -v * y]); b.push(v);
    }
    const h = solve(A, b);
    return [h[0], h[1], h[2], h[3], h[4], h[5], h[6], h[7], 1];
  }

  function apply(H, p) {
    const w = H[6] * p[0] + H[7] * p[1] + H[8];
    return [(H[0] * p[0] + H[1] * p[1] + H[2]) / w, (H[3] * p[0] + H[4] * p[1] + H[5]) / w];
  }

  function invert(H) {
    const [a, b, c, d, e, f, g, h, i] = H;
    const A = e * i - f * h, B = -(d * i - f * g), C = d * h - e * g;
    const det = a * A + b * B + c * C;
    const m = [A, -(b * i - c * h), b * f - c * e, B, a * i - c * g, -(a * f - c * d), C, -(a * h - b * g), a * e - b * d];
    return m.map((v) => v / det);
  }

  // Screen-space length (px) of 1 cm on the table near point p (cm), along x and y.
  function localScale(H, p) {
    const o = apply(H, p), ex = apply(H, [p[0] + 1, p[1]]), ey = apply(H, [p[0], p[1] + 1]);
    return [Math.hypot(ex[0] - o[0], ex[1] - o[1]), Math.hypot(ey[0] - o[0], ey[1] - o[1])];
  }

  // View: piece coordinates (cm) -> table coordinates (cm).
  // Order: mirror about x = 0, rotate by `rot` degrees, then translate by (tx, ty).
  function viewMap(view) {
    const r = (view.rot || 0) * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
    const m = view.mirror ? -1 : 1;
    return (p) => {
      const x = m * p[0], y = p[1];
      return [c * x - s * y + view.tx, s * x + c * y + view.ty];
    };
  }

  function invViewMap(view) {
    const r = (view.rot || 0) * Math.PI / 180, c = Math.cos(r), s = Math.sin(r);
    const m = view.mirror ? -1 : 1;
    return (q) => {
      const x = q[0] - view.tx, y = q[1] - view.ty;
      return [m * (c * x + s * y), -s * x + c * y];
    };
  }

  // Default calibration: an axis-aligned scale of pxPerCm with the table origin at (ox, oy) px.
  function scaleOnly(pxPerCm, ox, oy) {
    return [pxPerCm, 0, ox, 0, pxPerCm, oy, 0, 0, 1];
  }

  const api = { solve, homography, apply, invert, localScale, viewMap, invViewMap, scaleOnly };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.DressGeom = api;
})(typeof window !== "undefined" ? window : globalThis);
