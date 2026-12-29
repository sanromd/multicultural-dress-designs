"""Embroidery compositions placed on the garments (sizes in mm, drafted for size 110).

For 122 and 152 scale the transfer by the factor printed in the booklet
(chest ratio: 1.00 / 1.07 / 1.27), or keep the motif size and add repeats on bands.
"""
from __future__ import annotations

import math
import numpy as np

from . import embroidery as E
from .embroidery import Motif, El


def _leaf_pair(m, base, ang, L, W, dark="green_dk", light="green_md"):
    m.merge(E.shaded_leaf(base, ang, L, W, dark, light))


# ------------------------------------------------------------------ D1 skirt garland
def d1_skirt_band(length=360.0, period=120.0) -> Motif:
    """Ivory linen band (50 mm) with ceibo, dahlia and cempasúchil on a running stem.
    `period` sets the repeat; flower sizes stay fixed, only their spacing changes."""
    m = Motif("D1 skirt band — ceibo, dahlia, cempasúchil",
              source="Ceibo (AR national flower), dahlia (MX national flower), cempasúchil (MX)")
    n = max(1, int(round(length / period)))
    f = period / 120.0
    stem = [(x, 3.5 * math.sin(2 * math.pi * x / period)) for x in np.linspace(0, n * period, 60 * n)]
    m.add(El("line", stem, "green_dk", "stem", width=1.0))
    for i in range(n):
        x0 = i * period
        m.merge(E.dahlia((x0 + 20 * f, -2), 11.5, cols=("rosa_mx", "rosa_lt", "pink_lt")))
        m.merge(E.ceibo_spray((x0 + 36 * f, 6), -12, 0.62, n=2))
        m.merge(E.cempasuchil((x0 + 92 * f, 1), 9.5))
        _leaf_pair(m, (x0 + 78 * f, 3.5 * math.sin(2 * math.pi * (x0 + 78 * f) / period)), -140, 13, 4.2)
        _leaf_pair(m, (x0 + 106 * f, 3.5 * math.sin(2 * math.pi * (x0 + 106 * f) / period)), 40, 13, 4.2)
    return m


def warp_to_arc(m: Motif, r_mid_mm: float, start_deg=0.0) -> Motif:
    """Bend a straight band motif (x along, y across, y down = towards the hem) onto a
    circle of radius r_mid_mm, so it lies on a curved circle-skirt band. Returns a new
    motif in mm with the circle centre at (0, 0) (= waist centre of the skirt)."""
    out = Motif(m.name + " (curved)", source=m.source)
    a0 = math.radians(start_deg)
    for e in m.elements:
        pts = []
        for x, y in e.pts:
            a = a0 + x / r_mid_mm
            r = r_mid_mm + y
            pts.append((r * math.cos(a), r * math.sin(a)))
        # x maps to the tangent and y to the radius (a reflection), so a stitch angle t
        # becomes (a + 90° - t) at the element's own position a
        xc = sum(p[0] for p in e.pts) / len(e.pts)
        ac = math.degrees(a0 + xc / r_mid_mm)
        ang = None if e.angle is None else ac + 90.0 - e.angle
        out.elements.append(El(e.kind, pts, e.thread, e.stitch, ang, e.width, e.region))
    return out


# ------------------------------------------------------------------ D2 Łowicz sprays
def d2_sleeve_spray() -> Motif:
    """Vertical Łowicz-style spray for the sleeve (about 60 x 95 mm): rose, ceibo, cornflower."""
    m = Motif("D2 sleeve spray — Łowicz rose, ceibo, cornflower",
              source="Łowicz late-period flat shaded floral embroidery; ceibo added for Argentina")
    m.add(El("line", E.bez((0, 45), (2, 20), (-3, 0), (0, -38), 30), "green_dk", "stem", width=1.0))
    m.merge(E.lowicz_rose((0, 0), 13))
    m.merge(E.ceibo_flower((1, -24), -80, 0.75))
    m.merge(E.cornflower((-14, 26), 8))
    m.merge(E.cornflower((15, 30), 7))
    _leaf_pair(m, (2, 12), 25, 17, 5)
    _leaf_pair(m, (-2, 14), 160, 17, 5)
    _leaf_pair(m, (0, 34), 55, 12, 4)
    _leaf_pair(m, (0, 36), 125, 12, 4)
    m.merge(E.bud((0, -40), -95, 7, outer="red", inner="pink"))
    return m


