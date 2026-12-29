"""Technical flats, second pass.

Draft 1 flats were coloured blocks with balloon sleeves. These flats are built from the
size-110 pattern pieces themselves (bodice, gorset panels, huipil, skirt lengths), so the
proportions are the garment's own, and are drawn the way a technical designer draws them:

* outline 1.2 mm, seams 0.6 mm, topstitching dashed, gathers as short strokes, folds as
  tapered lines; buttons, hooks, sawtooth ribbon, lace and scallops drawn as they look;
* embroidery drawn in true position and size from dressgen.placement, using the motif
  vector shapes (colour flat) or their outline (line flat);
* numbered callouts; the booklet prints the callout list next to the drawing.

Units: cm, x from centre front (CF) to the right, y down from the neck-point level.
Two versions per view: colour (<D>_flat_<view>.svg/png) and line (<D>_flat_<view>_line.svg/png).
"""
from __future__ import annotations

import math
import os
from typing import List, Tuple

import cairosvg
import numpy as np
from shapely.affinity import scale as sscale, translate as stranslate, rotate as srotate
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union

from . import charts as C
from . import compositions as K
from . import designs as DZ
from . import embroidery as E
from .blocks import skirt_length
from .placement import placements, _motif_shape
from .sizes import SIZES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK = "#1f1b19"
PAL = {k: v[0] for k, v in DZ.PALETTE.items()}
W_OUT, W_SEAM, W_TOP, W_FOLD = 0.13, 0.065, 0.05, 0.045


def _d(pts, close=True):
    return "M " + " L ".join(f"{x:.3f},{y:.3f}" for x, y in pts) + (" Z" if close else "")


def _gd(g):
    out = []
    for p in getattr(g, "geoms", [g]):
        if p.geom_type == "Polygon" and not p.is_empty:
            out.append(_d(p.exterior.coords) + "".join(" " + _d(i.coords) for i in p.interiors))
    return " ".join(out)


def _mirror(pts):
    return [(-x, y) for x, y in pts]


