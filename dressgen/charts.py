"""Counted charts: cross-stitch bands and the randa-style filet chart, plus appliqué
cut-work borders. Charts are written as SVG (and PDF via cairosvg). Cross-stitch charts
are also written as machine embroidery files (DST, PES) through pyembroidery.

Grid symbols: each cell holds a palette key (one character). '.' = empty (ground).
"""
from __future__ import annotations

import math
from typing import Dict, List

import numpy as np

from .embroidery import THREADS, T

# --------------------------------------------------------------------------- guarda pampa
def guarda_pampa(repeats=6, block=2) -> Dict:
    """Pampa poncho border ("guarda pampa"): chain of stepped diamonds (cruz escalonada)
    in undyed cream on a dark ground, framed by thin red lines.

    Drawn after a 20th-century Pampean poncho, Museo de Arte Popular José Hernández,
    Buenos Aires (Google Arts & Culture, asset 'Pampean Poncho, white with dark brown and
    red ornaments'): dark band, cream stepped diamonds touching point to point, red edge
    stripes. Original geometry; stitch-for-stitch the poncho is ikat-woven, not embroidered.
    Stepped edges use 2 x 2 stitch blocks to keep the woven 'staircase' look.
    """
    period = 10
    hb = 11                                  # band height in blocks (1 dark margin row top/bottom)
    cy = hb // 2
    rows = []
    for by in range(hb):
        row = ""
        for bx in range(period * repeats + 1):
            cx = (bx // period) * period + period // 2
            dx, dy = abs(bx - cx), abs(by - cy)
            d = dx + dy
            ch = "d"
            if d == 4 or d == 5:          # bold stepped diamond outline (2 blocks thick)
                ch = "c"
            if d <= 1:                      # stepped cross at the centre
                ch = "c"
            if dy == 0 and dx >= 4:         # link bar joining the diamonds point to point
                ch = "c"
            if by in (0, hb - 1):
                ch = "d"
            row += ch
        rows.append(row)
    # upscale blocks to stitches
    grid = []
    for r in rows:
        line = "".join(ch * block for ch in r)
        for _ in range(block):
            grid.append(line)
    W = len(grid[0])
    edge = ["r" * W, "d" * W]
    grid = ["d" * W] + edge[::-1] + grid + edge + ["d" * W]
    return dict(name="Guarda pampa band", grid=grid,
                key={"d": ("brown", "cross"), "c": ("ecru", "cross"), "r": ("red", "cross")},
                source="Pampean poncho, Museo de Arte Popular José Hernández (Buenos Aires), 20th c.",
                note="Repeat length 20 stitches. On 14-count Aida / waste canvas: 3.6 cm per repeat, band 4.7 cm high.")


# --------------------------------------------------------------------------- poblana bead band
def poblana_band(repeats=8) -> Dict:
    """Bead-band chart in the manner of china poblana blouse 'chaquira' (seed-bead)
    embroidery: a stepped zigzag framing eight-petal rosettes. Worked here as cross stitch
    (or with 2 mm seed beads, one bead per cell — see safety note: beads only for 7T/12T).
    Original geometry; the china poblana blouse uses geometric and floral bead bands
    (Wikipedia 'China poblana', citing museum sources)."""
    rose = ["...pp...",
            "..pPPp..",
            ".pPyyPp.",
            "pPyooyPp",
            "pPyooyPp",
            ".pPyyPp.",
            "..pPPp..",
            "...pp..."]
    period = 12
    H = 14
    grid = []
    for y in range(H):
        row = ""
        for x in range(period * repeats):
            px = x % period
            ch = "."
            if y in (0, H - 1):
                ch = "g"
            elif y in (1, H - 2):
                ch = "."
            else:
                yy = y - 3
                # rosette
                if 0 <= yy < 8 and 2 <= px < 10:
                    ch = rose[yy][px - 2]
                # zigzag in the gaps
                # small diamond between rosettes
                gx = px if px < 6 else px - period
                if abs(gx + 0.5) + abs(y - 6.5) <= 2.0 and px in (10, 11, 0, 1):
                    ch = "b"
            row += ch
        grid.append(row)
    # alternate rosette colours: odd repeats use the second colour set
    out = []
    for y, row in enumerate(grid):
        r = ""
        for x, ch in enumerate(row):
            if (x // period) % 2 == 1:
                ch = {"p": "q", "P": "Q"}.get(ch, ch)
            r += ch
        out.append(r)
    return dict(name="Poblana bead band", grid=out,
                key={"p": ("rosa_mx", "cross"), "P": ("red", "cross"), "q": ("blue", "cross"), "Q": ("celeste", "cross"),
                     "y": ("yellow", "cross"), "o": ("orange_dk", "cross"), "g": ("green", "cross"), "b": ("green_md", "cross")},
                source="China poblana blouse bead bands (geometric + floral), recreated as counted work",
                note="Repeat 12 stitches; on 14-count waste canvas 2.2 cm per repeat, band 2.5 cm high.")


# --------------------------------------------------------------------------- randa-style filet
def randa_collar_chart() -> Dict:
    """Filet chart for a randa-style collar edge. Randa (El Cercado, Monteros, Tucumán) is
    a needle lace worked on a hand-knotted mesh; motifs are needle-woven into the mesh
    squares (La Nación / Tiempo Argentino interviews with A. Mizrahi; Ente Cultural de
    Tucumán heritage declaration 2015). This chart only says which mesh squares are
    filled ('F' darned fill, 'S' spider/rosette fill) and which stay open ('.').
    Recommendation: commission the real lace from El Cercado randeras."""
    star = ["....F....",
            "...FFF...",
            "F..FSF..F",
            ".FFSSSFF.",
            "FFSS.SSFF",
            ".FFSSSFF.",
            "F..FSF..F",
            "...FFF...",
            "....F...."]
    W, H = 64, 13
    grid = [["." for _ in range(W)] for _ in range(H)]
    for k in range(6):
        x0 = 2 + k * 10 + (1 if k % 2 else 0)
        for y in range(9):
            for x in range(9):
                if star[y][x] != "." and 0 <= x0 + x < W:
                    grid[2 + y][x0 + x] = star[y][x]
    for x in range(W):
        grid[0][x] = "F"
        if x % 4 in (0, 1):
            grid[12][x] = "F"
        if x % 10 == 7:
            grid[6][x] = "S"
    return dict(name="Randa-style filet collar edge", grid=["".join(r) for r in grid],
                key={"F": ("white", "cross"), "S": ("ecru", "cross")},
                source="Randa of El Cercado, Monteros, Tucumán (needle lace on knotted mesh)",
                note="Mesh square ~2 mm. F = darned (zurcido) square, S = spider/rosette square, . = open mesh.",
                filet=True)


# --------------------------------------------------------------------------- renderers
def chart_svg(ch: Dict, cell=3.0, title=None) -> str:
    grid = ch["grid"]
    H, W = len(grid), len(grid[0])
    key = ch["key"]
    pad = 10
    legend_h = 8 + 5 * len(key)
    Wpx, Hpx = W * cell + 2 * pad, H * cell + 2 * pad + legend_h + 10
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wpx}mm" height="{Hpx}mm" viewBox="0 0 {Wpx} {Hpx}">',
           f'<rect width="100%" height="100%" fill="white"/>',
           f'<text x="{pad}" y="7" font-family="DejaVu Sans" font-size="4" font-weight="bold">{title or ch["name"]}</text>']
    oy = 10
    filet = ch.get("filet", False)
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            X, Y = pad + x * cell, oy + y * cell
            if c in key:
                th, _ = key[c]
                if filet:
                    if c == "F":
                        out.append(f'<rect x="{X}" y="{Y}" width="{cell}" height="{cell}" fill="#444"/>')
                    else:
                        out.append(f'<circle cx="{X+cell/2}" cy="{Y+cell/2}" r="{cell*0.38}" fill="none" stroke="#444" stroke-width="0.5"/>'
                                   f'<path d="M{X},{Y} L{X+cell},{Y+cell} M{X+cell},{Y} L{X},{Y+cell}" stroke="#444" stroke-width="0.3"/>')
                else:
                    out.append(f'<rect x="{X}" y="{Y}" width="{cell}" height="{cell}" fill="{T(th)}"/>')
                    sym = c
                    lum = _lum(T(th))
                    out.append(f'<text x="{X+cell/2}" y="{Y+cell*0.72}" font-family="DejaVu Sans Mono" font-size="{cell*0.62}" text-anchor="middle" fill="{"#000" if lum>0.5 else "#fff"}">{sym}</text>')
    for x in range(W + 1):
        w = 0.35 if x % 10 == 0 else 0.1
        out.append(f'<line x1="{pad+x*cell}" y1="{oy}" x2="{pad+x*cell}" y2="{oy+H*cell}" stroke="#555" stroke-width="{w}"/>')
    for y in range(H + 1):
        w = 0.35 if y % 10 == 0 else 0.1
        out.append(f'<line x1="{pad}" y1="{oy+y*cell}" x2="{pad+W*cell}" y2="{oy+y*cell}" stroke="#555" stroke-width="{w}"/>')
    ly = oy + H * cell + 8
    out.append(f'<text x="{pad}" y="{ly}" font-family="DejaVu Sans" font-size="3">{ch.get("note","")}</text>')
    for i, (c, (th, st)) in enumerate(key.items()):
        y = ly + 5 * (i + 1)
        out.append(f'<rect x="{pad}" y="{y-3}" width="4" height="4" fill="{T(th)}" stroke="#333" stroke-width="0.2"/>'
                   f'<text x="{pad+6}" y="{y}" font-family="DejaVu Sans" font-size="3">{c} = DMC {THREADS[th][1]} ({th.replace("_"," ")}){" — filet fill" if filet else ""}</text>')
    out.append(f'<text x="{pad}" y="{ly + 5*(len(key)+1) + 2}" font-family="DejaVu Sans" font-size="2.6">Source: {ch.get("source","")}. Thick grid lines every 10 stitches.</text>')
    out.append("</svg>")
    return "".join(out)


