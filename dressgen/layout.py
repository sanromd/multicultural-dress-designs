"""Cutting-layout estimate (fabric length per fabric), shared by the build and the web app.

Pieces are turned so their grain runs along the selvedge, bias strips are turned 45°, cut-on-fold
pieces are opened out, and embroidered pieces get a 5 cm frame margin (they are embroidered on an
uncut rectangle). Shelf packing gives an upper-bound estimate (computed, not cut).
"""
from __future__ import annotations

import math
import re
from collections import defaultdict

from shapely.affinity import rotate as srot, scale as sscale, translate as stranslate
from shapely.geometry import Polygon
from shapely.ops import unary_union


def copies(cut: str) -> int:
    m = re.search(r"Cut (\d+)", cut)
    return int(m.group(1)) if m else 1


def lining_copies(cut: str) -> int:
    m = re.search(r"\+ (\d+) lining", cut)
    if m:
        return int(m.group(1))
    return 1 if "lining the same" in cut else 0


def unfold(p):
    poly = Polygon(p.cut_outline()).buffer(0)
    fold = [e for e in p.edges if e.fold]
    if fold and all(abs(x) < 1e-6 for x, _ in fold[0].pts):
        poly = unary_union([poly, sscale(poly, -1, 1, origin=(0, 0))])
    return poly


def on_grain(p, poly):
    """Rotate a piece so its grain line runs along the fabric length (selvedge = y axis)."""
    if p.grain:
        (x0, y0), (x1, y1) = p.grain
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        poly = srot(poly, 90.0 - ang, origin="centroid")
    if "bias" in p.cut.lower():
        poly = srot(poly, 45.0, origin="centroid")
    return poly


def lining_fabric(design_fabrics, shell: str) -> str:
    for fab, use in design_fabrics:
        if "lining" in use.lower() and any(w in use.lower() for w in ("gorset", "huipil")):
            if ("gorset" in use.lower() and "velvet" in shell) or "huipil" in use.lower():
                return fab.lower()
    return shell        # e.g. the collar: lined with its own fabric


def groups(pieces, embroidered_codes, waist, height, design_fabrics=()):
    """{fabric: [polygons]} for one design and size."""
    out = defaultdict(list)
    for p in pieces:
        poly = on_grain(p, unfold(p))
        if p.code in embroidered_codes:
            poly = poly.envelope.buffer(5.0, join_style=2)
        if p.code.endswith("-5") and "tab" in p.name.lower():
            n = int(round((waist + 2.5) / (2.5 if height < 140 else 3.0)))  # tabs overlap by half
            out[p.fabric] += [poly] * n
            continue
        out[p.fabric] += [poly] * copies(p.cut)
        nl = lining_copies(p.cut)
        if nl:
            lp = on_grain(p, unfold(p))
            out[lining_fabric(design_fabrics, p.fabric)] += [lp] * nl
    return out


def pack(polys, width):
    """Shelf pack along the fabric length. Returns (placed polygons, length cm)."""
    items = sorted(polys, key=lambda q: -(q.bounds[3] - q.bounds[1]))
    x = y = sh = 0.0
    placed = []
    for q in items:
        x0, y0, x1, y1 = q.bounds
        w, h = x1 - x0, y1 - y0
        if x + w > width - 1:
            x, y, sh = 0.0, y + sh + 1.0, 0.0
        placed.append(stranslate(q, x - x0 + 0.5, y - y0 + 0.5))
        x += w + 1.0
        sh = max(sh, h)
    return placed, y + sh + 1.0


def fabric_width(fab: str) -> float:
    return 150.0 if any(k in fab for k in ("linen", "wool")) else 140.0


def yardage(pieces, embroidered_codes, waist, height, design_fabrics=()):
    """{fabric: dict(width_cm, length_cm, buy_m, placed)}"""
    res = {}
    for fab, polys in groups(pieces, embroidered_codes, waist, height, design_fabrics).items():
        width = fabric_width(fab)
        placed, length = pack(polys, width)
        res[fab] = dict(width_cm=width, length_cm=round(length, 0),
                        buy_m=round(math.ceil((length * 1.10) / 10) / 10, 1), placed=placed)
    return res
