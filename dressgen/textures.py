"""Texture assets for the Blender renders (RGBA PNG, transparent where there is no thread).

Physical scale is kept: every PNG has a known size in mm (written to textures.json), so
the Blender script maps it at true size on the garment.
"""
from __future__ import annotations

import json
import math
import os

import cairosvg

from . import embroidery as E
from . import charts as C
from . import compositions as K
from .designs import DESIGNS, D2_STRIPES, PALETTE

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PXMM = 10  # pixels per mm


def _motif_png(m, path):
    svg = E.preview_svg(m, background="none", fabric_texture=False, pad=1.0)
    svg = svg.replace('fill="none"/>', 'fill-opacity="0"/>', 1)
    x0, y0, x1, y1 = m.bounds()
    w, h = (x1 - x0 + 2), (y1 - y0 + 2)
    cairosvg.svg2png(bytestring=svg.encode(), write_to=path, output_width=int(w * PXMM))
    return [round(w, 1), round(h, 1)]


def _chart_png(ch, path, pitch=1.8):
    """Cross-stitch look: each cell is an X of two thread strokes (transparent ground cells
    where the chart holds '.')."""
    grid = ch["grid"]
    H, W = len(grid), len(grid[0])
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*pitch}mm" height="{H*pitch}mm" viewBox="0 0 {W*pitch} {H*pitch}">']
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c not in ch["key"]:
                continue
            col = E.T(ch["key"][c][0])
            X, Y = x * pitch, y * pitch
            if ch.get("filet"):
                out.append(f'<rect x="{X+0.15}" y="{Y+0.15}" width="{pitch-0.3}" height="{pitch-0.3}" fill="{col}"/>')
                continue
            sh = E._shade(col, 0.25)
            out.append(f'<path d="M{X+0.15},{Y+0.15} L{X+pitch-0.15},{Y+pitch-0.15}" stroke="{col}" stroke-width="{pitch*0.42}" stroke-linecap="round"/>'
                       f'<path d="M{X+pitch-0.15},{Y+0.15} L{X+0.15},{Y+pitch-0.15}" stroke="{sh}" stroke-width="{pitch*0.42}" stroke-linecap="round"/>')
    out.append("</svg>")
    cairosvg.svg2png(bytestring="".join(out).encode(), write_to=path, output_width=int(W * pitch * PXMM))
    return [round(W * pitch, 1), round(H * pitch, 1)]


def _stripes_png(path, height_mm=40):
    total = sum(w for _, w in D2_STRIPES)
    x = 0
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{total}mm" height="{height_mm}mm" viewBox="0 0 {total} {height_mm}">']
    for name, w in D2_STRIPES:
        out.append(f'<rect x="{x}" y="0" width="{w}" height="{height_mm}" fill="{PALETTE[name][0]}"/>')
        # woven twill hint
        for k in range(int(w * 2)):
            out.append(f'<path d="M{x + k*0.5},0 L{x + k*0.5},{height_mm}" stroke="#000" stroke-opacity="0.06" stroke-width="0.12"/>')
        x += w
    out.append("</svg>")
    cairosvg.svg2png(bytestring="".join(out).encode(), write_to=path, output_width=int(total * PXMM))
    return [total, height_mm]


def _flags_png(path, n=1, w=90.0, h=100.0):
    cols = ["#1e7b4a", "#c8186f", "#22408f", "#e3701f", "#a4161a"]
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w*5+20}mm" height="{h+14}mm" viewBox="0 0 {w*5+20} {h+14}">',
           f'<path d="M0,6 Q{(w*5+20)/2},12 {w*5+20},6" stroke="#3b2416" stroke-width="1.6" fill="none"/>']
    for i in range(5):
        g, _ = C.cutwork_flag(w, h)
        for geom in getattr(g, "geoms", [g]):
            out.append(f'<path d="{C._poly_d(geom, 2 + i*(w+4), 8)}" fill="{cols[i]}" fill-rule="evenodd" stroke="#00000044" stroke-width="0.5"/>')
    out.append("</svg>")
    cairosvg.svg2png(bytestring="".join(out).encode(), write_to=path, output_width=int((w * 5 + 20) * PXMM / 2))
    return [w * 5 + 20, h + 14]