def d2_gorset_spray() -> Motif:
    """Gorset front panel spray, about 55 x 120 mm, mirrored on the other front."""
    m = Motif("D2 gorset spray — Łowicz roses, ceibo, cornflowers",
              source="Łowicz embroidered black gorset (flat shaded satin), with ceibo")
    m.add(El("line", E.bez((0, 60), (4, 30), (-4, 0), (2, -55), 30), "green_dk", "stem", width=1.1))
    m.merge(E.lowicz_rose((0, 18), 14, shades=("garnet", "red_dk", "red", "red_br", "pink")))
    m.merge(E.lowicz_rose((2, -20), 10.5, shades=("violet", "violet_lt", "blue_md", "blue_lt")))
    m.merge(E.ceibo_flower((3, -36), -75, 0.8))
    m.merge(E.cornflower((-12, 44), 7.5))
    m.merge(E.cornflower((13, 50), 6.5))
    for (b, a) in (((1, 32), 30), ((-1, 34), 150), ((1, -5), 20), ((-1, -4), 160), ((1, 52), 60), ((-1, 55), 120)):
        _leaf_pair(m, b, a, 15, 4.6)
    m.merge(E.bud((2, -56), -88, 7, outer="yellow", inner="yellow_lt"))
    return m


# ------------------------------------------------------------------ D3 Tehuana field
def d3_huipil_field() -> Motif:
    """Front field of the huipil, about 170 x 190 mm: a large Tehuana rose with Polish
    poppies and cornflowers and Kraków-coloured roses, chain stitch on garnet velvet."""
    m = Motif("D3 huipil field — Tehuana roses with poppies and cornflowers",
              source="Isthmus of Tehuantepec gala huipil; Polish poppy and cornflower motifs")
    m.merge(E.tehuana_rose((0, 0), 30, cols=("rosa_mx", "rosa_lt", "pink_lt", "white")))
    m.merge(E.tehuana_rose((-52, -58), 17, cols=("marigold", "yellow", "yellow_lt", "white"), outline="orange_dk"))
    m.merge(E.tehuana_rose((55, 62), 17, cols=("marigold", "yellow", "yellow_lt", "white"), outline="orange_dk"))
    m.merge(E.poppy((58, -52), 15))
    m.merge(E.poppy((-60, 60), 15))
    # Isthmus huipils are densely covered: fill the field with leaves first, then flowers
    for i in range(16):
        a = 360 / 16 * i + 8
        r0 = 34 if i % 2 else 40
        b = (r0 * math.cos(math.radians(a)), r0 * math.sin(math.radians(a)))
        m.elements[0:0] = E.tehuana_leaf(b, a, 24 if i % 2 else 30, "green_md" if i % 3 else "green").elements
    m.merge(E.tehuana_rose((60, -6), 13, cols=("red_br", "coral", "pink_lt", "white"), outline="garnet"))
    m.merge(E.tehuana_rose((-60, 4), 13, cols=("red_br", "coral", "pink_lt", "white"), outline="garnet"))
    m.merge(E.tehuana_rose((-8, -80), 12, cols=("violet", "violet_lt", "pink_lt", "white"), outline="violet"))
    m.merge(E.tehuana_rose((8, 82), 12, cols=("violet", "violet_lt", "pink_lt", "white"), outline="violet"))
    for c in ((-70, -28), (72, 30), (-30, -72), (32, 72), (-28, 44), (30, -44), (-75, 38), (76, -36), (40, -80), (-42, 82)):
        m.merge(E.cornflower(c, 8.5))
    for (b, a, L) in (((22, 22), 45, 30), ((-22, -22), 225, 30), ((24, -18), -40, 26), ((-24, 20), 140, 26),
                      ((40, 34), 80, 20), ((-40, -34), 260, 20), ((36, -66), 200, 18), ((-36, 66), 20, 18)):
        m.merge(E.tehuana_leaf(b, a, L))
    return m


