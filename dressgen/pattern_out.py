"""Write pattern pieces as full-scale SVG (mm), tiled A4 PDF, and A0 plotter PDF.

Line conventions (printed in the legend):
  solid thick  = cutting line (includes seam allowance)
  dashed thin  = sewing (stitching) line
  dash-dot     = fold line / place on fold
  dotted       = placement lines (embroidery, pockets, lace)
  arrow        = straight grain
  short ticks  = notches (match points)
"""
from __future__ import annotations

import io
import math
from typing import List, Tuple

from shapely.geometry import Polygon

from .geom import Piece, point_at, polylen, sa_summary

MM = 10.0  # cm -> mm

STYLE = """
.cut{fill:none;stroke:#111;stroke-width:0.6}
.sew{fill:none;stroke:#444;stroke-width:0.3;stroke-dasharray:3,2}
.fold{fill:none;stroke:#1a5fb4;stroke-width:0.5;stroke-dasharray:8,2,1.5,2}
.place{fill:none;stroke:#a51d2d;stroke-width:0.35;stroke-dasharray:1,1.5}
.gather{fill:none;stroke:#26a269;stroke-width:0.35;stroke-dasharray:4,1,1,1}
.grain{fill:none;stroke:#111;stroke-width:0.4}
.notch{stroke:#111;stroke-width:0.5}
.adjust{fill:none;stroke:#7a4b00;stroke-width:0.35}
.lbl{font-family:'DejaVu Sans',sans-serif;fill:#111}
.small{font-family:'DejaVu Sans',sans-serif;fill:#333}
.fill{fill:#f6f2e8}
"""


def _p(pt, ox=0.0, oy=0.0):
    return (pt[0] + ox) * MM, (pt[1] + oy) * MM


def _path(pts, ox, oy, close=False):
    s = "M " + " L ".join(f"{_p(q, ox, oy)[0]:.2f},{_p(q, ox, oy)[1]:.2f}" for q in pts)
    return s + (" Z" if close else "")


def piece_svg(piece: Piece, ox: float, oy: float, size_label: str) -> str:
    out = []
    cut = piece.cut_outline()
    out.append(f'<path class="cut fill" d="{_path(cut, ox, oy, True)}"/>')
    for e in piece.edges:
        cls = "fold" if e.fold else "sew"
        out.append(f'<path class="{cls}" d="{_path(e.pts, ox, oy)}"/>')
        if e.fold:
            # fold bracket text
            mid, tg = point_at(e.pts, polylen(e.pts) / 2)
            ang = math.degrees(math.atan2(tg[1], tg[0]))
            x, y = _p(mid, ox, oy)
            out.append(f'<text class="small" font-size="5" transform="translate({x:.1f},{y:.1f}) rotate({ang:.1f}) translate(0,-3)" text-anchor="middle">PLACE ON FOLD</text>')
        L = polylen(e.pts)
        for d in e.notches:
            q, tg = point_at(e.pts, min(max(d, 0), L))
            nx, ny = tg[1], -tg[0]  # normal (one side); draw across the allowance both ways
            sa = max(e.sa, 0.6)
            a = (q[0] - nx * sa, q[1] - ny * sa)
            b = (q[0] + nx * sa, q[1] + ny * sa)
            out.append(f'<path class="notch" d="{_path([a, b], ox, oy)}"/>')
    for style, pts in piece.lines:
        out.append(f'<path class="{style}" d="{_path(pts, ox, oy)}"/>')
    if piece.grain:
        a, b = piece.grain
        out.append(f'<path class="grain" d="{_path([a, b], ox, oy)}"/>')
        for tip, base in ((b, a), (a, b)):
            ang = math.atan2(tip[1] - base[1], tip[0] - base[0])
            h = 0.8
            l = (tip[0] - h * math.cos(ang - 0.4), tip[1] - h * math.sin(ang - 0.4))
            r = (tip[0] - h * math.cos(ang + 0.4), tip[1] - h * math.sin(ang + 0.4))
            out.append(f'<path class="grain" d="{_path([l, tip, r], ox, oy)}"/>')
    for kind, q in piece.marks:
        x, y = _p(q, ox, oy)
        if kind == "button":
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3" class="cut"/><path class="cut" d="M{x-4:.1f},{y:.1f} L{x+4:.1f},{y:.1f} M{x:.1f},{y-4:.1f} L{x:.1f},{y+4:.1f}"/>')
        elif kind == "buttonhole":
            out.append(f'<path class="cut" d="M{x-6:.1f},{y:.1f} L{x+6:.1f},{y:.1f}"/>')
        elif kind == "hook":
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.6" class="cut"/><text class="small" x="{x+2.5:.1f}" y="{y+1.5:.1f}" font-size="3.5">hook</text>')
        else:
            out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="1.5" fill="#111"/>')
    # label block near centroid
    poly = Polygon(piece.outline())
    c = poly.representative_point()
    cx, cy = _p((c.x, c.y), ox, oy)
    lines = [f"{piece.code}  {piece.name}", f"Size {size_label}", piece.cut, f"Fabric: {piece.fabric}", sa_summary(piece)]
    if piece.note:
        lines.append(piece.note)
    bx0, by0, bx1, by1 = poly.bounds
    wmm = (bx1 - bx0) * MM * 0.85
    longest = max(len(t) for t in lines)
    fs = max(2.5, min(8.0, math.sqrt(poly.area) * 0.3, wmm / (0.58 * longest)))
    for i, t in enumerate(lines):
        w = "bold" if i == 0 else "normal"
        out.append(f'<text class="lbl" x="{cx:.1f}" y="{cy + (i - 1) * fs * 1.25:.1f}" font-size="{fs:.1f}" font-weight="{w}" text-anchor="middle">{_esc(t)}</text>')
    for t, q, s in piece.labels:
        x, y = _p(q, ox, oy)
        out.append(f'<text class="small" x="{x:.1f}" y="{y:.1f}" font-size="{s*MM:.1f}" text-anchor="middle">{_esc(t)}</text>')
    return "\n".join(out)


