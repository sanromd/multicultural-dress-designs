"""Embroidery motif library (vector) and chart writers.

Each motif is built from Elements in millimetres at 1:1 size. An Element is a closed
shape with a thread colour and a stitch type, or an open line (stem/chain stitch).

Outputs per motif or composition:
  * colour preview SVG/PNG with simulated stitch direction (satin hatching)
  * 1:1 transfer drawing SVG/PDF (outlines only, numbered colour areas)
  * thread key (colour, DMC number, stitch type)

Stitch vocabulary used (hand embroidery):
  satin      = flat satin stitch (Łowicz "płaski haft", shaded in tonal bands)
  longshort  = long-and-short (soft shading)
  chain      = chain stitch (Tehuana-style "cadenilla" look; can also be machine chain)
  stem       = stem stitch (stems, outlines)
  knot       = French knots (centres, stamens)
  cross      = cross stitch on a counted grid (see charts.py)

Thread numbers are DMC mouliné (6-strand cotton) codes RECALLED from the DMC
range, not checked against a physical card. Confirm colours on a DMC card.
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from typing import List, Tuple, Optional

import numpy as np

Pt = Tuple[float, float]

# --------------------------------------------------------------------------- threads
THREADS = {
    # name: (hex, DMC code)
    "garnet": ("#6e0f1a", "815"),
    "red_dk": ("#8f1420", "304"),
    "red": ("#b3182a", "321"),
    "red_br": ("#d42a36", "666"),
    "coral": ("#e6534a", "3801"),
    "pink": ("#ec7a86", "3705"),
    "pink_lt": ("#f5a8ae", "3706"),
    "rosa_mx": ("#c8186f", "917"),
    "rosa_lt": ("#e05a9c", "3607"),
    "orange_dk": ("#c4471b", "900"),
    "orange": ("#e3701f", "946"),
    "marigold": ("#f2961e", "740"),
    "yellow": ("#f7b733", "972"),
    "yellow_lt": ("#fbd66b", "744"),
    "green_dk": ("#1f4d2b", "890"),
    "green": ("#2f7a3a", "699"),
    "green_md": ("#4f9a3e", "702"),
    "green_lt": ("#8cc152", "704"),
    "olive": ("#6b7a2a", "580"),
    "blue_dk": ("#1d2f6f", "820"),
    "blue": ("#2f4fa3", "797"),
    "blue_md": ("#4a6fc2", "798"),
    "blue_lt": ("#7f9bdb", "799"),
    "celeste": ("#74acdf", "3755"),
    "celeste_lt": ("#a8cbea", "3325"),
    "violet": ("#5b2a86", "550"),
    "violet_lt": ("#8a5bb5", "553"),
    "black": ("#141414", "310"),
    "ivory": ("#f2ead8", "3865"),
    "white": ("#fafaf7", "B5200"),
    "ecru": ("#e8dcc4", "Ecru"),
    "gold": ("#c9962b", "3820"),
    "brown": ("#3b2416", "3371"),
}


def T(name):
    return THREADS[name][0]


@dataclass
class El:
    kind: str                 # "fill" or "line" or "knot"
    pts: List[Pt]
    thread: str
    stitch: str = "satin"
    angle: Optional[float] = None   # satin direction in degrees (None -> auto)
    width: float = 0.6        # line width (mm) for lines
    region: int = 0           # numbered area on the transfer drawing


@dataclass
class Motif:
    name: str
    elements: List[El] = field(default_factory=list)
    source: str = ""          # reference note (what tradition, which source)

    def add(self, *els):
        self.elements.extend(els)
        return self

    def transformed(self, dx=0.0, dy=0.0, s=1.0, rot=0.0, flip=False) -> "Motif":
        c, si = math.cos(math.radians(rot)), math.sin(math.radians(rot))
        out = Motif(self.name, source=self.source)
        for e in self.elements:
            pts = []
            for x, y in e.pts:
                if flip:
                    x = -x
                x, y = x * s, y * s
                x, y = x * c - y * si, x * si + y * c
                pts.append((x + dx, y + dy))
            ang = None if e.angle is None else ((-e.angle if flip else e.angle) + rot)
            out.elements.append(El(e.kind, pts, e.thread, e.stitch, ang, e.width * s if e.kind == "line" else e.width, e.region))
        return out

    def merge(self, other: "Motif"):
        self.elements.extend(other.elements)
        return self

    def bounds(self):
        a = np.array([p for e in self.elements for p in e.pts])
        pad = 2.0
        return a[:, 0].min() - pad, a[:, 1].min() - pad, a[:, 0].max() + pad, a[:, 1].max() + pad

    def threads_used(self):
        seen = {}
        for e in self.elements:
            seen.setdefault(e.thread, set()).add(e.stitch)
        return seen


# --------------------------------------------------------------------------- primitives
def bez(p0, p1, p2, p3, n=20):
    t = np.linspace(0, 1, n)[:, None]
    P = [np.asarray(p, float) for p in (p0, p1, p2, p3)]
    r = (1 - t) ** 3 * P[0] + 3 * (1 - t) ** 2 * t * P[1] + 3 * (1 - t) * t ** 2 * P[2] + t ** 3 * P[3]
    return [tuple(map(float, q)) for q in r]


def rot(p, a, c=(0, 0)):
    ca, sa = math.cos(a), math.sin(a)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)


def petal(base, angle_deg, length, width, tip=0.0, bulge=0.55, n=18) -> List[Pt]:
    """Closed petal/leaf shape. angle 0 = pointing +x. tip>0 makes a pointed tip."""
    a = math.radians(angle_deg)
    L, W = length, width
    left = bez((0, 0), (L * 0.15, -W * 0.9), (L * (bulge + 0.25), -W * 0.75), (L, -tip * W), n)
    right = bez((L, tip * W), (L * (bulge + 0.25), W * 0.75), (L * 0.15, W * 0.9), (0, 0), n)
    pts = left + right[1:]
    return [rot((p[0] + base[0], p[1] + base[1]), a, base) for p in pts]


def scallop_circle(c, r, n, depth=0.18, samples=12) -> List[Pt]:
    """Circle with n rounded scallops on the outside (rose outline)."""
    out = []
    for i in range(n):
        a0 = 2 * math.pi * i / n
        for j in range(samples):
            t = j / samples
            a = a0 + t * 2 * math.pi / n
            rr = r * (1 - depth + depth * math.sin(math.pi * t))
            out.append((c[0] + rr * math.cos(a), c[1] + rr * math.sin(a)))
    return out


def circle(c, r, n=40):
    return [(c[0] + r * math.cos(2 * math.pi * i / n), c[1] + r * math.sin(2 * math.pi * i / n)) for i in range(n)]


def ring_petals(c, r_in, r_out, n, phase=0.0, width_f=1.0, tip=0.0):
    out = []
    for i in range(n):
        ang = 360.0 * i / n + phase
        a = math.radians(ang)
        base = (c[0] + r_in * math.cos(a), c[1] + r_in * math.sin(a))
        L = r_out - r_in
        W = width_f * 2 * math.pi * (r_in + L * 0.5) / n * 0.5
        out.append((petal(base, ang, L, W, tip=tip), ang))
    return out


def stem(p0, p1, p2, p3, thread="green", width=0.9):
    return El("line", bez(p0, p1, p2, p3, 30), thread, "stem", width=width)


# --------------------------------------------------------------------------- flowers
def lowicz_rose(c=(0, 0), r=14.0, shades=("garnet", "red_dk", "red", "red_br", "pink")) -> Motif:
    """Łowicz-style rose in flat shaded satin: scalloped outer petals, concentric
    tonal bands dark (centre) to light (edge), satin radial direction.
    Reference: shaded flat-stitch large floral motifs of the late Łowicz period
    (State Ethnographic Museum in Warsaw, Łowicz costume 1940/1950, Google Arts & Culture)."""
    m = Motif("Łowicz rose", source="Łowicz flat shaded embroidery (PME Warsaw, 1940/50 costume)")
    k = len(shades)
    # outer scalloped petals as separate satin blocks (light), inner bands darker
    for i, sh in enumerate(reversed(shades)):
        frac = 1.0 - i / k
        rr = r * frac
        if i == 0:
            pts = scallop_circle(c, rr, 7, 0.22)
        elif i < k - 1:
            pts = scallop_circle(c, rr, 5 + i, 0.16)
        else:
            pts = circle(c, rr * 0.95)
        m.add(El("fill", pts, sh, "satin", angle=None, region=i + 1))
    # centre cup line (stem stitch) to read as the rose heart
    cres = (bez((c[0] - r * 0.3, c[1] + r * 0.02), (c[0] - r * 0.15, c[1] - r * 0.3), (c[0] + r * 0.15, c[1] - r * 0.3), (c[0] + r * 0.3, c[1] + r * 0.02), 14)
            + bez((c[0] + r * 0.3, c[1] + r * 0.02), (c[0] + r * 0.12, c[1] - r * 0.14), (c[0] - r * 0.12, c[1] - r * 0.14), (c[0] - r * 0.3, c[1] + r * 0.02), 14)[1:])
    m.add(El("fill", cres, shades[-1], "satin", angle=90, region=k + 1))
    return m


def shaded_leaf(base, angle, length, width, dark="green_dk", light="green_md", vein="green_lt") -> Motif:
    """Leaf split along the midrib: one half dark, one half light (Łowicz leaf convention)."""
    m = Motif("leaf")
    a = math.radians(angle)
    L, W = length, width
    up = bez((0, 0), (L * 0.2, -W), (L * 0.75, -W * 0.8), (L, 0), 18)
    mid = [(L, 0), (0, 0)]
    lo = bez((L, 0), (L * 0.75, W * 0.8), (L * 0.2, W), (0, 0), 18)
    def tr(pts):
        return [rot((p[0] + base[0], p[1] + base[1]), a, base) for p in pts]
    m.add(El("fill", tr(up + mid[1:]), dark, "satin", angle=angle + 60))
    m.add(El("fill", tr(lo), light, "satin", angle=angle - 60))
    m.add(El("line", tr([(0, 0), (L * 0.92, 0)]), vein, "stem", width=0.45))
    return m


def bud(base, angle, length, outer="red", inner="pink", sepal="green") -> Motif:
    m = Motif("bud")
    m.add(El("fill", petal(base, angle, length, length * 0.42, tip=0.0), outer, "satin", angle=angle))
    m.add(El("fill", petal(base, angle, length * 0.6, length * 0.22, tip=0.0), inner, "satin", angle=angle))
    a = math.radians(angle)
    for s in (-35, 35):
        m.add(El("fill", petal(base, angle + s, length * 0.45, length * 0.12, tip=0.3), sepal, "satin", angle=angle + s))
    return m


def ceibo_flower(base=(0, 0), angle=0.0, s=1.0) -> Motif:
    """Ceibo (Erythrina crista-galli), Argentina's national flower (Decree 13.847/1942).
    Drawn from the botanical structure: short bell-shaped calyx, one large broad
    boat-shaped standard petal (vexillum) that hangs away from the calyx, a small keel
    below it, and a short curved staminal column. Velvety crimson.
    Local axis: +x = from the calyx (attached to the stem) towards the petal tip."""
    m = Motif("Ceibo flower", source="Erythrina crista-galli morphology; argentina.gob.ar/pais/ceibo")
    def tr(pts):
        return [rot((p[0] * s + base[0], p[1] * s + base[1]), math.radians(angle), base) for p in pts]
    pedicel = [(-4.0, 0.0), (0.0, 0.0)]
    m.add(El("line", tr(pedicel), "green_dk", "stem", width=0.8 * s))
    calyx = bez((0, -1.6), (1.5, -2.6), (4.2, -2.9), (5.4, -2.2), 8) + [(5.4, 2.2)] + bez((5.4, 2.2), (4.2, 2.9), (1.5, 2.6), (0, 1.6), 8)
    m.add(El("fill", tr(calyx), "garnet", "satin", angle=angle, region=1))
    # standard: broad boat, convex outer (upper) edge, rounded tip, concave inner edge
    std = (bez((5.0, -2.4), (9.0, -9.5), (18.0, -11.0), (24.0, -6.0), 22)
           + bez((24.0, -6.0), (26.0, -3.5), (25.0, -0.5), (22.0, 0.2), 10)[1:]
           + bez((22.0, 0.2), (17.0, -1.6), (10.0, -0.2), (5.2, 0.6), 16)[1:])
    m.add(El("fill", tr(std), "red", "longshort", angle=angle - 18, region=2))
    hi = bez((8.0, -4.2), (11.0, -8.0), (18.0, -9.0), (22.5, -5.5), 14) + bez((22.5, -5.5), (18.0, -6.0), (12.0, -4.8), (8.0, -4.2), 10)[1:]
    m.add(El("fill", tr(hi), "red_br", "longshort", angle=angle - 15, region=3))
    keel = bez((5.2, 0.8), (8.0, 1.4), (11.0, 2.6), (13.0, 4.4), 10) + bez((13.0, 4.4), (10.0, 4.0), (7.0, 3.2), (5.2, 2.2), 10)[1:]
    m.add(El("fill", tr(keel), "red_dk", "satin", angle=angle + 30, region=4))
    stam = bez((6.0, 1.6), (9.5, 2.4), (12.5, 3.6), (14.5, 6.2), 12)
    m.add(El("line", tr(stam), "yellow_lt", "stem", width=0.45 * s))
    m.add(El("knot", tr([(14.7, 6.6)]), "yellow", "knot"))
    return m


def ceibo_spray(base=(0, 0), angle=0.0, s=1.0, n=3) -> Motif:
    """Raceme: curved stem with n flowers hanging on the lower side, a terminal bud, and
    one trifoliate leaf (ceibo leaves have three leaflets)."""
    m = Motif("Ceibo spray", source="Erythrina crista-galli raceme, stylised")
    def tr(p):
        return rot((p[0] * s + base[0], p[1] * s + base[1]), math.radians(angle), base)
    st = bez((0, 0), (14, -7), (32, -10), (54, -7), 40)
    m.add(El("line", [tr(p) for p in st], "green_dk", "stem", width=1.0 * s))
    for i in range(n):
        t = 0.38 + 0.2 * i
        p = st[int(t * (len(st) - 1))]
        f = ceibo_flower(tr(p), angle + 62 - 8 * i, s * (0.95 - 0.1 * i))
        m.merge(f)
    m.merge(bud(tr(st[-1]), angle + 15, 7 * s, outer="red", inner="red_br", sepal="green_dk"))
    lb = tr(st[8])
    for da, L in ((-50, 12), (-95, 15), (-140, 12)):
        m.merge(shaded_leaf(lb, angle + da, L * s, 4.0 * s, "green_dk", "green"))
    return m


def dahlia(c=(0, 0), r=13.0, cols=("rosa_mx", "rosa_lt", "pink_lt"), centre="yellow") -> Motif:
    """Dahlia (national flower of Mexico since 1963, recalled): layered pointed ray florets."""
    m = Motif("Dahlia", source="Dahlia coccinea / pinnata; stylised as in Mexican floral embroidery")
    layers = [(r * 0.32, r, 14, 0.0, cols[0]), (r * 0.25, r * 0.78, 12, 13.0, cols[1]), (r * 0.18, r * 0.52, 9, 6.0, cols[2])]
    reg = 1
    for rin, rout, n, ph, col in layers:
        for pts, ang in ring_petals(c, rin, rout, n, ph, width_f=1.05, tip=0.0):
            m.add(El("fill", pts, col, "satin", angle=ang, region=reg))
        reg += 1
    m.add(El("fill", circle(c, r * 0.2), centre, "satin", angle=45, region=reg))
    m.add(El("knot", [(c[0] + r * 0.09 * math.cos(a), c[1] + r * 0.09 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]], "orange_dk", "knot"))
    return m


def cempasuchil(c=(0, 0), r=11.0) -> Motif:
    """Cempasúchil (Tagetes erecta): dense pompom of ruffled florets, orange to yellow."""
    m = Motif("Cempasúchil", source="Tagetes erecta; Mexican Day of the Dead flower")
    rings = [(r, 11, "orange_dk", 0.20), (r * 0.8, 10, "orange", 0.22), (r * 0.6, 9, "marigold", 0.24), (r * 0.4, 7, "yellow", 0.26), (r * 0.2, 5, "yellow_lt", 0.3)]
    for i, (rr, n, col, d) in enumerate(rings):
        m.add(El("fill", scallop_circle(c, rr, n, d, 8), col, "longshort", angle=None, region=i + 1))
    return m


def poppy(c=(0, 0), r=12.0) -> Motif:
    """Polish field poppy (mak): four broad petals, dark centre with stamens."""
    m = Motif("Poppy", source="Papaver rhoeas, a common motif of Polish folk embroidery (recalled)")
    for i, ang in enumerate((-20, 70, 160, 250)):
        pts = petal(c, ang, r, r * 0.62, tip=0.0, bulge=0.75)
        m.add(El("fill", pts, "red_br" if i % 2 else "red", "longshort", angle=ang, region=1 + i % 2))
    m.add(El("fill", circle(c, r * 0.28), "black", "satin", angle=0, region=3))
    for a in np.linspace(0, 2 * math.pi, 12)[:-1]:
        p0 = (c[0] + r * 0.25 * math.cos(a), c[1] + r * 0.25 * math.sin(a))
        p1 = (c[0] + r * 0.48 * math.cos(a), c[1] + r * 0.48 * math.sin(a))
        m.add(El("line", [p0, p1], "black", "stem", width=0.4))
        m.add(El("knot", [p1], "black", "knot"))
    m.add(El("fill", circle(c, r * 0.1), "olive", "satin", angle=90))
    return m


def cornflower(c=(0, 0), r=10.0) -> Motif:
    """Cornflower (chaber / bławatek): ring of funnel-shaped florets with toothed tips."""
    m = Motif("Cornflower", source="Centaurea cyanus, Polish meadow flower motif (recalled)")
    n = 9
    for i in range(n):
        a = 360 * i / n
        ar = math.radians(a)
        base = (c[0] + r * 0.3 * math.cos(ar), c[1] + r * 0.3 * math.sin(ar))
        L = r * 0.7
        W = r * 0.22
        # funnel with 3 teeth at the tip
        pts = [(0, -W * 0.25)]
        pts += [(L * 0.75, -W * 0.8), (L, -W * 1.0), (L * 0.9, -W * 0.35), (L * 1.02, 0), (L * 0.9, W * 0.35), (L, W * 1.0), (L * 0.75, W * 0.8)]
        pts += [(0, W * 0.25)]
        pts = [rot((p[0] + base[0], p[1] + base[1]), ar, base) for p in pts]
        m.add(El("fill", pts, "blue_md" if i % 2 else "blue", "satin", angle=a, region=1 + i % 2))
    m.add(El("fill", circle(c, r * 0.32), "violet", "satin", angle=30, region=3))
    m.add(El("knot", [(c[0] + r * 0.15 * math.cos(a), c[1] + r * 0.15 * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 6)[:-1]], "blue_dk", "knot"))
    return m


def tehuana_rose(c=(0, 0), r=22.0, cols=("rosa_mx", "rosa_lt", "pink_lt", "white"), outline="garnet") -> Motif:
    """Large Isthmus (Tehuana) style cabbage rose on dark velvet: broad petals, each with a
    darker body and a lighter turned-back rim, worked in rows of chain stitch that follow
    the petal shape. Reference: gala traje of the Isthmus of Tehuantepec, velvet embroidered
    with silk, perlé or mercerised cotton (Secretaría de las Culturas y Artes de Oaxaca)."""
    m = Motif("Tehuana rose", source="Isthmus of Tehuantepec gala huipil, chain-stitch infill")
    for i in range(7):
        ang = 360 / 7 * i + 10
        m.add(El("fill", petal(c, ang, r, r * 0.6, tip=0.0, bulge=0.8), cols[0], "chain", angle=ang + 90, region=1))
        a = math.radians(ang)
        rim_c = (c[0] + r * 0.78 * math.cos(a), c[1] + r * 0.78 * math.sin(a))
        rim = bez(rot((-r * 0.18, -r * 0.24), a, (0, 0)), rot((r * 0.1, -r * 0.3), a, (0, 0)), rot((r * 0.1, r * 0.3), a, (0, 0)), rot((-r * 0.18, r * 0.24), a, (0, 0)), 12)
        rim = [(x + rim_c[0], y + rim_c[1]) for x, y in rim]
        m.add(El("fill", rim, cols[1], "chain", angle=ang + 90, region=2))
    for i in range(5):
        ang = 72 * i + 46
        m.add(El("fill", petal(c, ang, r * 0.6, r * 0.42, tip=0.0, bulge=0.8), cols[1], "chain", angle=ang + 90, region=3))
    cup = (bez((c[0] - r * 0.34, c[1]), (c[0] - r * 0.3, c[1] - r * 0.4), (c[0] + r * 0.3, c[1] - r * 0.4), (c[0] + r * 0.34, c[1]), 14)
           + bez((c[0] + r * 0.34, c[1]), (c[0] + r * 0.25, c[1] + r * 0.3), (c[0] - r * 0.25, c[1] + r * 0.3), (c[0] - r * 0.34, c[1]), 14)[1:])
    m.add(El("fill", cup, cols[2], "chain", angle=0, region=4))
    for k in (0.12, 0.22):
        arcp = [(c[0] + r * 0.3 * math.cos(t), c[1] - r * k + r * 0.12 * math.sin(t)) for t in np.linspace(0.15 * math.pi, 0.85 * math.pi, 12)]
        m.add(El("line", arcp, outline, "chain", width=0.8))
    return m


def tehuana_leaf(base, angle, length, col="green_md", col2="green_lt") -> Motif:
    m = Motif("leaf")
    m.add(El("fill", petal(base, angle, length, length * 0.3, tip=0.25, bulge=0.5), col, "chain", angle=angle))
    m.add(El("line", petal(base, angle, length * 0.85, length * 0.12, tip=0.4, bulge=0.5)[:20], col2, "chain", width=0.8))
    return m


# --------------------------------------------------------------------------- compositions
def garland(motif_fns, length, height, spacing, stem_col="green_dk", seed=3) -> Motif:
    """Running border: a wavy stem with flowers alternating up/down and leaves between."""
    rng = np.random.default_rng(seed)
    m = Motif("garland")
    n = int(length // spacing)
    wave = []
    for i in range(n * 10 + 1):
        x = i * spacing / 10
        y = math.sin(2 * math.pi * x / (2 * spacing)) * height * 0.18
        wave.append((x, y))
    m.add(El("line", wave, stem_col, "stem", width=1.0))
    for i in range(n):
        x = (i + 0.5) * spacing
        y = math.sin(2 * math.pi * x / (2 * spacing)) * height * 0.18
        side = 1 if i % 2 == 0 else -1
        fn = motif_fns[i % len(motif_fns)]
        fm = fn((x, y - side * height * 0.12))
        m.merge(fm)
        for k, da in enumerate((35, -35)):
            lx = x - spacing * 0.32 + k * spacing * 0.64
            ly = math.sin(2 * math.pi * lx / (2 * spacing)) * height * 0.18
            m.merge(shaded_leaf((lx, ly), (-90 if side > 0 else 90) + da * (1 if k else -1), height * 0.28, height * 0.09))
    return m


# --------------------------------------------------------------------------- renderers
STITCH_LABEL = {"satin": "satin stitch", "longshort": "long-and-short", "chain": "chain stitch",
                "stem": "stem stitch", "knot": "French knot", "cross": "cross stitch"}


def _d(pts, close=True):
    return "M " + " L ".join(f"{x:.2f},{y:.2f}" for x, y in pts) + (" Z" if close else "")


def _auto_angle(e: El):
    if e.angle is not None:
        return e.angle
    a = np.array(e.pts)
    c = a.mean(axis=0)
    # radial direction from the motif element centre to its farthest point -> use 90° offset rings
    far = a[np.argmax(np.hypot(*(a - c).T))]
    return math.degrees(math.atan2(far[1] - c[1], far[0] - c[0]))


def _shade(hexcol, f):
    h = hexcol.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    if f >= 0:
        r, g, b = (int(v + (255 - v) * f) for v in (r, g, b))
    else:
        r, g, b = (int(v * (1 + f)) for v in (r, g, b))
    return f"#{r:02x}{g:02x}{b:02x}"


def preview_svg(m: Motif, background="#f2ead8", fabric_texture=True, scale=1.0, pad=4.0) -> str:
    """Colour preview with simulated thread sheen (one hatch pattern per element)."""
    x0, y0, x1, y1 = m.bounds()
    x0 -= pad; y0 -= pad; x1 += pad; y1 += pad
    W, H = x1 - x0, y1 - y0
    defs, body = [], []
    if fabric_texture:
        defs.append(f'<pattern id="weave" width="3.2" height="3.2" patternUnits="userSpaceOnUse">'
                    + "".join(f'<path d="M0,{0.4+0.8*k} L3.2,{0.4+0.8*k} M{0.4+0.8*k},0 L{0.4+0.8*k},3.2" stroke="#000" stroke-opacity="0.07" stroke-width="0.12"/>' for k in range(4))
                    + '</pattern>')
        body.append(f'<rect x="{x0}" y="{y0}" width="{W}" height="{H}" fill="{background}"/>')
        body.append(f'<rect x="{x0}" y="{y0}" width="{W}" height="{H}" fill="url(#weave)"/>')
    else:
        body.append(f'<rect x="{x0}" y="{y0}" width="{W}" height="{H}" fill="{background}"/>')
    for i, e in enumerate(m.elements):
        col = T(e.thread)
        if e.kind == "fill":
            ang = _auto_angle(e) if e.stitch in ("satin", "longshort") else (e.angle or 0)
            pid = f"h{i}"
            if e.stitch == "chain":
                defs.append(f'<pattern id="{pid}" width="1.5" height="1.0" patternUnits="userSpaceOnUse" patternTransform="rotate({ang:.1f})">'
                            f'<path d="M0.1,0.5 C0.4,0.1 1.1,0.1 1.45,0.5 C1.1,0.9 0.4,0.9 0.1,0.5 Z" fill="none" stroke="#000" stroke-opacity="0.28" stroke-width="0.12"/>'
                            f'<path d="M0.35,0.42 C0.6,0.28 0.95,0.28 1.15,0.42" fill="none" stroke="#fff" stroke-opacity="0.35" stroke-width="0.12"/></pattern>')
            else:
                gap = 0.5 if e.stitch == "satin" else 0.6
                defs.append(f'<pattern id="{pid}" width="{gap*4:.2f}" height="10" patternUnits="userSpaceOnUse" patternTransform="rotate({ang + 90:.1f})">'
                            + "".join(f'<rect x="{gap*k:.2f}" width="{gap*0.3:.2f}" height="10" fill="#fff" fill-opacity="0.22"/>'
                                      f'<rect x="{gap*k+gap*0.78:.2f}" width="{gap*0.22:.2f}" height="10" fill="#000" fill-opacity="0.18"/>' for k in range(4))
                            + '</pattern>')
            body.append(f'<path d="{_d(e.pts)}" fill="{col}" stroke="{_shade(col,-0.35)}" stroke-width="0.18"/>')
            body.append(f'<path d="{_d(e.pts)}" fill="url(#{pid})"/>')
        elif e.kind == "line":
            dash = 'stroke-dasharray="1.2,0.3"' if e.stitch == "chain" else 'stroke-dasharray="1.6,0.25"'
            body.append(f'<path d="{_d(e.pts, False)}" fill="none" stroke="{col}" stroke-width="{e.width:.2f}" stroke-linecap="round" {dash}/>')
        elif e.kind == "knot":
            for x, y in e.pts:
                body.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="0.75" fill="{col}" stroke="{_shade(col,-0.35)}" stroke-width="0.15"/>'
                            f'<circle cx="{x-0.2:.2f}" cy="{y-0.2:.2f}" r="0.25" fill="{_shade(col,0.4)}"/>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*scale:.1f}mm" height="{H*scale:.1f}mm" '
            f'viewBox="{x0:.2f} {y0:.2f} {W:.2f} {H:.2f}"><defs>{"".join(defs)}</defs>{"".join(body)}</svg>')


def transfer_svg(m: Motif, title="", pad=6.0, key_top=False) -> str:
    """1:1 transfer drawing: outlines only with colour/stitch numbers and a key."""
    x0, y0, x1, y1 = m.bounds()
    keys = list(dict.fromkeys((e.thread, e.stitch) for e in m.elements))
    key_h = 6 + 4.2 * len(keys)
    x0 -= pad; y0 -= pad + 8; x1 += pad; y1 += pad + (0 if key_top else key_h)
    W, H = max(x1 - x0, 150), y1 - y0
    body = [f'<rect x="{x0}" y="{y0}" width="{W}" height="{H}" fill="white"/>',
            f'<text x="{x0+3}" y="{y0+5}" font-family="DejaVu Sans" font-size="3.6" font-weight="bold">{title or m.name} — transfer at 100 %</text>']
    for e in m.elements:
        k = keys.index((e.thread, e.stitch)) + 1
        if e.kind == "fill":
            body.append(f'<path d="{_d(e.pts)}" fill="none" stroke="#222" stroke-width="0.25"/>')
            a = np.array(e.pts); c = a.mean(axis=0)
            area = 0.5 * abs(np.dot(a[:, 0], np.roll(a[:, 1], 1)) - np.dot(a[:, 1], np.roll(a[:, 0], 1)))
            if area > 8:
                body.append(f'<text x="{c[0]:.1f}" y="{c[1]+0.8:.1f}" font-family="DejaVu Sans" font-size="1.8" fill="#a51d2d" text-anchor="middle">{k}</text>')
            if e.angle is not None and area > 20 and e.stitch in ("satin", "longshort"):
                # stitch-direction guide (blue dotted), as embroidery transfers mark it
                L = 0.35 * math.sqrt(area)
                dx, dy = math.cos(math.radians(e.angle)) * L, math.sin(math.radians(e.angle)) * L
                body.append(f'<path d="M{c[0]-dx:.2f},{c[1]-dy:.2f} L{c[0]+dx:.2f},{c[1]+dy:.2f}" stroke="#1d4e89" stroke-width="0.2" stroke-dasharray="0.4,0.5" fill="none"/>')
        elif e.kind == "line":
            body.append(f'<path d="{_d(e.pts, False)}" fill="none" stroke="#222" stroke-width="0.25" stroke-dasharray="1,0.6"/>')
        else:
            for x, y in e.pts:
                body.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="0.6" fill="none" stroke="#222" stroke-width="0.2"/>')
    ky = (y0 + 14) if key_top else (y1 - key_h + 4)
    body.append(f'<text x="{x0+3}" y="{ky}" font-family="DejaVu Sans" font-size="3" font-weight="bold">Key: number = thread + stitch (DMC numbers recalled — confirm on a DMC card). Blue dotted line = satin direction; round flower bands: stitch towards the flower centre.</text>')
    body.append(f'<path d="M{x1-pad-10:.1f},{y0+5} l10,0 M{x1-pad-10:.1f},{y0+4} l0,2 M{x1-pad:.1f},{y0+4} l0,2" stroke="#111" stroke-width="0.3"/>'
                f'<text x="{x1-pad-5:.1f}" y="{y0+3.4}" font-family="DejaVu Sans" font-size="2.4" text-anchor="middle">10 mm</text>')
    for i, (th, st) in enumerate(keys):
        y = ky + 4.2 * (i + 1)
        body.append(f'<rect x="{x0+3}" y="{y-2.8}" width="6" height="3.2" fill="{T(th)}" stroke="#333" stroke-width="0.15"/>'
                    f'<text x="{x0+11}" y="{y}" font-family="DejaVu Sans" font-size="2.6">{i+1}  DMC {THREADS[th][1]}  ({th.replace("_"," ")})  —  {STITCH_LABEL[st]}</text>')
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W:.1f}mm" height="{H:.1f}mm" '
            f'viewBox="{x0:.2f} {y0:.2f} {W:.2f} {H:.2f}">{"".join(body)}</svg>')


def thread_table(m: Motif):
    rows = []
    for th, st in dict.fromkeys((e.thread, e.stitch) for e in m.elements):
        rows.append((THREADS[th][1], th, T(th), STITCH_LABEL[st]))
    return rows