def d3_skirt_band(length=360.0) -> Motif:
    m = Motif("D3 skirt band — Tehuana roses and poppies", source="Tehuana enagua floral band")
    period = 90.0
    n = int(length // period)
    for i in range(n):
        x = i * period
        if i % 2 == 0:
            m.merge(E.tehuana_rose((x + 30, 0), 20, cols=("rosa_mx", "rosa_lt", "pink_lt", "white")))
        else:
            m.merge(E.tehuana_rose((x + 30, 0), 18, cols=("marigold", "yellow", "yellow_lt", "white"), outline="orange_dk"))
        m.merge(E.poppy((x + 70, -10), 10))
        m.merge(E.cornflower((x + 72, 14), 7))
        m.merge(E.tehuana_leaf((x + 50, 4), -20, 18))
        m.merge(E.tehuana_leaf((x + 50, -4), 200, 16))
    return m


def d3_holan_edge(length=240.0) -> Motif:
    """Scalloped eyelet edge for the white holán (Kraków 'haft dziurkowy' / broderie):
    buttonhole-stitched scallops with eyelets and leaf cut-outs. Worked white on white."""
    m = Motif("D3 holán edge — Kraków eyelet scallops", source="Kraków white openwork embroidery (haft dziurkowy), recalled")
    sc = 24.0
    n = int(length // sc)
    edge = []
    for i in range(n):
        for t in np.linspace(0, 1, 16)[:-1]:
            edge.append((i * sc + t * sc, 6.0 * math.sin(math.pi * t)))
    edge.append((n * sc, 0))
    m.add(El("line", edge, "white", "stem", width=1.6))
    for i in range(n):
        cx = i * sc + sc / 2
        m.add(El("fill", E.circle((cx, -3), 2.2, 20), "white", "satin", angle=0))
        m.add(El("fill", E.petal((cx, -6), -60, 6, 1.8), "white", "satin", angle=-60))
        m.add(El("fill", E.petal((cx, -6), -120, 6, 1.8), "white", "satin", angle=-120))
        m.add(El("knot", [(cx - sc / 2, -2.0)], "white", "knot"))
    return m


# ------------------------------------------------------------------ D4 three nations
def d4_gorset_spray() -> Motif:
    """Three-nation spray for each gorset front: poppy + cornflower (PL), dahlia +
    cempasúchil (MX), ceibo (AR). Narrow vine, about 32 x 112 mm: the front panel at
    size 110 has about 4.5 cm between the trim at CF and the princess seam (draft 1
    spray was 44 mm wide and did not fit)."""
    m = Motif("D4 gorset spray — poppy, cornflower, dahlia, cempasúchil, ceibo",
              source="National and folk flowers of Poland, Mexico and Argentina")
    m.add(El("line", E.bez((0, 56), (2.5, 25), (-2.5, -5), (0.5, -50), 30), "green", "stem", width=1.0))
    m.merge(E.ceibo_flower((0.5, -36), -84, 0.62))
    m.merge(E.cempasuchil((1.5, -19), 7.0))
    m.merge(E.cornflower((-8.5, -7), 5.0))
    m.merge(E.dahlia((0, 7), 9.5, cols=("rosa_mx", "rosa_lt", "pink_lt")))
    m.merge(E.cornflower((8.5, 22), 5.0))
    m.merge(E.poppy((-1, 36), 8.0))
    for (bb, ang, L) in (((0.5, -27), 35, 9), ((0, -27), 145, 9), ((1, 21), 150, 10), ((0, 48), 55, 10), ((0, 50), 125, 10)):
        _leaf_pair(m, bb, ang, L, 3.2, "green_dk", "green_md")
    return m


# ------------------------------------------------------------------ headpiece flowers
def wianek_flowers(kind="d4") -> Motif:
    m = Motif("Wianek flower set (embroidered felt-wool or fabric flowers)")
    sets = {
        "d1": [E.ceibo_flower((0, 0), -90, 1.2), E.dahlia((40, 0), 14)],
        "d2": [E.poppy((0, 0), 16), E.cornflower((36, 0), 12), E.ceibo_flower((60, 10), -90, 1.1), E.lowicz_rose((96, 0), 15)],
        "d3": [E.tehuana_rose((0, 0), 18), E.poppy((44, 0), 15), E.cornflower((78, 0), 11)],
        "d4": [E.poppy((0, 0), 15), E.cornflower((34, 0), 11), E.dahlia((66, 0), 15), E.cempasuchil((100, 0), 12), E.ceibo_flower((120, 12), -90, 1.1)],
    }
    for f in sets[kind]:
        m.merge(f)
    return m


def d1_curved_band_for(band_piece, label=""):
    """The D1 skirt garland laid on the arc of one curved band quarter (piece D1-E)."""
    r0 = math.hypot(*band_piece.edge("inner").pts[0])
    r1 = math.hypot(*band_piece.edge("outer").pts[0])
    rm = (r0 + r1) / 2 * 10.0
    Lq = math.pi * rm / 2 - 20.0                      # leave 10 mm free at each seam
    n = max(1, round(Lq / 120.0))
    m = d1_skirt_band(Lq, period=Lq / n)
    cm = warp_to_arc(m.transformed(dx=10.0), rm)
    cm.name = f"D1 skirt band, curved quarter, {label} (radius {rm / 10:.1f} cm, {n} repeats)"
    return cm