def _esc(t):
    return t.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def pack(pieces: List[Piece], max_w=110.0, gap=2.0):
    """Simple shelf packing (cm). Returns [(piece, ox, oy)], width, height."""
    placed = []
    x = y = shelf_h = 0.0
    W = 0.0
    order = sorted(pieces, key=lambda p: -(p.bounds()[3] - p.bounds()[1]))
    for p in order:
        x0, y0, x1, y1 = p.bounds()
        w, h = x1 - x0, y1 - y0
        if x > 0 and x + w > max_w:
            x = 0.0
            y += shelf_h + gap
            shelf_h = 0.0
        placed.append((p, x - x0 + gap, y - y0 + gap))
        x += w + gap
        shelf_h = max(shelf_h, h)
        W = max(W, x)
    return placed, W + gap, y + shelf_h + 2 * gap


def legend_svg(x, y):
    items = [("cut", "Cutting line (seam allowance included)"), ("sew", "Sewing line"),
             ("fold", "Fold line / place on fold"), ("place", "Placement line (embroidery, lace)"),
             ("gather", "Gather between marks"), ("grain", "Straight grain arrow"),
             ("adjust", "Lengthen / shorten line"), ("notch", "Notch: match point")]
    out = [f'<g transform="translate({x*MM:.1f},{y*MM:.1f})">']
    for i, (c, t) in enumerate(items):
        yy = i * 8
        out.append(f'<path class="{c}" d="M0,{yy} L18,{yy}"/><text class="small" x="22" y="{yy+2}" font-size="5">{t}</text>')
    out.append('</g>')
    return "\n".join(out)


def test_square(x, y):
    X, Y = x * MM, y * MM
    return (f'<rect x="{X}" y="{Y}" width="100" height="100" fill="none" stroke="#111" stroke-width="0.5"/>'
            f'<text class="small" x="{X+50}" y="{Y+50}" font-size="6" text-anchor="middle">10 cm x 10 cm</text>'
            f'<text class="small" x="{X+50}" y="{Y+58}" font-size="4" text-anchor="middle">Measure after printing (scale 100 %)</text>')