def _lum(h):
    h = h.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return 0.299 * r + 0.587 * g + 0.114 * b


def chart_to_machine(ch: Dict, out_base: str, pitch_mm=2.0):
    """Write a counted chart as a machine cross-stitch file (DST + PES).
    pitch_mm = size of one cross. Colours are stitched one block at a time, row by row."""
    import pyembroidery as pe
    pat = pe.EmbPattern()
    grid = ch["grid"]
    H = len(grid)
    for c, (th, _) in ch["key"].items():
        hexcol = T(th)
        cells = [(x, y) for y, row in enumerate(grid) for x, v in enumerate(row) if v == c]
        if not cells:
            continue
        pat.add_thread(pe.EmbThread(hexcol))
        first = True
        for y in range(H):
            xs = sorted(x for x, yy in cells if yy == y)
            if not xs:
                continue
            u = 10 * pitch_mm  # pyembroidery units = 0.1 mm
            for x in (xs if y % 2 == 0 else reversed(xs)):
                X, Y = x * u, y * u
                if first:
                    pat.add_stitch_absolute(pe.JUMP, X, Y)
                    first = False
                else:
                    pat.add_stitch_absolute(pe.JUMP, X, Y)
                pat.add_stitch_absolute(pe.STITCH, X, Y)
                pat.add_stitch_absolute(pe.STITCH, X + u, Y + u)
                pat.add_stitch_absolute(pe.STITCH, X + u, Y)
                pat.add_stitch_absolute(pe.STITCH, X, Y + u)
        pat.add_command(pe.COLOR_CHANGE)
    pat.add_command(pe.END)
    pe.write_dst(pat, out_base + ".dst")
    pe.write_pes(pat, out_base + ".pes")
    return out_base


