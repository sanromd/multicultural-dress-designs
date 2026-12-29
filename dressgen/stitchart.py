"""Stitch-level embroidery art: renders a Motif as individual stitches on a fabric ground.

Draft 1 drew each colour area as a flat shape with a hatch overlay. This module draws
what a hand embroiderer would actually make, so the picture can be used to judge the
work and to brief the embroiderer:

* every colour area is stitched only where it shows (later elements cover earlier ones);
* satin areas: parallel stitches 0.35-0.4 mm apart across the shape, along the stitch
  direction; areas wider than 8 mm become two staggered rows (split satin), because a
  satin stitch longer than about 8-10 mm snags (recalled practice);
* ring-shaped areas of a flower (Łowicz shaded bands): stitches point to the flower
  centre (radial), as in Łowicz flat shaded work (recalled from museum pieces);
* long-and-short: staggered rows of 3-5 mm stitches;
* chain areas (Tehuana): rows of chain links that follow the outline inwards;
* stem lines: overlapping slanted stitches; chain lines: chain links; knots: French knots.

Thread is drawn with a shadow, a body colour with small random variation, and a narrow
highlight for the twist of the floss. Fabric grounds are procedural (linen weave,
velvet pile, cotton lawn). Units: mm; output resolution `ppmm` pixels per mm.
"""
from __future__ import annotations

import math
import random
from typing import List, Optional, Tuple

import cairocffi as cairo
import numpy as np
from shapely.geometry import LineString, MultiLineString, MultiPolygon, Point, Polygon
from shapely.ops import unary_union

from . import embroidery as E

Pt = Tuple[float, float]

FABRICS = {
    # name: (hex, kind)
    "ivory_linen": ("#efe6d2", "linen"),
    "ivory_lawn": ("#f3ecdc", "lawn"),
    "white_batiste": ("#f6f4ee", "lawn"),
    "black_velvet": ("#151414", "velvet"),
    "garnet_velvet": ("#5a1022", "velvet"),
    "cobalt_velvet": ("#22408f", "velvet"),
    "saffron_linen": ("#e9a23b", "linen"),
    "wool_brown": ("#3b2416", "wool"),
}


def _rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255.0 for i in (0, 2, 4))


def _mix(c, f):
    """f>0 lighten towards white, f<0 darken."""
    if f >= 0:
        return tuple(v + (1 - v) * f for v in c)
    return tuple(v * (1 + f) for v in c)


