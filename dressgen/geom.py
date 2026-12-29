"""Geometry helpers and the Piece model for flat sewing patterns.

Units: centimetres. Coordinate system: x to the right, y downwards (same as SVG).
A Piece is a closed outline made of named Edges. Each Edge is a polyline (sampled
curves are fine) with its own seam allowance (sa). sa = 0 means "cut on fold" or
"no allowance" (for example a finished lace edge).
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List, Tuple, Optional

import numpy as np
from shapely.geometry import LineString, Polygon

Pt = Tuple[float, float]


# ----------------------------------------------------------------- curves
def bezier(p0, p1, p2, p3, n=24) -> List[Pt]:
    t = np.linspace(0.0, 1.0, n)[:, None]
    p0, p1, p2, p3 = (np.asarray(p, float) for p in (p0, p1, p2, p3))
    pts = ((1 - t) ** 3) * p0 + 3 * ((1 - t) ** 2) * t * p1 + 3 * (1 - t) * t * t * p2 + (t ** 3) * p3
    return [tuple(map(float, p)) for p in pts]


def quad(p0, p1, p2, n=20) -> List[Pt]:
    t = np.linspace(0.0, 1.0, n)[:, None]
    p0, p1, p2 = (np.asarray(p, float) for p in (p0, p1, p2))
    pts = ((1 - t) ** 2) * p0 + 2 * (1 - t) * t * p1 + (t ** 2) * p2
    return [tuple(map(float, p)) for p in pts]


def arc(cx, cy, r, a0, a1, n=48) -> List[Pt]:
    """Circular arc, angles in radians, measured from +x towards +y (screen clockwise)."""
    a = np.linspace(a0, a1, n)
    return [(float(cx + r * math.cos(t)), float(cy + r * math.sin(t))) for t in a]


def polylen(pts) -> float:
    p = np.asarray(pts, float)
    return float(np.sum(np.hypot(*np.diff(p, axis=0).T))) if len(p) > 1 else 0.0


def point_at(pts, dist) -> Tuple[Pt, Pt]:
    """Point at arc-length `dist` along polyline, plus unit tangent."""
    p = np.asarray(pts, float)
    seg = np.hypot(*np.diff(p, axis=0).T)
    acc = 0.0
    for i, s in enumerate(seg):
        if acc + s >= dist or i == len(seg) - 1:
            f = 0.0 if s == 0 else min(max((dist - acc) / s, 0.0), 1.0)
            q = p[i] + f * (p[i + 1] - p[i])
            tng = (p[i + 1] - p[i]) / (s if s else 1.0)
            return (float(q[0]), float(q[1])), (float(tng[0]), float(tng[1]))
        acc += s
    return tuple(p[-1]), (1.0, 0.0)


def line(a, b, n=2) -> List[Pt]:
    return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in np.linspace(0, 1, n)]


def reverse(pts):
    return list(reversed(pts))


def mirror_x(pts, x0=0.0):
    return [(2 * x0 - x, y) for x, y in pts]


# ----------------------------------------------------------------- piece model
@dataclass
class Edge:
    name: str
    pts: List[Pt]
    sa: float = 1.0
    fold: bool = False          # cut on fold along this edge
    notches: List[float] = field(default_factory=list)   # arc-length positions from edge start


@dataclass
class Piece:
    name: str
    code: str                       # short id printed on the piece, e.g. "D1-B1"
    edges: List[Edge]
    cut: str = "Cut 1"              # cutting instruction
    fabric: str = "self"
    grain: Optional[Tuple[Pt, Pt]] = None
    lines: List[Tuple[str, List[Pt]]] = field(default_factory=list)  # (style, pts) internal lines
    labels: List[Tuple[str, Pt, float]] = field(default_factory=list)  # (text, pos, size_cm)
    marks: List[Tuple[str, Pt]] = field(default_factory=list)          # ("button", pt) etc.
    note: str = ""

    # -- geometry
    def outline(self) -> List[Pt]:
        pts: List[Pt] = []
        for e in self.edges:
            seg = e.pts if not pts else e.pts[1:] if _close(pts[-1], e.pts[0]) else e.pts
            pts.extend(seg)
        if _close(pts[0], pts[-1]):
            pts = pts[:-1]
        return pts

    def polygon(self) -> Polygon:
        return Polygon(self.outline()).buffer(0)

    def is_ccw(self) -> bool:
        return Polygon(self.outline()).exterior.is_ccw

    def cut_outline(self) -> List[Pt]:
        """Outline including seam allowances (per-edge offset with mitred corners)."""
        sign = 1.0 if self.is_ccw() else -1.0
        offs = []
        for e in self.edges:
            ls = LineString(e.pts)
            if e.sa <= 1e-9:
                offs.append(list(ls.coords))
            else:
                # shapely: positive distance = left side. For CCW outline the outside is right.
                oc = ls.offset_curve(-sign * e.sa, join_style="mitre", mitre_limit=3.0)
                if oc.geom_type == "MultiLineString":
                    oc = max(oc.geoms, key=lambda g: g.length)
                c = list(oc.coords)
                # offset_curve keeps direction in shapely>=2
                offs.append(c)
        out: List[Pt] = []
        n = len(offs)
        for i in range(n):
            a = offs[i]
            b = offs[(i + 1) % n]
            out.extend(a[1:-1])
            # corner = intersection of the last segment of a with the first segment of b
            p = _line_intersection(a[-2], a[-1], b[0], b[1])
            if p is not None and _dist(p, a[-1]) < 4.0 and _dist(p, b[0]) < 4.0:
                out.append(p)
            else:
                out.append(a[-1]); out.append(b[0])
        return out

    def bounds(self, with_sa=True):
        poly = Polygon(self.cut_outline() if with_sa else self.outline())
        return poly.bounds

    def edge(self, name) -> Edge:
        for e in self.edges:
            if e.name == name:
                return e
        raise KeyError(name)

    def transformed(self, fn) -> "Piece":
        """Return a copy with every point mapped by fn((x,y))->(x,y)."""
        import copy
        p = copy.deepcopy(self)
        for e in p.edges:
            e.pts = [fn(q) for q in e.pts]
        if p.grain:
            p.grain = (fn(p.grain[0]), fn(p.grain[1]))
        p.lines = [(s, [fn(q) for q in pts]) for s, pts in p.lines]
        p.labels = [(t, fn(q), s) for t, q, s in p.labels]
        p.marks = [(k, fn(q)) for k, q in p.marks]
        return p

    def area(self) -> float:
        return Polygon(self.cut_outline()).area


def _close(a, b, tol=1e-6):
    return abs(a[0] - b[0]) < tol and abs(a[1] - b[1]) < tol


def _dist(a, b):
    return math.hypot(a[0] - b[0], a[1] - b[1])


def _line_intersection(p1, p2, p3, p4):
    x1, y1 = p1; x2, y2 = p2; x3, y3 = p3; x4, y4 = p4
    d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    if abs(d) < 1e-9:
        return None
    a = x1 * y2 - y1 * x2
    b = x3 * y4 - y3 * x4
    return ((a * (x3 - x4) - (x1 - x2) * b) / d, (a * (y3 - y4) - (y1 - y2) * b) / d)


def rect_piece(name, code, w, h, cut, sa=1.0, hem=None, fold_left=False, fabric="self",
               note="", grain="vertical") -> Piece:
    """Rectangle from (0,0) to (w,h). Edges: top, right, bottom(hem), left."""
    top = Edge("top", [(0, 0), (w, 0)], sa)
    right = Edge("right", [(w, 0), (w, h)], sa)
    bottom = Edge("bottom", [(w, h), (0, h)], hem if hem is not None else sa)
    left = Edge("left", [(0, h), (0, 0)], 0.0 if fold_left else sa, fold=fold_left)
    g = ((w / 2, h * 0.2), (w / 2, h * 0.8)) if grain == "vertical" else ((w * 0.2, h / 2), (w * 0.8, h / 2))
    # rectangle drawn clockwise in screen coords (y down) -> CCW in math coords. Normalise below.
    p = Piece(name, code, [top, right, bottom, left], cut=cut, fabric=fabric, grain=g, note=note)
    return p


def adjust_line(piece: Piece, y: float, label="lengthen or shorten here"):
    """Add a lengthen/shorten line (two parallel lines 0.6 cm apart) across the piece at height y.
    The seamstress cuts between the lines and spreads (lengthen) or overlaps (shorten) them."""
    poly = Polygon(piece.outline()).buffer(0)
    xs = []
    for yy in (y, y + 0.6):
        hit = poly.intersection(LineString([(-500, yy), (500, yy)]))
        if hit.is_empty:
            return
        segs = list(getattr(hit, "geoms", [hit]))
        seg = max(segs, key=lambda g: g.length)
        (a, _), (b, _) = seg.coords[0], seg.coords[-1]
        piece.lines.append(("adjust", [(min(a, b) + 0.3, yy), (max(a, b) - 0.3, yy)]))
        xs.append((a + b) / 2)
    piece.labels.append((label, (xs[0], y - 0.25), 0.28))


def sa_summary(piece: Piece) -> str:
    """One line for the piece label: the seam allowances by edge."""
    if all(e.sa <= 1e-9 for e in piece.edges if not e.fold):
        return "Allowances included in the rectangle (1 cm unless the note says otherwise)"
    by = {}
    for e in piece.edges:
        if e.fold:
            continue
        by.setdefault(round(e.sa, 1), []).append(e.name.replace("_", " "))
    nonhem = {v: [n for n in ns if not n.startswith("hem")] for v, ns in by.items()}
    main = max(nonhem.items(), key=lambda kv: len(kv[1]))[0]
    parts = [f"SA {main:g} cm"]
    for v, names in sorted(by.items()):
        if v != main:
            parts.append(f"{', '.join(dict.fromkeys(names))} {v:g}" if v > 0 else f"{', '.join(dict.fromkeys(names))} none")
    return "; ".join(parts)