def _lace_png(path, w=24.0, h=30.0):
    """Generic cotton lace edge (for petticoat hems and cuffs): scallops + mesh + small holes."""
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}">']
    out.append(f'<path d="M0,0 L{w},0 L{w},{h*0.7} Q{w*0.75},{h} {w/2},{h*0.78} Q{w*0.25},{h} 0,{h*0.7} Z" fill="#fbfaf5" fill-opacity="0.92"/>')
    for i in range(6):
        for j in range(8):
            out.append(f'<circle cx="{(i+0.5)*w/6}" cy="{(j+0.5)*h*0.7/8}" r="0.7" fill="#000" fill-opacity="0.55"/>')
    out.append(f'<circle cx="{w/2}" cy="{h*0.45}" r="{w*0.16}" fill="none" stroke="#e8e4d8" stroke-width="1.2"/>')
    out.append("</svg>")
    cairosvg.svg2png(bytestring="".join(out).encode(), write_to=path, output_width=int(w * PXMM))
    return [w, h]


def build(did):
    d = os.path.join(ROOT, "designs", DESIGNS[did]["slug"], "renders", "tex")
    os.makedirs(d, exist_ok=True)
    meta = {}
    def add(key, size):
        meta[key] = dict(file=key + ".png", size_mm=size)
    add("lace", _lace_png(os.path.join(d, "lace.png")))
    if did == "D1":
        add("skirt_band", _motif_png(K.d1_skirt_band(120.0), os.path.join(d, "skirt_band.png")))
        add("poblana_band", _chart_png(C.poblana_band(2), os.path.join(d, "poblana_band.png"), pitch=1.8))
        add("randa", _chart_png(C.randa_collar_chart(), os.path.join(d, "randa.png"), pitch=1.2))
    elif did == "D2":
        add("stripes", _stripes_png(os.path.join(d, "stripes.png")))
        add("guarda", _chart_png(C.guarda_pampa(1), os.path.join(d, "guarda.png"), pitch=1.8))
        add("sleeve_spray", _motif_png(K.d2_sleeve_spray(), os.path.join(d, "sleeve_spray.png")))
        add("gorset_spray", _motif_png(K.d2_gorset_spray(), os.path.join(d, "gorset_spray.png")))
    elif did == "D3":
        add("huipil_field", _motif_png(K.d3_huipil_field(), os.path.join(d, "huipil_field.png")))
        add("skirt_band", _motif_png(K.d3_skirt_band(180.0), os.path.join(d, "skirt_band.png")))
        add("holan_edge", _motif_png(K.d3_holan_edge(48.0), os.path.join(d, "holan_edge.png")))
    elif did == "D4":
        add("gorset_spray", _motif_png(K.d4_gorset_spray(), os.path.join(d, "gorset_spray.png")))
        add("flags", _flags_png(os.path.join(d, "flags.png")))
        add("randa", _chart_png(C.randa_collar_chart(), os.path.join(d, "randa.png"), pitch=1.2))
    # wianek flowers, each its own PNG
    flowers = {"poppy": E.poppy((0, 0), 16), "cornflower": E.cornflower((0, 0), 12), "dahlia": E.dahlia((0, 0), 16),
               "cempasuchil": E.cempasuchil((0, 0), 13), "ceibo": E.ceibo_flower((0, 0), -90, 1.2),
               "lowicz_rose": E.lowicz_rose((0, 0), 15), "tehuana_rose": E.tehuana_rose((0, 0), 18)}
    for k, m in flowers.items():
        add("flower_" + k, _motif_png(m, os.path.join(d, f"flower_{k}.png")))
    json.dump(meta, open(os.path.join(d, "textures.json"), "w"), indent=1)
    return meta


if __name__ == "__main__":
    import sys
    for did in (sys.argv[1:] or list(DESIGNS)):
        print(did, build(did))