# ----------------------------------------------------------------------------- fabric
def fabric_texture(w_px: int, h_px: int, ppmm: float, fabric: str, seed=1) -> np.ndarray:
    """Return an HxWx4 uint8 BGRA (cairo ARGB32 little-endian) fabric image."""
    hexcol, kind = FABRICS[fabric]
    base = np.array(_rgb(hexcol))
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:h_px, 0:w_px].astype(np.float32)
    if kind in ("linen", "lawn"):
        pitch = (0.42 if kind == "linen" else 0.26) * ppmm      # thread spacing in px
        nx = int(w_px / pitch) + 3
        ny = int(h_px / pitch) + 3
        # each warp / weft thread has its own brightness; linen adds rare slubs
        sx = rng.normal(0, 1, nx)
        sy = rng.normal(0, 1, ny)
        if kind == "linen":
            sx += (rng.random(nx) < 0.04) * rng.normal(0, 2.5, nx)
            sy += (rng.random(ny) < 0.04) * rng.normal(0, 2.5, ny)
        ix = (xx / pitch).astype(int)
        iy = (yy / pitch).astype(int)
        fx = xx / pitch - ix
        fy = yy / pitch - iy
        over = ((ix + iy) % 2).astype(np.float32)          # plain weave over/under
        # rounded thread profile: bright in the middle of each float, dark in the gaps
        prof = np.where(over > 0, np.sin(np.pi * fx), np.sin(np.pi * fy))
        lum = (0.018 * (sx[ix] * over + sy[iy] * (1 - over))
               + 0.05 * (prof - 0.64))
        amp = 1.0 if kind == "linen" else 0.55
        img = base[None, None, :] * (1 + amp * lum[..., None])
    elif kind == "velvet":
        # pile: smooth low-frequency shading + fine grain
        def smooth_noise(scale_px):
            gh, gw = int(h_px / scale_px) + 3, int(w_px / scale_px) + 3
            g = rng.normal(0, 1, (gh, gw))
            fy, fx = yy / scale_px, xx / scale_px
            y0, x0 = fy.astype(int), fx.astype(int)
            ty, tx = fy - y0, fx - x0
            ty, tx = ty * ty * (3 - 2 * ty), tx * tx * (3 - 2 * tx)
            a = g[y0, x0] * (1 - tx) + g[y0, x0 + 1] * tx
            b = g[y0 + 1, x0] * (1 - tx) + g[y0 + 1, x0 + 1] * tx
            return a * (1 - ty) + b * ty
        lum = 0.045 * smooth_noise(18 * ppmm) + 0.03 * smooth_noise(4 * ppmm) + 0.04 * rng.normal(0, 1, (h_px, w_px))
        sheen = 0.10 * (1 - yy / h_px)                   # soft light from above
        if hexcol == "#151414":
            img = np.clip(base[None, None, :] + 0.03 * lum[..., None] + 0.04 * sheen[..., None], 0, 1)
        else:
            img = base[None, None, :] * (1 + lum[..., None] + sheen[..., None])
    else:  # wool
        lum = 0.04 * rng.normal(0, 1, (h_px, w_px))
        img = base[None, None, :] * (1 + lum[..., None])
    img = np.clip(img, 0, 1)
    out = np.empty((h_px, w_px, 4), np.uint8)
    out[..., 0] = (img[..., 2] * 255).astype(np.uint8)
    out[..., 1] = (img[..., 1] * 255).astype(np.uint8)
    out[..., 2] = (img[..., 0] * 255).astype(np.uint8)
    out[..., 3] = 255
    return out


# ----------------------------------------------------------------------------- geometry
def _poly(pts) -> Polygon:
    p = Polygon(pts)
    if not p.is_valid:
        p = p.buffer(0)
    return p


def _parts(g):
    if g.is_empty:
        return []
    if isinstance(g, Polygon):
        return [g]
    if isinstance(g, MultiPolygon):
        return list(g.geoms)
    return [x for x in getattr(g, "geoms", []) if isinstance(x, Polygon)]


def _segments(g):
    if g.is_empty:
        return []
    if isinstance(g, LineString):
        return [list(g.coords)]
    if isinstance(g, MultiLineString):
        return [list(x.coords) for x in g.geoms]
    return [list(x.coords) for x in getattr(g, "geoms", []) if isinstance(x, LineString)]


def _principal_angle(poly: Polygon) -> float:
    a = np.array(poly.exterior.coords)
    a = a - a.mean(axis=0)
    if len(a) < 3:
        return 0.0
    w, v = np.linalg.eigh(np.cov(a.T))
    d = v[:, np.argmax(w)]
    return math.degrees(math.atan2(d[1], d[0]))