def _bez(p0, p1, p2, p3, n=24):
    t = np.linspace(0, 1, n)[:, None]
    P = [np.asarray(p, float) for p in (p0, p1, p2, p3)]
    r = (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t ** 2 * P[2] + t ** 3 * P[3]
    return [tuple(map(float, q)) for q in r]


class Flat:
    def __init__(self, did, view, colour=True):
        self.did, self.view, self.colour = did, view, colour
        self.sz = SIZES["110"]
        self.pieces = {p.code: p for p in DZ.pieces(did, self.sz)}
        self.pls = placements(did, "110", list(self.pieces.values()))
        self.layers: List[str] = []
        self.callouts: List[Tuple[Tuple[float, float], Tuple[float, float], str]] = []
        self.defs: List[str] = []
        self.L = skirt_length(self.sz)
        self.front = view == "front"

    # ---------------------------------------------------------------- drawing helpers
    def fill(self, name, default="#ffffff"):
        if not self.colour:
            return "#ffffff"
        return PAL.get(name, name if name.startswith("#") else default)

    def shape(self, g_or_pts, fill, stroke=INK, w=W_OUT, extra=""):
        d = _gd(g_or_pts) if not isinstance(g_or_pts, list) else _d(g_or_pts)
        self.layers.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{w}" stroke-linejoin="round" fill-rule="evenodd" {extra}/>')

    def line(self, pts, w=W_SEAM, dash=None, col=INK, cap="round"):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        self.layers.append(f'<path d="{_d(pts, False)}" fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="{cap}"{da}/>')

    def topstitch(self, pts, off=0.0):
        self.line(pts, W_TOP, "0.25,0.15")

    def gathers(self, pts, depth=0.9, every=0.45, side=1):
        ls = LineString(pts)
        n = int(ls.length / every)
        for i in range(1, n):
            p = ls.interpolate(i * every)
            q = ls.interpolate(min(ls.length, i * every + 0.05))
            dx, dy = q.x - p.x, q.y - p.y
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L * side, dx / L * side
            dd = depth * (0.6 + 0.4 * ((i * 7) % 5) / 4)
            self.line([(p.x, p.y), (p.x + nx * dd * 0.5 + dx * 0.2, p.y + ny * dd * 0.5), (p.x + nx * dd, p.y + ny * dd)], W_FOLD)

    def fold(self, p0, p1, w0=W_FOLD * 1.6):
        """Tapered fold line from p0 (thick) to p1 (thin)."""
        dx, dy = p1[0] - p0[0], p1[1] - p0[1]
        L = math.hypot(dx, dy) or 1
        nx, ny = -dy / L, dx / L
        pts = [(p0[0] + nx * w0, p0[1] + ny * w0), (p1[0], p1[1]), (p0[0] - nx * w0, p0[1] - ny * w0)]
        self.layers.append(f'<path d="{_d(pts)}" fill="{INK}" fill-opacity="0.55" stroke="none"/>')

    def callout(self, at, label_pos, n):
        self.callouts.append((at, label_pos, str(n)))

    def motif(self, m: E.Motif, tf, clip=None):
        """Draw a motif (mm) with transform tf(x_mm, y_mm) -> (x_cm, y_cm)."""
        out = []
        for e in m.elements:
            pts = [tf(x, y) for x, y in e.pts]
            col = E.T(e.thread)
            if e.kind == "fill":
                if self.colour:
                    out.append(f'<path d="{_d(pts)}" fill="{col}" stroke="{_shade(col, -0.3)}" stroke-width="0.012"/>')
                else:
                    out.append(f'<path d="{_d(pts)}" fill="#ffffff" stroke="{INK}" stroke-width="0.02"/>')
            elif e.kind == "line":
                out.append(f'<path d="{_d(pts, False)}" fill="none" stroke="{col if self.colour else INK}" stroke-width="{max(e.width * 0.1, 0.03):.3f}" stroke-linecap="round"/>')
            elif e.kind == "knot":
                for x, y in pts:
                    out.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="0.07" fill="{col if self.colour else INK}"/>')
        cp = f' clip-path="url(#{clip})"' if clip else ""
        self.layers.append(f'<g{cp}>{"".join(out)}</g>')

    def place_motif(self, key, motif, mirror_both=True, back=False):
        for pl in self.pls:
            if pl.key != key:
                continue
            shp = _motif_shape(motif)
            sx0, sy0, sx1, sy1 = shp.bounds
            gx0, gy0, gx1, gy1 = pl.geom.bounds
            s = pl.scale
            def tf_factory(flip, dy=0.0, ox=None):
                def tf(x, y):
                    X = ((x / 10.0) - (sx0 + sx1) / 2) * s
                    Y = ((y / 10.0) - sy0) * s
                    cx = ox if ox is not None else (gx0 + gx1) / 2
                    return ((-(cx + X)) if flip else (cx + X), gy0 + Y + dy)
                return tf
            return pl, tf_factory
        return None, None

    # ---------------------------------------------------------------- garments
    def bodice_outline(self, code, back=False, flare_to=None):
        p = self.pieces[code]
        if back:
            poly = Polygon(p.outline()).intersection(box(0, -50, 60, 80))
        else:
            poly = Polygon(p.outline())
        full = unary_union([poly, sscale(poly, -1, 1, origin=(0, 0))])
        return full.buffer(0.02).buffer(-0.02)

    def sleeve(self, side, kind):
        """Puff sleeve seen flat, hanging at ~25° from vertical; returns (poly, band_poly, cuff_y)."""
        f = self.pieces[f"{self.did}-A-1"]
        sp = f.edge("shoulder").pts[-1]
        ua = f.edge("armhole").pts[-1]
        band_piece = self.pieces[f"{self.did}-A-4"]
        bx0, by0, bx1, by1 = band_piece.bounds()
        band_len = bx1 - bx0 - 2.0
        band_w = (by1 - by0 - 2.0) / 2
        L = 0.28 * self.sz.arm if kind == "short" else 0.72 * self.sz.arm
        ang = math.radians(24 if kind == "short" else 14)
        d = np.array([math.sin(ang), math.cos(ang)])
        n = np.array([d[1], -d[0]])                  # outward normal (to the right)
        sp, ua = np.array(sp), np.array(ua)
        top = sp + np.array([0.6, 0.15])
        hw = band_len / 4                            # half of the flattened band
        end_c = (sp + ua) / 2 + d * (L + 1.0) + n * 0.8
        e_out = end_c + n * hw
        e_in = end_c - n * hw
        puff = 2.4 if kind == "short" else 2.0
        outer = _bez(tuple(top), tuple(top + n * (puff + 1.2) + d * 1.0), tuple(e_out + n * puff - d * (L * 0.45)), tuple(e_out), 30)
        inner = _bez(tuple(e_in), tuple(e_in - n * 0.8 - d * (L * 0.35)), tuple(ua + d * 1.5 - n * 0.2), tuple(ua), 24)
        body = outer + inner + [tuple(top)]
        band = [tuple(e_out), tuple(e_out + d * band_w), tuple(e_in + d * band_w), tuple(e_in)]
        pts = body
        if side < 0:
            pts = _mirror(pts)
            band = _mirror(band)
        return pts, band, (e_out, e_in, d, n, band_w), outer if side > 0 else _mirror(outer)

    def lace_edge(self, p0, p1, depth=1.6, scallop=0.9, fill="#ffffff"):
        """Lace frill hanging below the segment p0-p1 (scalloped, with holes)."""
        p0, p1 = np.array(p0), np.array(p1)
        v = p1 - p0
        L = np.linalg.norm(v)
        u = v / L
        nrm = np.array([-u[1], u[0]])
        if nrm[1] < 0:
            nrm = -nrm
        k = max(2, int(L / scallop))
        pts = [tuple(p0)]
        for i in range(k):
            a = p0 + u * (L * i / k)
            b = p0 + u * (L * (i + 1) / k)
            c = (a + b) / 2 + nrm * depth
            pts += _bez(tuple(a + nrm * (depth * 0.7)), tuple(a + nrm * (depth * 1.05)), tuple(b + nrm * (depth * 1.05)), tuple(b + nrm * (depth * 0.7)), 8)
        pts += [tuple(p1)]
        self.shape(pts, fill if self.colour else "#ffffff", w=W_SEAM)
        for i in range(k):
            c = p0 + u * (L * (i + 0.5) / k) + nrm * depth * 0.55
            self.layers.append(f'<circle cx="{c[0]:.3f}" cy="{c[1]:.3f}" r="{scallop * 0.16:.3f}" fill="none" stroke="{INK}" stroke-width="0.03"/>')

    def sawtooth(self, pts, w=1.2, col="teal", period=0.8):
        """Sawtooth (ząbki) ribbon along a polyline: a band of triangles."""
        ls = LineString(pts)
        n = max(2, int(ls.length / period))
        tri = []
        for i in range(n):
            a = ls.interpolate(i * ls.length / n)
            b = ls.interpolate((i + 0.5) * ls.length / n)
            c = ls.interpolate((i + 1) * ls.length / n)
            dx, dy = c.x - a.x, c.y - a.y
            L = math.hypot(dx, dy) or 1
            nx, ny = -dy / L * w / 2, dx / L * w / 2
            tri.append(f'<path d="{_d([(a.x - nx, a.y - ny), (b.x + nx, b.y + ny), (c.x - nx, c.y - ny)])}" fill="{self.fill(col)}" stroke="{INK}" stroke-width="0.03"/>')
        self.layers.append("".join(tri))

    def button(self, x, y, r=0.5, col="#f2ead8"):
        self.layers.append(f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r}" fill="{self.fill(col)}" stroke="{INK}" stroke-width="0.05"/>'
                           f'<circle cx="{x:.3f}" cy="{y:.3f}" r="{r * 0.55}" fill="none" stroke="{INK}" stroke-width="0.025"/>')

    # ---------------------------------------------------------------- skirt
    def skirt(self, top_y, kind, fill_name, hem_half, length, waist_half):
        hem_y = top_y + length
        if kind == "circle":
            wav = [(x, hem_y + 0.9 * math.sin(x * 0.55) + 0.02 * x * x * 0.0) for x in np.linspace(-hem_half, hem_half, 70)]
            outline = [(-waist_half, top_y), (waist_half, top_y)] + [(hem_half, hem_y)] + list(reversed(wav))[1:-1] + [(-hem_half, hem_y)]
            outline = [(-waist_half, top_y), (waist_half, top_y)] + _bez((waist_half, top_y), (waist_half + 4, top_y + length * 0.3), (hem_half - 2, hem_y - length * 0.4), (hem_half, hem_y), 20)[1:] + list(reversed(wav))[1:-1] + _bez((-hem_half, hem_y), (-hem_half + 2, hem_y - length * 0.4), (-waist_half - 4, top_y + length * 0.3), (-waist_half, top_y), 20)[1:]
        elif kind == "gathered":
            wav = [(x, hem_y + 0.35 * math.sin(x * 1.4)) for x in np.linspace(-hem_half, hem_half, 90)]
            outline = [(-waist_half, top_y), (waist_half, top_y)] + _bez((waist_half, top_y), (waist_half + 3.5, top_y + 2), (hem_half - 0.5, hem_y - length * 0.5), (hem_half, hem_y), 20)[1:] + list(reversed(wav))[1:-1] + _bez((-hem_half, hem_y), (-hem_half + 0.5, hem_y - length * 0.5), (-waist_half - 3.5, top_y + 2), (-waist_half, top_y), 20)[1:]
        else:  # gored
            wav = [(x, hem_y + 0.25 * math.sin(x * 0.9)) for x in np.linspace(-hem_half, hem_half, 60)]
            outline = [(-waist_half, top_y), (waist_half, top_y), (hem_half, hem_y)] + list(reversed(wav))[1:-1] + [(-hem_half, hem_y)]
        return Polygon(outline).buffer(0), hem_y

    def folds(self, top_y, hem_y, waist_half, hem_half, n, from_frac=0.25):
        for i in range(n):
            t = (i + 0.5) / n
            xw = -waist_half + 2 * waist_half * t
            xh = -hem_half + 2 * hem_half * t
            y0 = top_y + (hem_y - top_y) * from_frac * (0.6 + 0.8 * ((i * 3) % 4) / 3)
            x0 = xw + (xh - xw) * (y0 - top_y) / (hem_y - top_y)
            self.fold((xh, hem_y - 0.3), (x0, y0))

    # ---------------------------------------------------------------- per design
    def draw(self):
        did, front = self.did, self.front
        sz = self.sz
        L = self.L
        has_blouse = f"{did}-A-1" in self.pieces
        f1 = self.pieces.get(f"{did}-A-1")
        waist_y = 28.4
        wb_top, wb_h = waist_y - 1.2, 3.0
        sk_top = wb_top + wb_h
        sk_len = L - (sk_top - waist_y)
        waist_half = (sz.waist + 2.0) / 4 + 0.3
        kind = {"D1": "circle", "D2": "gathered", "D3": "gored", "D4": "circle"}[did]
        hem_half = {"circle": waist_half + L * 0.62, "gathered": waist_half + L * 0.33, "gored": waist_half + L * 0.27}[kind]
        if did == "D3":
            hol = round(L * 0.30, 1)
            sk_len_body = sk_len - hol
        # ---- petticoat lace (behind the skirt)
        skirt_poly, hem_y = self.skirt(sk_top, kind, None, hem_half, sk_len, waist_half)
        if did in ("D1", "D2", "D4"):
            self.lace_edge((-hem_half + 0.6, hem_y - 0.4), (hem_half - 0.6, hem_y - 0.4), depth=2.4, scallop=1.6)
            self.callout((hem_half * 0.7, hem_y + 1.8), (hem_half + 4, hem_y + 2.5), 9)
        # ---- sleeves (behind the bodice)
        if has_blouse:
            kind_s = "34" if did == "D2" else "short"
            for side in (1, -1):
                pts, band, (eo, ei, d, n, bw), outer = self.sleeve(side, kind_s)
                if side < 0:
                    eo, ei = np.array([-eo[0], eo[1]]), np.array([-ei[0], ei[1]])
                self.shape(pts, self.fill("ivory"))
                self.gathers(outer[2:12], depth=0.8, side=-1 if side > 0 else 1)
                lace_p0 = band[1]; lace_p1 = band[2]
                self.lace_edge(lace_p0, lace_p1, depth=1.4 if did != "D2" else 2.4, scallop=0.8)
                self.shape(band, self.fill("ivory"), w=W_SEAM)
                self.topstitch([band[0], band[3]])
                if did == "D1":
                    self._band_chart(band, "poblana_band")
                if side > 0:
                    self.callout(tuple(np.mean(np.array(pts), axis=0)), (pts[8][0] + 6, pts[8][1] - 2), 2)
                    self.callout(tuple(np.mean(np.array(band), axis=0)), (band[1][0] + 5, band[1][1] + 1), 3)
                if did == "D2" and front:
                    pass
            if did == "D2":
                self._sleeve_sprays()
        # ---- skirt
        if did == "D3":
            body_poly, body_hem = self.skirt(sk_top, "gored", None, waist_half + sk_len_body * 0.27, sk_len_body, waist_half)
            hol_half = waist_half + sk_len_body * 0.27 + 2.5
            hol_poly = Polygon([(-hol_half + 2.6, body_hem - 0.3), (hol_half - 2.6, body_hem - 0.3), (hol_half + 1.2, body_hem + hol),
                                (-hol_half - 1.2, body_hem + hol)])
            self.shape(hol_poly, "#fbfaf6")
            self._holan(hol_poly, body_hem, hol, hol_half)
            self.shape(body_poly, self.fill("garnet"))
            for i in (-2, -1, 0, 1, 2):
                if i == 0 and not front:
                    continue
                xw = i * waist_half / 3
                xh = i * (waist_half + sk_len_body * 0.27) / 3
                self.line([(xw, sk_top), (xh, body_hem)])
            self.gathers([(-hol_half + 2.6, body_hem + 0.2), (hol_half - 2.6, body_hem + 0.2)], depth=1.2, every=0.5)
            self._d3_skirt_band(body_poly, body_hem, sk_top, waist_half)
            self.callout((waist_half * 0.6, body_hem - 1.5), (hem_half + 4, body_hem - 4), 7)
            self.callout((hol_half * 0.6, body_hem + hol * 0.6), (hem_half + 4, body_hem + hol * 0.6), 8)
        else:
            fillk = {"D1": "cochineal", "D2": "emerald", "D4": "saffron"}[did]
            self.shape(skirt_poly, self.fill(fillk))
            if did == "D1":
                self._d1_skirt(skirt_poly, sk_top, hem_y, waist_half, hem_half)
            if did == "D2":
                self._d2_skirt(skirt_poly, sk_top, hem_y, waist_half, hem_half)
            if did == "D4":
                self._d4_flags(skirt_poly, sk_top, hem_y, waist_half, hem_half)
            self.shape(skirt_poly, "none")
            nf = {"circle": 9, "gathered": 14}[kind]
            self.folds(sk_top, hem_y, waist_half, hem_half, nf, 0.3 if kind == "circle" else 0.08)
            if kind == "gathered":
                self.gathers([(-waist_half, sk_top + 0.1), (waist_half, sk_top + 0.1)], depth=1.0, every=0.4)
            self.callout((hem_half * 0.4, (sk_top + hem_y) / 2), (hem_half + 4, (sk_top + hem_y) / 2), 6)
        # ---- waistband, bodice, gorset (layer order as worn)
        if did == "D3":
            self._waistband(waist_half, wb_top, wb_h, hem_half)
        if did == "D3":
            self._huipil()
        else:
            code = f"{did}-A-1" if front else f"{did}-A-2"
            bl = self.bodice_outline(code, back=not front)
            bl = bl.intersection(box(-60, -10, 60, waist_y + 0.8))
            self.shape(bl, self.fill("ivory"))
            neck_pts = (f1.edge("neck").pts if front else self.pieces[f"{did}-A-2"].edge("neck").pts)
            neck_pts = [(x, y) for x, y in neck_pts if x >= 0]
            full_neck = _mirror(list(reversed(neck_pts))) + neck_pts
            self.line(full_neck, W_OUT * 0.9)
            off = [(x, y + 0.7) for x, y in full_neck]
            self.topstitch(off)
            self.callout(full_neck[len(full_neck) // 2 + 3], (8, -4), 1)
            if not front:
                cn = neck_pts[0][1]
                self.line([(0, cn), (0, waist_y + 0.8)], W_SEAM)
                self.topstitch([(-0.9, cn + 0.3), (-0.9, waist_y + 0.8)])
                for i in range(4):
                    self.button(0.0, cn + 1.5 + i * (waist_y - cn - 2.0) / 3, 0.42)
            if did == "D1" and front:
                self._band_on("D1-A-1", "poblana_band")
        if did != "D3":
            self._waistband(waist_half, wb_top, wb_h, hem_half)
        if did in ("D2", "D4"):
            self._gorset()
        if did == "D4":
            self._collar()
        if did == "D1":
            self._rebozo(waist_half, wb_top, wb_h)

    def _waistband(self, waist_half, wb_top, wb_h, hem_half):
        did, front = self.did, self.front
        wb = box(-waist_half, wb_top, waist_half, wb_top + wb_h)
        wbcol = {"D1": "cochineal", "D2": "black", "D3": "garnet", "D4": "saffron"}[did]
        if did not in ("D2", "D4") or True:
            self.shape(wb, self.fill(wbcol), w=W_SEAM)
            self.topstitch([(-waist_half, wb_top + 0.3), (waist_half, wb_top + 0.3)])
            self.topstitch([(-waist_half, wb_top + wb_h - 0.3), (waist_half, wb_top + wb_h - 0.3)])
            if not front:
                self.button(-0.8, wb_top + wb_h / 2, 0.6, "#f2ead8")
                self.line([(0, wb_top), (0, wb_top + wb_h + 12)], W_SEAM)
            self.callout((waist_half * 0.7, wb_top + 1.5), (hem_half + 4, wb_top + 1.0), 5)

    # ---------------------------------------------------------------- details
    def _band_chart(self, poly_pts, key):
        """Counted band drawn cell by cell inside a quadrilateral (sleeve band)."""
        ch = C.poblana_band(4)
        grid = ch["grid"]
        a, b, c, d = [np.array(p) for p in poly_pts]
        rows, cols = len(grid), len(grid[0])
        out = []
        for r in range(rows):
            for cc in range(cols):
                ch_ = grid[r][cc]
                if ch_ not in ch["key"]:
                    continue
                u0, u1 = cc / cols, (cc + 1) / cols
                v0, v1 = 0.12 + 0.76 * r / rows, 0.12 + 0.76 * (r + 1) / rows
                def P(u, v):
                    top = a + (d - a) * u
                    bot = b + (c - b) * u
                    return tuple(top + (bot - top) * v)
                col = E.T(ch["key"][ch_][0]) if self.colour else "#bbbbbb"
                out.append(f'<path d="{_d([P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1)])}" fill="{col}"/>')
        self.layers.append("<g>" + "".join(out) + "</g>")

    def _band_on(self, code, key):
        for pl in self.pls:
            if pl.piece == code and pl.key == key:
                x0, y0, x1, y1 = pl.geom.bounds
                ch = C.poblana_band(16)
                grid = ch["grid"]
                cell = (y1 - y0) / len(grid)
                ncol = int(2 * x1 / cell)
                out = []
                for r, line in enumerate(grid):
                    for cc in range(ncol):
                        k = line[cc % len(line)]
                        if k not in ch["key"]:
                            continue
                        col = E.T(ch["key"][k][0]) if self.colour else "#9a9a9a"
                        out.append(f'<rect x="{-x1 + cc * cell:.3f}" y="{y0 + r * cell:.3f}" width="{cell:.3f}" height="{cell:.3f}" fill="{col}"/>')
                self.layers.append("<g>" + "".join(out) + "</g>")
                self.callout((x1 * 0.5, (y0 + y1) / 2), (-x1 - 7, y0 - 3), 4)

    def _sleeve_sprays(self):
        m = K.d2_sleeve_spray()
        for side in (1, -1):
            pts, band, (eo, ei, d, n, bw), outer = self.sleeve(side, "34")
            poly = Polygon(pts)
            c = poly.centroid
            s = 0.75
            def tf(x, y, side=side, c=c):
                return (c.x + side * x * 0.1 * s - side * 0.4, c.y - 3.0 + y * 0.1 * s)
            if self.front or True:
                self.motif(m, tf)
        self.callout((Polygon(self.sleeve(1, "34")[0]).centroid.x, Polygon(self.sleeve(1, "34")[0]).centroid.y - 3), (30, 6), 4)

    def _gorset(self):
        did = self.did
        cf, sf = (f"{did}-G-1", f"{did}-G-2") if self.front else (f"{did}-G-3", f"{did}-G-4")
        a = Polygon(self.pieces[cf].outline())
        b = Polygon(self.pieces[sf].outline())
        if not self.front:
            a = a.intersection(box(0, -50, 60, 80))
        g = unary_union([a, b, sscale(a, -1, 1, origin=(0, 0)), sscale(b, -1, 1, origin=(0, 0))]).buffer(0.03).buffer(-0.03)
        col = "black" if did == "D2" else "cobalt"
        self.shape(g, self.fill(col))
        # velvet sheen
        if self.colour:
            self.layers.append(f'<path d="{_gd(g)}" fill="url(#velvet)" stroke="none"/>')
        pr = self.pieces[cf].edge("princess").pts
        for sgn in (1, -1):
            self.line([(sgn * x, y) for x, y in pr], W_SEAM, col="#888888" if did == "D2" and self.colour else INK)
        # edge topstitch
        self.layers.append(f'<path d="{_gd(g.buffer(-0.35))}" fill="none" stroke="{"#777" if did == "D2" and self.colour else INK}" stroke-width="{W_TOP}" stroke-dasharray="0.25,0.15"/>')
        if self.front:
            cn = self.pieces[cf].edge("cf").pts[-1][1]
            yw = self.pieces[cf].edge("cf").pts[0][1]
            self.line([(0, cn), (0, yw)], W_SEAM, col="#999" if did == "D2" and self.colour else INK)
            if did == "D4":
                for sgn in (1, -1):
                    self.sawtooth([(sgn * 1.5, cn + 0.3), (sgn * 1.5, yw - 0.2)], w=1.1, col="teal", period=0.75)
                ys = [cn + 1.2 + i * (yw - cn - 2.2) / 4 for i in range(5)]
                for sgn in (1, -1):
                    for y in ys:
                        self.button(sgn * 2.75, y, 0.48, "#c8186f")
                zz = []
                for i, y in enumerate(ys):
                    zz.append((2.75 if i % 2 == 0 else -2.75, y))
                    zz.append((-2.75 if i % 2 == 0 else 2.75, y))
                self.layers.append(f'<path d="{_d(zz, False)}" fill="none" stroke="{self.fill("rosa") if self.colour else INK}" stroke-width="0.16" stroke-linejoin="round"/>')
                self.callout((2.75, ys[2]), (-14, ys[2] - 4), 11)
            # embroidery
            key = "d2_gorset_spray" if did == "D2" else "d4_gorset_spray"
            m = getattr(K, key)()
            for pl in self.pls:
                if pl.key == key:
                    shp = _motif_shape(m)
                    sx0, sy0, sx1, sy1 = shp.bounds
                    gx0, gy0, gx1, gy1 = pl.geom.bounds
                    cxp = (gx0 + gx1) / 2
                    if did == "D4":
                        # side-front piece coordinates are body coordinates too
                        pass
                    for side in (1, -1):
                        def tf(x, y, side=side):
                            X = ((x / 10.0) - (sx0 + sx1) / 2) * pl.scale
                            Y = ((y / 10.0) - sy0) * pl.scale
                            return (side * (cxp + X), gy0 + Y)
                        self.motif(m, tf)
                    self.callout((cxp, (gy0 + gy1) / 2), (cxp + 18, gy0 - 2), 10)
        if did == "D4":
            # folded tabs (prairie points) below the waist edge
            yw = self.pieces[cf].edge("waist").pts[0][1]
            half = max(x for x, y in g.exterior.coords) if g.geom_type == "Polygon" else 16
            w = 5.0 if self.sz.height < 140 else 6.0
            step = w / 2
            xs = np.arange(-half + w / 2, half - w / 2 + 0.01, step)
            tabs = []
            for i, x in enumerate(xs):
                tri = [(x - w / 2, yw - 0.3), (x + w / 2, yw - 0.3), (x, yw + w / 2 - 0.3)]
                tabs.append((i, tri))
            for i, tri in sorted(tabs, key=lambda t: t[0] % 2):
                self.shape(tri, self.fill("cobalt"), w=W_SEAM)
                self.layers.append(f'<path d="{_d([tri[0], tri[2], tri[1]], False)}" fill="none" stroke="{self.fill("rosa") if self.colour else INK}" stroke-width="0.22" stroke-linejoin="round"/>')
            self.callout((half * 0.5, yw + 1.5), (half + 10, yw + 2), 12)
        self.callout((-8, 20), (-24, 16), 10 if did == "D2" and not self.front else 0) if False else None

    def _collar(self):
        p = self.pieces[f"{self.did}-A-1"]
        neck = p.edge("neck").pts            # CN -> NP
        depth = 5.0
        ls = LineString(neck)
        out = ls.offset_curve(-depth, join_style="round")
        cand = [ls.offset_curve(d, join_style="round") for d in (depth, -depth)]
        out = max(cand, key=lambda g: min(y for x, y in g.coords))
        oc = list(out.coords)
        if math.dist(oc[0], neck[0]) > math.dist(oc[-1], neck[0]):
            oc.reverse()
        # round the CF end
        k = 6
        start = _bez(neck[0], (neck[0][0] + 0.8, neck[0][1] + depth * 0.7), (oc[k][0] - 1.0, oc[k][1] + 0.6), oc[k], 14)
        half = list(neck) + list(reversed(oc[k + 1:])) + list(reversed(start))
        if not self.front:
            pb = self.pieces[f"{self.did}-A-2"].edge("neck").pts
            pb = [(x, y) for x, y in pb if x >= 0]
            ls = LineString(pb)
            cand = [ls.offset_curve(d, join_style="round") for d in (depth * 0.8, -depth * 0.8)]
            outb = max(cand, key=lambda g: max(y for x, y in g.coords))
            ob = list(outb.coords)
            if math.dist(ob[0], pb[0]) > math.dist(ob[-1], pb[0]):
                ob.reverse()
            half = list(pb) + list(reversed(ob)) + [(0.0, ob[0][1])]
        poly = unary_union([Polygon(half).buffer(0), sscale(Polygon(half).buffer(0), -1, 1, origin=(0, 0))])
        self.shape(poly, "#fbfaf4")
        # randa mesh look: small grid of squares and rosettes
        x0, y0, x1, y1 = poly.bounds
        cid = f"clip_collar_{self.view}"
        self.defs.append(f'<clipPath id="{cid}"><path d="{_gd(poly)}"/></clipPath>')
        cells = []
        step = 0.42
        for i, x in enumerate(np.arange(x0, x1, step)):
            for j, y in enumerate(np.arange(y0, y1, step)):
                if (i + j) % 4 == 0:
                    cells.append(f'<rect x="{x:.3f}" y="{y:.3f}" width="{step * 0.8:.3f}" height="{step * 0.8:.3f}" fill="#d8cdb6"/>')
                elif (i * 3 + j) % 7 == 0:
                    cells.append(f'<circle cx="{x + step / 2:.3f}" cy="{y + step / 2:.3f}" r="{step * 0.38:.3f}" fill="none" stroke="#bfb39b" stroke-width="0.03"/>')
        grid = "".join(f'<path d="M{x:.3f},{y0} L{x:.3f},{y1}" stroke="#d9d2c2" stroke-width="0.012"/>' for x in np.arange(x0, x1, step))
        grid += "".join(f'<path d="M{x0},{y:.3f} L{x1},{y:.3f}" stroke="#d9d2c2" stroke-width="0.012"/>' for y in np.arange(y0, y1, step))
        self.layers.append(f'<g clip-path="url(#{cid})">{grid}{"".join(cells)}</g>')
        self.shape(poly, "none")
        self.callout((3.5, neck[0][1] + 2.5), (-14, -4), 13)

    def _huipil(self):
        h = self.pieces[f"{self.did}-H-1"]
        Lf = max(y for e in h.edges for x, y in e.pts)
        hw = max(x for e in h.edges for x, y in e.pts)
        neck = [l for k, l in h.lines if k == "place"][0]
        ndf, nw, ndb = neck[0][1], neck[1][0], -neck[-1][1]
        shoulder_y = 1.2
        arm = self.sz.chest / 5.0 + 4.0
        top = shoulder_y
        nd = ndf if self.front else ndb
        outline = [(-hw, top), (-nw, top), (-nw, top + nd), (nw, top + nd), (nw, top), (hw, top), (hw + 0.4, top + arm), (hw, top + Lf), (-hw, top + Lf), (-hw - 0.4, top + arm)]
        poly = Polygon(outline)
        self.shape(poly, self.fill("garnet"))
        if self.colour:
            self.layers.append(f'<path d="{_gd(poly)}" fill="url(#velvet)" stroke="none"/>')
        # arm opening: show the drop shoulder fold line and the opening edge
        for s in (1, -1):
            self.line([(s * hw, top), (s * (hw + 0.4), top + arm)], W_OUT)
            self.line([(s * (hw - 0.1), top + arm), (s * (hw - 1.6), top + arm + 0.4)], W_SEAM)
        # sawtooth at neck and hem
        self.sawtooth([(-nw, top + 0.1), (-nw, top + nd), (nw, top + nd), (nw, top + 0.1)], w=0.9, col="emerald", period=0.7)
        self.sawtooth([(-hw, top + Lf), (hw, top + Lf)], w=0.9, col="emerald", period=0.7)
        # embroidery field (front and back)
        m = K.d3_huipil_field()
        shp = _motif_shape(m)
        sx0, sy0, sx1, sy1 = shp.bounds
        pl = [p for p in self.pls if p.key == "d3_huipil_field"][0]
        s = pl.scale
        y_top = top + nd + 1.5
        def tf(x, y):
            return (((x / 10.0) - (sx0 + sx1) / 2) * s, y_top + ((y / 10.0) - sy0) * s)
        self.motif(m, tf)
        self.callout((0, y_top + 6), (hw + 8, y_top + 2), 4)
        self.callout((-nw, top + nd * 0.6), (-hw - 8, top - 2), 1)
        self.callout((hw, top + arm - 1), (hw + 8, top + arm - 4), 2)
        self.callout((hw * 0.5, top + Lf), (hw + 8, top + Lf + 1), 3)

    def _d1_skirt(self, poly, top, hem, wh, hh):
        """Red top, green lower 45 %, curved ivory band over the join with the garland."""
        t = 0.55
        yj = top + (hem - top) * t
        xj = wh + (hh - wh) * t
        arc = [(x, yj + 1.6 * (1 - (x / (xj + 2)) ** 2) * 0) for x in np.linspace(-xj - 4, xj + 4, 40)]
        arc = [(x, yj - 2.0 * (1 - (x / (xj + 4)) ** 2)) for x in np.linspace(-xj - 4, xj + 4, 40)]
        lower = Polygon(arc + [(xj + 20, hem + 5), (-xj - 20, hem + 5)]).intersection(poly)
        self.shape(lower, self.fill("emerald"), w=0.0001)
        band_up = [(x, y - 2.5) for x, y in arc]
        band_dn = [(x, y + 2.5) for x, y in arc]
        band = Polygon(band_up + list(reversed(band_dn))).intersection(poly)
        self.shape(band, self.fill("ivory"), w=W_SEAM)
        for ln in (band_up, band_dn):
            seg = LineString(ln).intersection(poly.buffer(-0.05))
            for g in getattr(seg, "geoms", [seg]):
                if g.geom_type == "LineString" and not g.is_empty:
                    self.topstitch(list(g.coords))
        cid = f"clip_band_{self.view}"
        self.defs.append(f'<clipPath id="{cid}"><path d="{_gd(band)}"/></clipPath>')
        m = K.d1_skirt_band(int(2 * (xj + 4) * 10 / 1.0), period=120.0)
        x_start = -xj - 4
        def tf(x, y):
            X = x_start + x / 10.0
            fr = X / (xj + 4)
            Y = yj - 2.0 * (1 - fr * fr) + y / 10.0
            return (X, Y)
        self.motif(m, tf, clip=cid)
        self.callout((xj * 0.3, yj - 1.5), (hh + 4, yj - 6), 7)
        self.callout((xj * 0.6, (yj + hem) / 2 + 2), (hh + 4, (yj + hem) / 2), 8)

    def _d2_skirt(self, poly, top, hem, wh, hh):
        cid = f"clip_sk_{self.view}"
        self.defs.append(f'<clipPath id="{cid}"><path d="{_gd(poly)}"/></clipPath>')
        seq = DZ.D2_STRIPES
        rep = sum(w for _, w in seq) / 10.0               # cm
        waist_full = 2 * wh
        hem_full = 2 * hh
        k_w = waist_full / (2.2 * waist_full)            # gathered: stripes compress at the waist
        out = []
        x = -hh - rep
        while x < hh + rep:
            for name, wmm in seq:
                w = wmm / 10.0
                xh0, xh1 = x, x + w
                xw0 = xh0 * (wh / hh)
                xw1 = xh1 * (wh / hh)
                col = PAL.get(name, "#888") if self.colour else ("#ffffff" if name not in ("black",) else "#dddddd")
                out.append(f'<path d="{_d([(xw0, top), (xw1, top), (xh1, hem + 2), (xh0, hem + 2)])}" fill="{col}"/>')
                x += w
        self.layers.append(f'<g clip-path="url(#{cid})">{"".join(out)}</g>')
        # guarda pampa band near the hem
        ch = C.guarda_pampa(30)
        grid = ch["grid"]
        cell = 4.7 / len(grid) * (len(grid) * 0.1814 / 4.7)
        cell = 0.1814
        y1 = hem - 4.7
        y0 = y1 - len(grid) * cell
        cells = []
        ncol = int(2 * hh / cell) + 2
        for r, line in enumerate(grid):
            for cc in range(ncol):
                k = line[cc % len(line)]
                if k not in ch["key"]:
                    continue
                col = E.T(ch["key"][k][0]) if self.colour else {"d": "#555", "c": "#fff", "r": "#999"}.get(k, "#999")
                cells.append(f'<rect x="{-hh - 1 + cc * cell:.3f}" y="{y0 + r * cell:.3f}" width="{cell + 0.005:.3f}" height="{cell + 0.005:.3f}" fill="{col}"/>')
        self.layers.append(f'<g clip-path="url(#{cid})">{"".join(cells)}</g>')
        self.line([(-hh, y0), (hh, y0)], W_FOLD)
        self.line([(-hh, y1), (hh, y1)], W_FOLD)
        self.callout((hh * 0.3, (y0 + y1) / 2), (hh + 4, y0 - 2), 7)

    def _d3_skirt_band(self, poly, body_hem, top, wh):
        cid = f"clip_d3_{self.view}"
        self.defs.append(f'<clipPath id="{cid}"><path d="{_gd(poly)}"/></clipPath>')
        m = K.d3_skirt_band(800)
        b = m.bounds()
        bh = (b[3] - b[1]) / 10
        y_b = body_hem - 3.0 - bh
        x0 = -40
        def tf(x, y):
            return (x0 + (x - b[0]) / 10.0, y_b + (y - b[1]) / 10.0)
        self.motif(m, tf, clip=cid)

    def _holan(self, poly, top, depth, half):
        # pleat folds + eyelet scallops on the lower edge
        for x in np.linspace(-half + 1, half - 1, 26):
            self.fold((x * 1.04, top + depth - 0.4), (x, top + depth * 0.15))
        n = 26
        y = top + depth
        sc = []
        for i in range(n):
            a = -half - 1.2 + (2 * half + 2.4) * i / n
            b = -half - 1.2 + (2 * half + 2.4) * (i + 1) / n
            sc += _bez((a, y), (a, y + 0.9), (b, y + 0.9), (b, y), 8)
        self.shape(sc + [(half + 1.2, y - 0.2), (-half - 1.2, y - 0.2)], "#fbfaf6", w=W_SEAM)
        for i in range(n):
            a = -half - 1.2 + (2 * half + 2.4) * (i + 0.5) / n
            self.layers.append(f'<ellipse cx="{a:.3f}" cy="{y + 0.15:.3f}" rx="0.22" ry="0.16" fill="none" stroke="{INK}" stroke-width="0.03"/>')
            self.layers.append(f'<ellipse cx="{a:.3f}" cy="{y - 0.9:.3f}" rx="0.12" ry="0.3" fill="none" stroke="{INK}" stroke-width="0.025"/>')

    def _d4_flags(self, poly, top, hem, wh, hh):
        cid = f"clip_fl_{self.view}"
        self.defs.append(f'<clipPath id="{cid}"><path d="{_gd(poly)}"/></clipPath>')
        cols = ["emerald", "rosa", "cobalt", "#e3701f"]
        y_cord = hem - 6.0 - 7.0 - 0.5
        n = int((2 * hh - 4) / 8.5)
        x0 = -(n - 1) * 8.5 / 2
        out = [f'<path d="{_d([(-hh, y_cord), (hh, y_cord)], False)}" stroke="{"#5a3b22" if self.colour else INK}" stroke-width="0.12" fill="none"/>']
        g, outer = C.cutwork_flag()
        for i in range(n):
            x = x0 + i * 8.5
            col = PAL.get(cols[i % 4], cols[i % 4]) if self.colour else "#ffffff"
            fo = sstranslate(sscale(outer, 0.1, 0.1, origin=(0, 0)), x - 3.0, y_cord + 0.5)
            out.append(f'<path d="{_gd(fo)}" fill="{col}" stroke="{INK}" stroke-width="0.03"/>')
            cuts = sstranslate(sscale(outer.difference(g), 0.1, 0.1, origin=(0, 0)), x - 3.0, y_cord + 0.5)
            out.append(f'<path d="{_gd(cuts)}" fill="{PAL["saffron"] if self.colour else "#ffffff"}" stroke="{INK}" stroke-width="0.015"/>')
        self.layers.append(f'<g clip-path="url(#{cid})">{"".join(out)}</g>')
        self.callout((x0 + 8.5 * 2, y_cord + 3.5), (hh + 4, y_cord + 2), 7)

    def _rebozo(self, wh, wb_top, wb_h):
        stripes = ["celeste", "ivory"]
        h = 5.0
        y0 = wb_top - 1.0
        if self.front:
            band = [(-wh - 0.6, y0), (wh + 0.6, y0), (wh + 0.8, y0 + h), (-wh - 0.8, y0 + h)]
            self.shape(band, self.fill("celeste"))
            if self.colour:
                for i in range(1, 9):
                    yy = y0 + i * h / 9
                    self.line([(-wh - 0.7, yy), (wh + 0.7, yy)], 0.18, col=PAL["ivory"] if i % 2 else "#4d86c4")
            self.shape(band, "none")
            self.callout((wh * 0.6, y0 + h / 2), (wh + 18, y0 - 3), 6)
        else:
            knot = Point(0, y0 + h / 2).buffer(2.2).intersection(box(-3, y0 - 1, 3, y0 + h + 1))
            band = [(-wh - 0.6, y0), (wh + 0.6, y0), (wh + 0.8, y0 + h), (-wh - 0.8, y0 + h)]
            self.shape(band, self.fill("celeste"))
            for sgn in (1, -1):
                tail = [(sgn * 0.5, y0 + h / 2), (sgn * 3.8, y0 + h / 2 + 1), (sgn * 5.2, y0 + 19), (sgn * 1.2, y0 + 19.5)]
                self.shape(tail, self.fill("celeste"))
                for j in range(12):
                    xx = sgn * (1.3 + j * 0.33)
                    self.line([(xx, y0 + 19.3 + 0.04 * j * sgn), (xx + sgn * 0.1, y0 + 24)], 0.06)
            self.shape(knot, self.fill("celeste"))
            self.callout((3, y0 + 12), (wh + 18, y0 + 10), 6)

    # ---------------------------------------------------------------- output
    def svg(self) -> str:
        self.draw()
        x0, y0, x1, y1 = -53, -10, 53, 82
        if self.did == "D1":
            y1 = 84
        W, H = x1 - x0, y1 - y0
        defs = "".join(self.defs)
        defs += ('<linearGradient id="velvet" x1="0" y1="0" x2="1" y2="1">'
                 '<stop offset="0" stop-color="#ffffff" stop-opacity="0.16"/><stop offset="0.45" stop-color="#ffffff" stop-opacity="0.0"/>'
                 '<stop offset="1" stop-color="#000000" stop-opacity="0.18"/></linearGradient>')
        call = []
        # lay the labels out in two columns, outside the garment, spaced 3.4 cm
        items = [(at, n) for at, lp, n in self.callouts if n != "0"]
        placed = []
        for side in (1, -1):
            col = sorted([(at, n) for at, n in items if (at[0] >= 0) == (side > 0)], key=lambda t: t[0][1])
            last = -1e9
            for at, n in col:
                y = max(at[1], last + 3.4)
                last = y
                placed.append((at, (side * 49.0, y), n))
        for (at, lp, n) in placed:
            call.append(f'<path d="M{at[0]:.2f},{at[1]:.2f} L{lp[0]:.2f},{lp[1]:.2f}" stroke="#1d4e89" stroke-width="0.06"/>'
                        f'<circle cx="{at[0]:.2f}" cy="{at[1]:.2f}" r="0.18" fill="#1d4e89"/>'
                        f'<circle cx="{lp[0]:.2f}" cy="{lp[1]:.2f}" r="1.25" fill="#ffffff" stroke="#1d4e89" stroke-width="0.1"/>'
                        f'<text x="{lp[0]:.2f}" y="{lp[1] + 0.45:.2f}" font-family="DejaVu Sans" font-size="1.3" font-weight="bold" fill="#1d4e89" text-anchor="middle">{n}</text>')
        scale_bar = (f'<g transform="translate({x0 + 2},{y1 - 3})"><path d="M0,0 L10,0" stroke="{INK}" stroke-width="0.12"/>'
                     f'<path d="M0,-0.4 L0,0.4 M5,-0.3 L5,0.3 M10,-0.4 L10,0.4" stroke="{INK}" stroke-width="0.08"/>'
                     f'<text x="0" y="1.8" font-family="DejaVu Sans" font-size="1.1" fill="{INK}">0</text>'
                     f'<text x="10" y="1.8" font-family="DejaVu Sans" font-size="1.1" fill="{INK}" text-anchor="middle">10 cm</text></g>')
        title = (f'<text x="{x0 + 2}" y="{y0 + 2.5}" font-family="DejaVu Sans" font-size="1.6" font-weight="bold" fill="{INK}">'
                 f'{self.did} {DZ.DESIGNS[self.did]["title"]} — {"FRONT" if self.front else "BACK"}</text>'
                 f'<text x="{x0 + 2}" y="{y0 + 4.4}" font-family="DejaVu Sans" font-size="1.05" fill="#555">size 110, drawn from the pattern pieces; '
                 f'embroidery in true position and size</text>')
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W * 10:.0f}mm" height="{H * 10:.0f}mm" viewBox="{x0} {y0} {W} {H}">'
                f'<defs>{defs}</defs><rect x="{x0}" y="{y0}" width="{W}" height="{H}" fill="#ffffff"/>'
                f'{"".join(self.layers)}{"".join(call)}{scale_bar}{title}</svg>')