# --------------------------------------------------------------------------- cut-work appliqué
def cutwork_flag(w=60.0, h=70.0, variant=0):
    """One appliqué 'flag' that joins papel picado (Mexico, cut tissue paper banners) and
    wycinanki (Poland, symmetric paper cuts): a flag with a scalloped lower edge and a
    mirror-symmetric cut-out tree of life with birds-and-flowers in the wycinanki manner.
    Original design. Returns shapely geometry in mm (y down)."""
    from shapely.geometry import Polygon, Point, box
    from shapely.affinity import scale as sscale, rotate as srot, translate
    from shapely.ops import unary_union
    # flag with scalloped bottom
    sc = 6
    pts = [(0, 0), (w, 0), (w, h * 0.86)]
    for i in range(sc):
        x0 = w - i * w / sc
        for t in np.linspace(0, 1, 9)[1:]:
            pts.append((x0 - t * w / sc, h * 0.86 + math.sin(math.pi * t) * h * 0.06))
    pts.append((0, h * 0.86))
    flag = Polygon(pts)
    cuts = []
    cx = w / 2
    # trunk + central lily (leluja-like) cut, mirrored
    cuts.append(box(cx - 1.2, h * 0.38, cx + 1.2, h * 0.78))
    lily = Polygon([(cx, h * 0.10), (cx + 4, h * 0.2), (cx + 2.2, h * 0.3), (cx, h * 0.26), (cx - 2.2, h * 0.3), (cx - 4, h * 0.2)])
    cuts.append(lily)
    for side in (-1, 1):
        # branches with teardrop leaves (mirror symmetric)
        for k, yy in enumerate((0.42, 0.56, 0.70)):
            leaf = sscale(Point(0, 0).buffer(1.0, 16), 7.5 - k, 2.4)
            leaf = srot(leaf, -28 * side + (8 * k * side), origin=(0, 0))
            leaf = translate(leaf, cx + side * (7.5 - k), h * yy)
            cuts.append(leaf)
        # bird (wycinanki kogutek simplified): body ellipse + tail triangle
        rc = (cx + side * 17, h * 0.27)
        for k in range(6):
            pet = sscale(Point(0, 0).buffer(1.0, 12), 3.0, 1.3)
            pet = translate(pet, 3.2, 0)
            pet = srot(pet, 60 * k, origin=(0, 0))
            cuts.append(translate(pet, *rc))
        # papel picado corner rosettes
        for (px, py) in ((6, 7), (w - 6, 7)):
            cuts.append(Point(px, py).buffer(2.4, 12))
        cuts.append(Point(cx + side * 14, h * 0.62).buffer(2.0, 12))
    # small round holes along the scallops (papel picado punches)
    for i in range(sc):
        cuts.append(Point(w * (i + 0.5) / sc, h * 0.84).buffer(1.1, 10))
    cut_union = unary_union(cuts)
    return flag.difference(cut_union), flag