# ----------------------------------------------------------------------------- stitches
class Painter:
    def __init__(self, ctx, ppmm, seed=7):
        self.c = ctx
        self.k = ppmm
        self.rng = random.Random(seed)

    def thread(self, p, q, col, w=0.42, sheen=True):
        c, k, r = self.c, self.k, self.rng
        if math.hypot(q[0] - p[0], q[1] - p[1]) < 0.05:
            return
        body = _mix(col, r.uniform(-0.07, 0.05))
        c.set_line_cap(cairo.LINE_CAP_ROUND)
        # shadow on the fabric
        c.set_source_rgba(0, 0, 0, 0.22)
        c.set_line_width(w * 1.15 * k)
        c.move_to((p[0] + 0.07) * k, (p[1] + 0.09) * k)
        c.line_to((q[0] + 0.07) * k, (q[1] + 0.09) * k)
        c.stroke()
        # thread body
        c.set_source_rgb(*_mix(body, -0.12))
        c.set_line_width(w * k)
        c.move_to(p[0] * k, p[1] * k)
        c.line_to(q[0] * k, q[1] * k)
        c.stroke()
        c.set_source_rgb(*body)
        c.set_line_width(w * 0.8 * k)
        c.move_to(p[0] * k, p[1] * k)
        c.line_to(q[0] * k, q[1] * k)
        c.stroke()
        if sheen:
            dx, dy = q[0] - p[0], q[1] - p[1]
            L = math.hypot(dx, dy)
            nx, ny = -dy / L, dx / L
            o = -0.1 * w
            a = 0.18
            c.set_source_rgba(*_mix(body, 0.45), 0.55)
            c.set_line_width(w * 0.26 * k)
            c.move_to((p[0] + dx * a + nx * o) * k, (p[1] + dy * a + ny * o) * k)
            c.line_to((q[0] - dx * a + nx * o) * k, (q[1] - dy * a + ny * o) * k)
            c.stroke()

    def chain_link(self, p, q, col, w=1.0):
        """One chain-stitch loop from p to q (teardrop), width w (mm)."""
        c, k = self.c, self.k
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy)
        if L < 0.1:
            return
        nx, ny = -dy / L * w / 2, dx / L * w / 2
        body = _mix(col, self.rng.uniform(-0.06, 0.05))
        e = 0.28   # the loop runs past q into the next link (overlap)
        def path():
            # teardrop: narrow where the thread comes up at p, round loop end past q
            c.move_to(p[0] * k, p[1] * k)
            c.curve_to((p[0] + nx * 0.55 + dx * 0.25) * k, (p[1] + ny * 0.55 + dy * 0.25) * k,
                       (q[0] + nx * 1.15 + dx * e) * k, (q[1] + ny * 1.15 + dy * e) * k,
                       (q[0] + dx * (e + 0.12)) * k, (q[1] + dy * (e + 0.12)) * k)
            c.curve_to((q[0] - nx * 1.15 + dx * e) * k, (q[1] - ny * 1.15 + dy * e) * k,
                       (p[0] - nx * 0.55 + dx * 0.25) * k, (p[1] - ny * 0.55 + dy * 0.25) * k,
                       p[0] * k, p[1] * k)
        c.set_line_join(cairo.LINE_JOIN_ROUND)
        # shadow, filled loop, thin dark rim, dark eye of the loop, highlight
        c.save(); c.translate(0.06 * k, 0.08 * k); path(); c.set_source_rgba(0, 0, 0, 0.28); c.fill(); c.restore()
        path(); c.set_source_rgb(*body); c.fill_preserve()
        c.set_source_rgba(*_mix(body, -0.35), 0.9); c.set_line_width(0.07 * k); c.stroke()
        mx, my = p[0] + dx * 0.62, p[1] + dy * 0.62
        c.save(); c.translate(mx * k, my * k); c.rotate(math.atan2(dy, dx)); c.scale(L * 0.2 * k, w * 0.12 * k)
        c.arc(0, 0, 1, 0, 2 * math.pi); c.restore()
        c.set_source_rgba(*_mix(body, -0.45), 0.85); c.fill()
        c.set_source_rgba(*_mix(body, 0.5), 0.55)
        c.set_line_width(0.07 * k)
        c.move_to((p[0] + nx * 0.55 + dx * 0.25) * k, (p[1] + ny * 0.55 + dy * 0.25) * k)
        c.line_to((p[0] + nx * 0.5 + dx * 0.8) * k, (p[1] + ny * 0.5 + dy * 0.8) * k)
        c.stroke()

    def knot(self, p, col, r=0.75):
        c, k = self.c, self.k
        c.set_source_rgba(0, 0, 0, 0.35)
        c.arc((p[0] + 0.1) * k, (p[1] + 0.12) * k, r * 1.05 * k, 0, 2 * math.pi); c.fill()
        c.set_source_rgb(*_mix(col, -0.15))
        c.arc(p[0] * k, p[1] * k, r * k, 0, 2 * math.pi); c.fill()
        for i in range(3):
            a = i * 2.1 + self.rng.uniform(0, 0.5)
            c.set_source_rgba(*_mix(col, 0.35), 0.8)
            c.set_line_width(0.14 * k)
            c.arc(p[0] * k, p[1] * k, r * 0.62 * k, a, a + 1.3); c.stroke()


