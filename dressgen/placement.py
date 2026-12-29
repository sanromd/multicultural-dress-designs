"""Embroidery placement on the pattern pieces.

Draft 1 gave motif sizes but no positions, and two motifs did not fit their piece
(the D3 huipil field was taller than the space between neck and hem). This module
places every motif on its piece for each size, checks that it fits inside the seam
line with a margin, and works out the enlargement for 122 and 152.

Coordinates: piece coordinates in cm (x right, y down, seam line = Piece edges).
Motifs are in mm and are converted here.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from shapely.affinity import rotate, scale, translate
from shapely.geometry import LineString, Polygon, box
from shapely.ops import unary_union

from . import charts as C
from . import compositions as K
from . import embroidery as E
from .geom import polylen

MARGIN = 1.2   # cm between motif and seam line (seam allowance is outside the seam line)


@dataclass
class Placement:
    did: str
    size: str
    piece: str            # piece code
    key: str              # embroidery asset key
    kind: str             # "motif", "band", "arc_band", "flags", "edge"
    geom: object          # shapely geometry in piece cm coordinates (outline of the work)
    scale: float = 1.0    # enlargement of the 1:1 (size 110) transfer
    mirror: bool = False
    repeat: str = ""
    anchor: str = ""      # how to measure the position, in words
    dims: List[Tuple[Tuple[float, float], Tuple[float, float], str]] = field(default_factory=list)
    fits: bool = True
    note: str = ""


def _motif_shape(m: E.Motif) -> Polygon:
    polys = []
    for e in m.elements:
        if e.kind == "fill" and len(e.pts) >= 3:
            p = Polygon(e.pts)
            polys.append(p if p.is_valid else p.buffer(0))
        elif e.kind == "line" and len(e.pts) >= 2:
            polys.append(LineString(e.pts).buffer(max(e.width, 0.8) / 2))
        elif e.kind == "knot":
            for x, y in e.pts:
                polys.append(LineString([(x, y), (x + 0.01, y)]).buffer(0.8))
    u = unary_union(polys).buffer(1.2).buffer(-1.0)
    return scale(u, 0.1, 0.1, origin=(0, 0))       # mm -> cm


def _place(shape: Polygon, top_centre: Tuple[float, float], s=1.0) -> Polygon:
    x0, y0, x1, y1 = shape.bounds
    g = scale(shape, s, s, origin=((x0 + x1) / 2, y0))
    return translate(g, top_centre[0] - (x0 + x1) / 2, top_centre[1] - y0)


def _seam_poly(piece) -> Polygon:
    p = Polygon(piece.outline())
    return p if p.is_valid else p.buffer(0)


def _fit_scale(shape, region: Polygon, top_centre, s_max: float) -> float:
    """Largest scale <= s_max at which the placed shape stays inside `region`."""
    lo, hi = 0.3, s_max
    if region.contains(_place(shape, top_centre, hi)):
        return hi
    for _ in range(30):
        mid = (lo + hi) / 2
        if region.contains(_place(shape, top_centre, mid)):
            lo = mid
        else:
            hi = mid
    return lo


def _x_at(piece, edge_name, y):
    """x of an edge at height y (first crossing)."""
    ls = LineString(piece.edge(edge_name).pts)
    hit = ls.intersection(LineString([(-500, y), (500, y)]))
    if hit.is_empty:
        return None
    xs = [hit.x] if hit.geom_type == "Point" else [g.x for g in hit.geoms]
    return min(xs)


def placements(did: str, size: str, pieces, sz=None) -> List[Placement]:
    """All placements for one design and size. `pieces` = DZ.pieces(did, sz).
    `sz` is needed for custom measurements; for 110/122/152 it is looked up by `size`."""
    from .sizes import SIZES
    sz = sz or SIZES[size]
    ratio = sz.chest / SIZES["110"].chest
    P = {p.code: p for p in pieces}
    out: List[Placement] = []

    def motif_on(code, key, motif, top_y, cx, s_want, anchor, mirror=False, inner=None, note="", tilt=0.0):
        piece = P[code]
        region = (inner if inner is not None else _seam_poly(piece)).buffer(-MARGIN)
        shp = _motif_shape(motif)
        if tilt:
            b = shp.bounds
            shp = rotate(shp, tilt, origin=((b[0] + b[2]) / 2, b[1]))
        s = _fit_scale(shp, region, (cx, top_y), s_want)
        g = _place(shp, (cx, top_y), s)
        x0, y0, x1, y1 = g.bounds
        pl = Placement(did, size, code, key, "motif", g, round(s, 2), mirror, anchor=anchor, fits=s >= 0.98 * min(s_want, 1.0),
                       note=note)
        return pl

    if did == "D1":
        # poblana band across the blouse front yoke, straight, 2 cm below the CF neck point
        f = P["D1-A-1"]
        cn_y = f.edge("cf").pts[-1][1]
        top = cn_y + 2.0
        x_arm = _x_at(f, "armhole", top + 1.25) or 12.0
        band_h = C.poblana_band(8)
        h = len(band_h["grid"]) * 2.54 / 14
        g = box(0.0, top, x_arm - 2.0, top + h)
        out.append(Placement(did, size, "D1-A-1", "poblana_band", "band", g, 1.0, True,
                             repeat=f"{2 * (x_arm - 2.0):.1f} cm across the front (fold to fold, mirrored); 2.2 cm per repeat",
                             anchor=f"top edge {top - cn_y:.1f} cm below the CF neck seam point; ends 2.0 cm before the armhole seams",
                             dims=[((0, cn_y), (0, top), f"{top - cn_y:.1f}"), ((x_arm - 2.0, top + h / 2), (x_arm, top + h / 2), "2.0")]))
        b = P["D1-A-4"]
        bx0, by0, bx1, by1 = b.bounds()
        bw = (by1 - by0 - 2.0) / 2.0
        g = box(bx0 + 1.0, by0 + 1.0 + (bw - h) / 2, bx1 - 1.0, by0 + 1.0 + (bw + h) / 2)
        out.append(Placement(did, size, "D1-A-4", "poblana_band", "band", g, 1.0, repeat="full band length, centred on the outer half",
                             anchor=f"centred on the outer half of the band ({bw:.1f} cm finished)"))
        # curved band over the skirt join: the garland follows the arc
        e = P["D1-E"]
        r0 = math.hypot(*e.edge("inner").pts[0])
        r1 = math.hypot(*e.edge("outer").pts[0])
        circ = 2 * math.pi * (r0 + r1) / 2
        from shapely.geometry import Point
        ring = Point(0, 0).buffer(r1 - 0.6, 256).difference(Point(0, 0).buffer(r0 + 0.6, 256)).intersection(box(0, 0, r1, r1))
        out.append(Placement(did, size, "D1-E", "d1_skirt_band", "arc_band", ring, 1.0,
                             repeat=f"garland repeat 12 cm along the curve; {circ / 4:.1f} cm per quarter ({circ / 4 / 12:.1f} repeats)",
                             anchor="centred between the two fold lines; follow the curve (use the curved transfer for this size)"))
    if did == "D2":
        s_ = P["D2-A-3"]
        top_cap = min(y for e in s_.edges for x, y in e.pts)
        out.append(motif_on("D2-A-3", "d2_sleeve_spray", K.d2_sleeve_spray(), top_cap + 4.0, 0.0, ratio,
                            "on the sleeve centre (grain) line; top 4.0 cm below the top of the cap", note="mirror for the second sleeve"))
        g1 = P["D2-G-1"]
        cn_y = g1.edge("cf").pts[-1][1]
        mid_y = cn_y + 8.0
        xp = _x_at(g1, "princess", mid_y) or 8.0
        out.append(motif_on("D2-G-1", "d2_gorset_spray", K.d2_gorset_spray(), cn_y + 2.0, xp / 2, ratio,
                            "centred between CF and the princess seam; top 2.0 cm below the CF neck point", mirror=True))
        sk = P["D2-B-1"]
        x0, y0, x1, y1 = sk.bounds()
        hem_y = y1 - 4.0          # finished hem line (4 cm hem allowance)
        bh = len(C.guarda_pampa(6)["grid"]) * 2.54 / 14
        g = box(x0 + 1.5, hem_y - 4.7 - bh, x1 - 1.5, hem_y - 4.7)
        out.append(Placement(did, size, "D2-B-1", "guarda_pampa", "band", g, 1.0,
                             repeat="full panel width; 3.6 cm per repeat; match the repeat across the side seams",
                             anchor=f"lower edge of the band 4.7 cm above the finished hem; band {bh:.1f} cm high"))
    if did == "D3":
        h = P["D3-H-1"]
        neck = [l for k, l in h.lines if k == "place"][0]
        ndf = neck[0][1]
        ndb = -neck[-1][1]
        Lf = max(y for e in h.edges for x, y in e.pts)
        region_f = box(0, ndf, 40, Lf)
        shp = _motif_shape(K.d3_huipil_field())
        # half field on the fold piece: use the full motif centred on x = 0, clipped by the fold
        reg = _seam_poly(h).union(scale(_seam_poly(h), -1, 1, origin=(0, 0))).buffer(-MARGIN).intersection(box(-60, ndf + 0.3, 60, Lf))
        s = _fit_scale(shp, reg, (0.0, ndf + 1.5), 1.3 * ratio)
        g = _place(shp, (0.0, ndf + 1.5), s).intersection(box(0, -100, 100, 100))
        out.append(Placement(did, size, "D3-H-1", "d3_huipil_field", "motif", g, round(s, 2), anchor=
                             f"front: centred on the CF fold, top 1.5 cm below the neck opening; the same field on the back, "
                             f"top 1.5 cm below the back neck opening", fits=True,
                             note="half of the field is on this half pattern; the transfer is the full field"))
        reg_b = _seam_poly(h).union(scale(_seam_poly(h), -1, 1, origin=(0, 0))).buffer(-MARGIN).intersection(box(-60, -Lf, 60, -ndb - 0.3))
        gb = rotate(_place(shp, (0.0, ndb + 1.5), s), 180, origin=(0, 0))
        fits_b = reg_b.contains(gb)
        gb = gb.intersection(box(0, -100, 100, 100))
        out.append(Placement(did, size, "D3-H-1", "d3_huipil_field", "motif", gb, round(s, 2), anchor="back field (rotated 180° on the pattern)",
                             fits=fits_b))
        b = P["D3-B-1"]
        bx0, by0, bx1, by1 = b.bounds()
        hem = max(y for x, y in b.edge("hem").pts)
        band = _motif_shape(K.d3_skirt_band())
        bh = band.bounds[3] - band.bounds[1]
        g = box(bx0, hem - 3.0 - bh, bx1, hem - 3.0)
        out.append(Placement(did, size, "D3-B-1", "d3_skirt_band", "band", g.intersection(_seam_poly(b)), 1.0,
                             repeat="worked across the joined gores as one continuous band; 34 cm per repeat",
                             anchor=f"lower edge 3.0 cm above the holán seam; band {bh:.1f} cm high"))
        r = P["D3-R"]
        rx0, ry0, rx1, ry1 = r.bounds()
        eh = _motif_shape(K.d3_holan_edge()).bounds
        g = box(rx0 + 1, ry1 - (eh[3] - eh[1]) - 0.2, rx1 - 1, ry1 - 0.2)
        out.append(Placement(did, size, "D3-R", "d3_holan_edge", "edge", g, 1.0, repeat="24 cm per repeat along the whole lower edge",
                             anchor="scallops on the lower edge (cut along the buttonhole-stitched scallops after stitching)"))
    if did == "D4":
        # The centre-front panel holds the Kraków trim (sawtooth ribbon, covered buttons,
        # couched cord: 3.2 cm from CF). At 110 only 2.7 cm remain before the princess
        # seam, so the three-nation spray goes on the side-front panel instead.
        g2 = P["D4-G-2"]
        sp2 = _seam_poly(g2)
        bx0, by0, bx1, by1 = sp2.bounds
        y_ua = g2.edge("side").pts[0][1]
        mid = (y_ua + by1) / 2
        xl = _x_at(g2, "princess", mid) or bx0
        xr = _x_at(g2, "side", mid) or bx1
        top = y_ua - 1.0
        out.append(motif_on("D4-G-2", "d4_gorset_spray", K.d4_gorset_spray(), top, (xl + xr) / 2, ratio,
                            f"side-front panel: centred between the princess and side seams, top 1.0 cm above the "
                            f"underarm point", mirror=True))
        q = P["D4-B-1"]
        R_out = max(math.hypot(x, y) for x, y in q.edge("hem").pts)
        r_flag_bottom = R_out - 6.0
        n_q = max(3, int((2 * math.pi * (r_flag_bottom - 3.5) / 4) // 8.5))
        polys = []
        for i in range(n_q):
            a = (i + 0.5) * (math.pi / 2) / n_q
            fl = box(-3.0, -7.0, 3.0, 0.0)
            fl = rotate(fl, math.degrees(a) - 90, origin=(0, 0))
            polys.append(translate(fl, r_flag_bottom * math.cos(a), r_flag_bottom * math.sin(a)))
        out.append(Placement(did, size, "D4-B-1", "cutwork_flags", "flags", unary_union(polys), 1.0,
                             repeat=f"{n_q} flags per quarter, {4 * n_q} in all; colours in order emerald, rosa, cobalt, orange",
                             anchor="lower point of each flag 6.0 cm above the finished hem; flags hang square to the hem; cord line 0.5 cm above the flag tops"))
    return out


def placement_svg(pl_list, piece, title="", scale_px=8.0) -> str:
    """Small diagram: seam line, cut line, placements and anchors (cm -> px)."""
    sp = _seam_poly(piece)
    cut = Polygon(piece.cut_outline())
    geoms = [cut] + [p.geom for p in pl_list]
    x0 = min(g.bounds[0] for g in geoms) - 2
    y0 = min(g.bounds[1] for g in geoms) - 2
    x1 = max(g.bounds[2] for g in geoms) + 2
    y1 = max(g.bounds[3] for g in geoms) + 4
    W, H = (x1 - x0) * scale_px, (y1 - y0) * scale_px

    def d(coords):
        return "M" + " L".join(f"{(x - x0) * scale_px:.1f},{(y - y0) * scale_px:.1f}" for x, y in coords) + " Z"

    def gpath(g, **kw):
        parts = getattr(g, "geoms", [g])
        out = []
        for p in parts:
            if p.geom_type != "Polygon":
                continue
            out.append(d(p.exterior.coords) + "".join(d(i.coords) for i in p.interiors))
        attrs = " ".join(f'{k.replace("_", "-")}="{v}"' for k, v in kw.items())
        return f'<path d="{" ".join(out)}" {attrs}/>'

    body = [f'<rect width="{W:.0f}" height="{H:.0f}" fill="#ffffff"/>',
            gpath(cut, fill="#f6f1e6", stroke="#3a3a3a", stroke_width="1.2"),
            gpath(sp, fill="none", stroke="#9a9a9a", stroke_width="0.8", stroke_dasharray="5,3")]
    for i, pl in enumerate(pl_list):
        col = "#b3182a" if pl.fits else "#e07b00"
        body.append(gpath(pl.geom, fill=col, fill_opacity="0.18", stroke=col, stroke_width="1.2", fill_rule="evenodd"))
        for (a, b, label) in pl.dims:
            ax, ay = (a[0] - x0) * scale_px, (a[1] - y0) * scale_px
            bx, by = (b[0] - x0) * scale_px, (b[1] - y0) * scale_px
            body.append(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" stroke="#1d4e89" stroke-width="1" marker-start="url(#ar)" marker-end="url(#ar)"/>')
            body.append(f'<text x="{(ax + bx) / 2 + 4:.1f}" y="{(ay + by) / 2 + 4:.1f}" font-family="DejaVu Sans" font-size="11" fill="#1d4e89">{label} cm</text>')
    body.append(f'<text x="6" y="{H - 8:.0f}" font-family="DejaVu Sans" font-size="11" fill="#333">{title}</text>')
    defs = ('<defs><marker id="ar" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="5" markerHeight="5" orient="auto-start-reverse">'
            '<path d="M0,0 L10,5 L0,10 z" fill="#1d4e89"/></marker></defs>')
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.0f}" height="{H:.0f}" viewBox="0 0 {W:.0f} {H:.0f}">{defs}{"".join(body)}</svg>'