def cutwork_svg(colors=("emerald", "#c8186f", "#2f4fa3", "#e3701f"), n=4, w=60.0, h=70.0, gap=4.0, bg="#f2ead8"):
    """Strip of n flags with a cord line; returns SVG (1:1 mm)."""
    pal = {"emerald": "#1e7b4a"}
    W = n * (w + gap) + gap
    H = h + 16
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}mm" height="{H}mm" viewBox="0 0 {W} {H}"><rect width="100%" height="100%" fill="{bg}"/>',
           f'<path d="M0,8 Q{W/2},14 {W},8" stroke="#3b2416" stroke-width="1.0" fill="none"/>']
    for i in range(n):
        g, _ = cutwork_flag(w, h, i)
        col = pal.get(colors[i % len(colors)], colors[i % len(colors)])
        x0 = gap + i * (w + gap)
        for geom in getattr(g, "geoms", [g]):
            d = _poly_d(geom, x0, 10)
            out.append(f'<path d="{d}" fill="{col}" fill-rule="evenodd" stroke="#00000055" stroke-width="0.3"/>')
    out.append("</svg>")
    return "".join(out)


def _poly_d(poly, dx, dy):
    def ring(c):
        return "M " + " L ".join(f"{x+dx:.2f},{y+dy:.2f}" for x, y in c) + " Z"
    return " ".join([ring(poly.exterior.coords)] + [ring(i.coords) for i in poly.interiors])