def _wrap_path(path, length):
    """Points every `length` mm along a polyline."""
    ls = LineString(path)
    n = max(2, int(ls.length / length) + 1)
    return [ls.interpolate(i * ls.length / (n - 1)).coords[0] for i in range(n)]


def satin_area(P: Painter, poly: Polygon, col, angle_deg: float, spacing=0.38, max_len=8.0):
    """Parallel satin stitches across `poly` along `angle_deg`."""
    a = math.radians(angle_deg)
    d = (math.cos(a), math.sin(a))          # stitch direction
    n = (-d[1], d[0])                       # spacing direction
    cx, cy = poly.centroid.coords[0]
    R = max(poly.bounds[2] - poly.bounds[0], poly.bounds[3] - poly.bounds[1])
    m = int(R / spacing) + 2
    shrunk = poly.buffer(-0.08)
    for i in range(-m, m + 1):
        o = i * spacing + P.rng.uniform(-0.04, 0.04)
        p0 = (cx + n[0] * o - d[0] * R, cy + n[1] * o - d[1] * R)
        p1 = (cx + n[0] * o + d[0] * R, cy + n[1] * o + d[1] * R)
        for seg in _segments(LineString([p0, p1]).intersection(shrunk)):
            s, e = seg[0], seg[-1]
            L = math.hypot(e[0] - s[0], e[1] - s[1])
            if L <= max_len:
                P.thread(s, e, col)
            else:  # split satin: staggered rows
                k = math.ceil(L / max_len)
                off = (0.5 if i % 2 else 0.0) / k
                cuts = sorted({0.0, 1.0} | {min(max((j + off) / k, 0.0), 1.0) for j in range(1, k)})
                for t0, t1 in zip(cuts[:-1], cuts[1:]):
                    P.thread((s[0] + (e[0] - s[0]) * t0, s[1] + (e[1] - s[1]) * t0),
                             (s[0] + (e[0] - s[0]) * t1, s[1] + (e[1] - s[1]) * t1), col)


def radial_area(P: Painter, poly: Polygon, col, centre: Pt, spacing=0.4, max_len=7.0):
    """Stitches that point at `centre` (Łowicz shaded rings)."""
    R = max(math.hypot(x - centre[0], y - centre[1]) for x, y in poly.exterior.coords) + 0.5
    n = max(24, int(2 * math.pi * R / spacing))
    shrunk = poly.buffer(-0.08)
    for i in range(n):
        a = 2 * math.pi * (i + P.rng.uniform(-0.15, 0.15)) / n
        p1 = (centre[0] + math.cos(a) * R, centre[1] + math.sin(a) * R)
        for seg in _segments(LineString([centre, p1]).intersection(shrunk)):
            s, e = seg[0], seg[-1]
            L = math.hypot(e[0] - s[0], e[1] - s[1])
            if L < 0.25:
                continue
            if L <= max_len:
                P.thread(s, e, col)
            else:
                mid = 0.5 + (0.12 if i % 2 else -0.12)
                m = (s[0] + (e[0] - s[0]) * mid, s[1] + (e[1] - s[1]) * mid)
                P.thread(s, m, col); P.thread(m, e, col)