def sheet_svg(pieces: List[Piece], title: str, size_label: str, max_w=110.0) -> Tuple[str, float, float]:
    placed, W, H = pack(pieces, max_w=max_w)
    H += 14 if W > 75 else 20  # header
    body = [piece_svg(p, ox, oy + (14 if W > 75 else 20), size_label) for p, ox, oy in placed]
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*MM:.1f}mm" height="{H*MM:.1f}mm" '
           f'viewBox="0 0 {W*MM:.1f} {H*MM:.1f}"><style>{STYLE}</style>'
           f'<rect width="100%" height="100%" fill="white"/>'
           f'<text class="lbl" x="20" y="40" font-size="14" font-weight="bold">{_esc(title)} — size {size_label}</text>'
           + legend_svg(W - 30 if W > 75 else 2, 2 if W > 75 else 6) + "\n".join(body) + '</svg>')
    return svg, W, H


def tile_pdf(svg: str, W: float, H: float, out_pdf: str, title: str):
    """Split a full-scale sheet into A4 portrait tiles with 1 cm overlap and assembly marks."""
    import cairosvg
    from pypdf import PdfReader, PdfWriter
    pw, ph = 21.0, 29.7
    m = 1.0          # printer margin cm
    ov = 1.0         # overlap cm
    sw, sh = pw - 2 * m, ph - 2 * m - 1.2   # printable window (1.2 cm footer)
    stepx, stepy = sw - ov, sh - ov
    cols = max(1, math.ceil((W - ov) / stepx))
    rows = max(1, math.ceil((H - ov) / stepy))
    inner = svg.split(">", 1)[1].rsplit("</svg>", 1)[0]
    writer = PdfWriter()
    for r in range(rows):
        for c in range(cols):
            x0, y0 = c * stepx, r * stepy
            tag = f"{chr(65 + r)}{c + 1}"
            page = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{pw*MM}mm" height="{ph*MM}mm" viewBox="0 0 {pw*MM} {ph*MM}">'
                    f'<style>{STYLE}</style><rect width="100%" height="100%" fill="white"/>'
                    f'<svg x="{m*MM}" y="{m*MM}" width="{sw*MM}" height="{sh*MM}" viewBox="{x0*MM} {y0*MM} {sw*MM} {sh*MM}" overflow="hidden">{inner}</svg>'
                    f'<rect x="{m*MM}" y="{m*MM}" width="{sw*MM}" height="{sh*MM}" fill="none" stroke="#888" stroke-width="0.3"/>'
                    # overlap guides
                    f'<path d="M{(m+sw-ov)*MM},{m*MM} L{(m+sw-ov)*MM},{(m+sh)*MM}" stroke="#bbb" stroke-width="0.3" stroke-dasharray="2,2"/>'
                    f'<path d="M{m*MM},{(m+sh-ov)*MM} L{(m+sw)*MM},{(m+sh-ov)*MM}" stroke="#bbb" stroke-width="0.3" stroke-dasharray="2,2"/>'
                    f'<text class="lbl" x="{m*MM}" y="{(ph-m-0.3)*MM}" font-size="5">{_esc(title)} | tile {tag} (row {chr(65+r)}, column {c+1}) of {chr(64+rows)}{cols} | overlap 1 cm: tape the dashed grey line over the next tile edge</text>')
            if r == 0 and c == 0:
                page += (f'<g transform="translate({(m+0.5)*MM},{(m+sh-12)*MM})">'
                         f'<rect width="100" height="100" fill="white" stroke="#111" stroke-width="0.6"/>'
                         f'<text class="lbl" x="50" y="48" font-size="7" text-anchor="middle">10 cm test square</text>'
                         f'<text class="small" x="50" y="58" font-size="4.5" text-anchor="middle">Print at 100 % / actual size</text></g>')
            page += "</svg>"
            pdf = cairosvg.svg2pdf(bytestring=page.encode())
            writer.add_page(PdfReader(io.BytesIO(pdf)).pages[0])
    with open(out_pdf, "wb") as fh:
        writer.write(fh)
    return rows, cols


def a0_pdf(svg: str, out_pdf: str):
    import cairosvg
    cairosvg.svg2pdf(bytestring=svg.encode(), write_to=out_pdf)


def preview_png(svg: str, out_png: str, width_px=1600):
    import cairosvg
    cairosvg.svg2png(bytestring=svg.encode(), write_to=out_png, output_width=width_px)