def _shade(hexcol, f):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f >= 0:
        r, g, b = (int(v + (255 - v) * f) for v in (r, g, b))
    else:
        r, g, b = (int(v * (1 + f)) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def sstranslate(g, dx, dy):
    return stranslate(g, dx, dy)


CALLOUTS = {
    "D1": {1: "Neckline: bias binding, finished 0.8 cm; no ties or cords", 2: "Puff sleeve: cap and hem gathered",
           3: "Sleeve band 3.2 cm with the counted bead band; randa or cotton lace 1.5 cm below",
           4: "Front yoke: counted bead band 2.5 cm high, 2.0 cm below the CF neck point",
           5: "Waistband 3 cm, button at centre back", 6: "Rebozo sash (front); knot and fringed tails at the back",
           7: "Curved ivory band 5 cm over the red/green join, garland of dahlia, ceibo and cempasúchil",
           8: "Full circle skirt: cochineal red 55 %, emerald 45 %", 9: "Petticoat lace shows 2 cm below the hem"},
    "D2": {1: "Neckline: bias binding, finished 0.8 cm", 2: "Three-quarter puff sleeve, gathered at cap and band",
           3: "Sleeve band 2 cm with 4 cm cotton lace frill", 4: "Łowicz sleeve spray (rose, ceibo, cornflowers), outer upper sleeve",
           5: "Black velvet waistband 3 cm", 6: "Wełniak: striped wool gathered 2.2 : 1",
           7: "Guarda pampa band 5 cm, lower edge 4.7 cm above the hem", 9: "Petticoat lace shows 2 cm below the hem",
           10: "Black velvet gorset, princess seams, hidden hooks at CF; mirrored Łowicz sprays on the fronts"},
    "D3": {1: "Square neck faced with the lining, green sawtooth ribbon", 2: "Drop shoulder, arm opening (no sleeve)",
           3: "Hem edged with green sawtooth ribbon", 4: "Chain-stitch flower field, front and back",
           5: "Velvet waistband 3 cm", 7: "Six-gore velvet enagua with a floral band 3 cm above the holán",
           8: "White batiste holán gathered 2.5 : 1 with eyelet scallops"},
    "D4": {1: "Neckline: bias binding under the collar", 2: "Puff sleeve, gathered", 3: "Sleeve band 2 cm with lace edge",
           5: "Saffron waistband 3 cm", 6: "Full circle skirt in saffron linen", 7: "Appliqué flags on a brown cord, 6 cm above the hem",
           9: "Petticoat lace shows 2 cm below the hem", 10: "Three-nation spray on each side-front panel",
           11: "Teal sawtooth ribbon, covered buttons and stitched-down rosa cord (decorative; closure = hidden hooks)",
           12: "Peplum of folded tabs bound in rosa", 13: "Flat collar in randa-style lace"},
}


def build(did):
    d = os.path.join(ROOT, "designs", DZ.DESIGNS[did]["slug"], "sketches")
    os.makedirs(d, exist_ok=True)
    out = {}
    for view in ("front", "back"):
        for colour in (True, False):
            f = Flat(did, view, colour)
            sv = f.svg()
            name = f"{did}_flat_{view}" + ("" if colour else "_line")
            open(os.path.join(d, name + ".svg"), "w").write(sv)
            cairosvg.svg2png(bytestring=sv.encode(), write_to=os.path.join(d, name + ".png"), output_width=1800)
            cairosvg.svg2pdf(bytestring=sv.encode(), write_to=os.path.join(d, name + ".pdf"))
            out[name] = sorted({int(n) for _, _, n in f.callouts if n != "0"})
    return out


if __name__ == "__main__":
    import sys
    for did in (sys.argv[1:] or list(DZ.DESIGNS)):
        print(did, build(did))