def longshort_area(P: Painter, poly: Polygon, col, angle_deg: float, spacing=0.42):
    """Long-and-short: staggered rows of 3-5 mm stitches."""
    a = math.radians(angle_deg)
    d = (math.cos(a), math.sin(a)); n = (-d[1], d[0])
    cx, cy = poly.centroid.coords[0]
    R = max(poly.bounds[2] - poly.bounds[0], poly.bounds[3] - poly.bounds[1])
    m = int(R / spacing) + 2
    shrunk = poly.buffer(-0.08)
    for i in range(-m, m + 1):
        o = i * spacing
        p0 = (cx + n[0] * o - d[0] * R, cy + n[1] * o - d[1] * R)
        p1 = (cx + n[0] * o + d[0] * R, cy + n[1] * o + d[1] * R)
        for seg in _segments(LineString([p0, p1]).intersection(shrunk)):
            s, e = seg[0], seg[-1]
            L = math.hypot(e[0] - s[0], e[1] - s[1])
            t = 0.0
            first = P.rng.uniform(1.5, 4.0) if i % 2 else P.rng.uniform(3.0, 5.0)
            step = first
            while t < L - 0.2:
                t1 = min(L, t + step)
                P.thread((s[0] + (e[0] - s[0]) * t / L, s[1] + (e[1] - s[1]) * t / L),
                         (s[0] + (e[0] - s[0]) * t1 / L, s[1] + (e[1] - s[1]) * t1 / L), col, w=0.38)
                t = t1
                step = P.rng.uniform(3.5, 5.0)


def chain_area(P: Painter, poly: Polygon, col, row=0.75, link=1.45):
    """Rows of chain stitch following the outline inwards (Tehuana cadenilla look)."""
    g = poly.buffer(-row * 0.5)
    rings = 0
    while not g.is_empty and rings < 60:
        for part in _parts(g):
            for ring in [part.exterior] + list(part.interiors):
                pts = _wrap_path(list(ring.coords), link)
                for p, q in reversed(list(zip(pts[:-1], pts[1:]))):
                    P.chain_link(p, q, col, w=row * 1.2)
        g = g.buffer(-row)
        rings += 1


def stem_line(P: Painter, path, col, width=0.9):
    pts = _wrap_path(path, 1.2)
    for i in range(len(pts) - 2):
        p, q = pts[i], pts[i + 2]
        dx, dy = q[0] - p[0], q[1] - p[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L * width * 0.35, dx / L * width * 0.35
        P.thread((p[0] - nx, p[1] - ny), (q[0] + nx, q[1] + ny), col, w=min(0.45, width * 0.5))


def chain_line(P: Painter, path, col, width=0.9):
    pts = _wrap_path(path, 1.6)
    for p, q in reversed(list(zip(pts[:-1], pts[1:]))):
        P.chain_link(p, q, col, w=max(width, 0.9))


# ----------------------------------------------------------------------------- motif
def _flower_centres(m: E.Motif):
    """Centres of round flowers: centroids of near-circular filled elements."""
    cs = []
    for e in m.elements:
        if e.kind != "fill" or len(e.pts) < 8:
            continue
        p = _poly(e.pts)
        if p.is_empty or p.area < 1.0:
            continue
        circ = 4 * math.pi * p.area / (p.length ** 2)
        if circ > 0.55:
            cs.append((p.centroid.coords[0], math.sqrt(p.area / math.pi)))
    return cs


def render_motif(m: E.Motif, fabric="ivory_linen", ppmm=12.0, pad=5.0, out_png=None, seed=3):
    """Render `m` as stitches on `fabric`. Returns the PNG path or the surface."""
    x0, y0, x1, y1 = m.bounds()
    x0 -= pad; y0 -= pad; x1 += pad; y1 += pad
    W, H = int((x1 - x0) * ppmm), int((y1 - y0) * ppmm)
    tex = fabric_texture(W, H, ppmm, fabric, seed)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    buf = surf.get_data()
    stride = surf.get_stride()
    arr = np.ndarray((H, stride // 4, 4), np.uint8, buf)
    arr[:, :W, :] = tex
    surf.mark_dirty()
    ctx = cairo.Context(surf)
    ctx.translate(-x0 * ppmm, -y0 * ppmm)
    P = Painter(ctx, ppmm, seed)
    centres = _flower_centres(m)
    # visible part of each fill = shape minus everything drawn after it
    fills = [(i, e) for i, e in enumerate(m.elements) if e.kind == "fill"]
    covered = None
    visible = {}
    for i, e in reversed(fills):
        p = _poly(e.pts)
        vis = p if covered is None else p.difference(covered)
        visible[i] = vis
        covered = p if covered is None else unary_union([covered, p])
    for i, e in enumerate(m.elements):
        col = _rgb(E.T(e.thread))
        if e.kind == "fill":
            full = _poly(e.pts)
            for part in _parts(visible[i]):
                if part.area < 0.15:
                    continue
                if e.stitch == "chain":
                    chain_area(P, part, col)
                    continue
                # ring of a round flower -> radial stitches towards that flower's centre
                ring_centre = None
                if e.angle is None:
                    for c, r in centres:
                        if full.contains(Point(c)) and not part.contains(Point(c)) and part.distance(Point(c)) < r:
                            ring_centre = c
                            break
                if ring_centre is not None:
                    radial_area(P, part, col, ring_centre)
                    continue
                ang = e.angle if e.angle is not None else _principal_angle(part)
                if e.stitch == "longshort":
                    longshort_area(P, part, col, ang)
                else:
                    satin_area(P, part, col, ang)
        elif e.kind == "line":
            if e.stitch == "chain":
                chain_line(P, e.pts, col, e.width)
            else:
                stem_line(P, e.pts, col, e.width)
        elif e.kind == "knot":
            for p in e.pts:
                P.knot(p, col)
    if out_png:
        surf.write_to_png(out_png)
        return out_png
    return surf


# ----------------------------------------------------------------------------- counted work
def render_chart(chart: dict, fabric="ivory_linen", cell_mm=1.8143, ppmm=12.0, pad=3.0, out_png=None, seed=5,
                 stitch="cross"):
    """Render a counted chart as stitched cross stitch (14-count = 1.81 mm per cell)."""
    grid = chart["grid"]
    key = chart["key"]
    rows, cols = len(grid), len(grid[0])
    W = int((cols * cell_mm + 2 * pad) * ppmm)
    H = int((rows * cell_mm + 2 * pad) * ppmm)
    tex = fabric_texture(W, H, ppmm, fabric, seed)
    surf = cairo.ImageSurface(cairo.FORMAT_ARGB32, W, H)
    arr = np.ndarray((H, surf.get_stride() // 4, 4), np.uint8, surf.get_data())
    arr[:, :W, :] = tex
    surf.mark_dirty()
    ctx = cairo.Context(surf)
    P = Painter(ctx, ppmm, seed)
    for r, line in enumerate(grid):
        for c, ch in enumerate(line):
            if ch not in key:
                continue
            col = _rgb(E.T(key[ch][0]))
            x = pad + c * cell_mm
            y = pad + r * cell_mm
            i = 0.18 * cell_mm
            if stitch == "cross":
                P.thread((x + i, y + cell_mm - i), (x + cell_mm - i, y + i), col, w=0.55)
                P.thread((x + i, y + i), (x + cell_mm - i, y + cell_mm - i), col, w=0.55)
            else:   # darned filet square
                for k in range(4):
                    yy = y + i + k * (cell_mm - 2 * i) / 3
                    P.thread((x + i, yy), (x + cell_mm - i, yy), col, w=0.4)
    if out_png:
        surf.write_to_png(out_png)
        return out_png
    return surf
