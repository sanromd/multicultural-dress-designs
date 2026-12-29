"""Build all generated outputs for every design and size.

Run:  python -m dressgen.build            (all designs)
      python -m dressgen.build D2          (one design)
Outputs go to designs/<slug>/ (see README.md for the folder map).
"""
from __future__ import annotations

import copy
import json
import math
import os
import re
import sys
from collections import defaultdict

import cairosvg
from shapely.geometry import Polygon
from shapely.affinity import scale as sscale, translate as stranslate
from shapely.ops import unary_union

from . import designs as DZ
from . import embroidery as E
from . import charts as C
from .pattern_out import sheet_svg, tile_pdf, a0_pdf, preview_png, pack, STYLE, MM, _esc
from .sizes import SIZES, ORDER

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SIZE_COLOURS = {"110": "#c01c28", "122": "#1a5fb4", "152": "#26a269"}


def out_dir(design, *sub):
    p = os.path.join(ROOT, "designs", DZ.DESIGNS[design]["slug"], *sub)
    os.makedirs(p, exist_ok=True)
    return p


# ------------------------------------------------------------------ patterns
def build_patterns(did):
    summary = {}
    for s in ORDER:
        sz = SIZES[s]
        ps = DZ.pieces(did, sz)
        title = f"{did} {DZ.DESIGNS[did]['title']} — sewing patterns"
        svg, W, H = sheet_svg(ps, title, f"{s} cm ({sz.us_label})", max_w=150)
        d = out_dir(did, "patterns", s)
        base = os.path.join(d, f"{did}_{s}_patterns")
        open(base + ".svg", "w").write(svg)
        rows, cols = tile_pdf(svg, W, H, base + "_A4_tiled.pdf", f"{did} size {s}")
        a0_pdf(svg, base + "_fullsize_plotter.pdf")
        preview_png(svg, base + "_preview.png", 1400)
        summary[s] = dict(sheet_cm=[round(W, 1), round(H, 1)], a4_tiles=[rows, cols],
                          pieces=[dict(code=p.code, name=p.name, cut=p.cut, fabric=p.fabric, note=p.note,
                                       bbox_cm=[round(v, 1) for v in p.bounds()]) for p in ps])
    build_nested(did)
    return summary


def build_nested(did):
    """All three sizes overlaid per piece (cutting lines), for checking the grade."""
    per = {s: {p.code: p for p in DZ.pieces(did, SIZES[s])} for s in ORDER}
    big = list(per["152"].values())
    placed, W, H = pack(big, max_w=160)
    body = []
    for p, ox, oy in placed:
        for s in ORDER:
            q = per[s].get(p.code)
            if q is None:
                continue
            pts = q.cut_outline()
            d = "M " + " L ".join(f"{(x+ox)*MM:.1f},{(y+oy+10)*MM:.1f}" for x, y in pts) + " Z"
            body.append(f'<path d="{d}" fill="none" stroke="{SIZE_COLOURS[s]}" stroke-width="0.6"/>')
        c = Polygon(p.outline()).representative_point()
        body.append(f'<text x="{(c.x+ox)*MM:.1f}" y="{(c.y+oy+10)*MM:.1f}" font-family="DejaVu Sans" font-size="8" text-anchor="middle">{_esc(p.code)}</text>')
    H += 12
    leg = "".join(f'<path d="M{20+i*140},60 L{60+i*140},60" stroke="{c}" stroke-width="1.5"/><text x="{65+i*140}" y="63" font-family="DejaVu Sans" font-size="9">size {s}</text>' for i, (s, c) in enumerate(SIZE_COLOURS.items()))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*MM:.0f}mm" height="{H*MM:.0f}mm" viewBox="0 0 {W*MM:.0f} {H*MM:.0f}">'
           f'<rect width="100%" height="100%" fill="white"/><text x="20" y="35" font-family="DejaVu Sans" font-size="14" font-weight="bold">{did} nested grade (cut lines) — 110 / 122 / 152</text>{leg}{"".join(body)}</svg>')
    d = out_dir(did, "patterns")
    open(os.path.join(d, f"{did}_nested_all_sizes.svg"), "w").write(svg)
    preview_png(svg, os.path.join(d, f"{did}_nested_all_sizes_preview.png"), 1400)


# ------------------------------------------------------------------ cutting layouts
def _copies(cut: str):
    m = re.search(r"Cut (\d+)", cut)
    return int(m.group(1)) if m else 1


def _unfold(p):
    poly = Polygon(p.cut_outline()).buffer(0)
    fold = [e for e in p.edges if e.fold]
    if fold and all(abs(x) < 1e-6 for x, _ in fold[0].pts):
        poly = unary_union([poly, sscale(poly, -1, 1, origin=(0, 0))])
    return poly


def _on_grain(p, poly):
    """Rotate a piece so its grain line runs along the fabric length (selvedge = y axis).
    Draft 1 laid the pieces as drafted, so the circle-skirt quarters (grain at 45°) and the
    bias strip were cut off grain. All pieces keep one direction (velvet nap)."""
    from shapely.affinity import rotate as srot
    if p.grain:
        (x0, y0), (x1, y1) = p.grain
        ang = math.degrees(math.atan2(y1 - y0, x1 - x0))
        poly = srot(poly, 90.0 - ang, origin="centroid")
    if "bias" in p.cut.lower():
        poly = srot(poly, 45.0, origin="centroid")
    return poly


def build_layouts(did, s="110"):
    from .placement import placements
    sz = SIZES[s]
    ps = DZ.pieces(did, sz)
    embroidered = {pl.piece for pl in placements(did, s, ps)}
    groups = defaultdict(list)
    for p in ps:
        poly = _on_grain(p, _unfold(p))
        if p.code in embroidered:
            # embroider on uncut fabric: reserve a 5 cm frame margin round the piece
            poly = poly.envelope.buffer(5.0, join_style=2)
        if p.code.endswith("-5") and "tab" in p.name.lower():
            n = int(round((sz.waist + 2.5) / (2.5 if sz.height < 140 else 3.0)))  # tabs overlap by half
            groups[p.fabric] += [poly] * n
            continue
        groups[p.fabric] += [poly] * _copies(p.cut)
    res = {}
    d = out_dir(did, "patterns", s)
    for fab, polys in groups.items():
        width = 150.0 if any(k in fab for k in ("linen", "wool")) else 140.0
        # shelf pack (rotate pieces wider than half the width so they lie across)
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
        length = y + sh + 1.0
        res[fab] = dict(width_cm=width, length_cm=round(length, 0), buy_m=round(math.ceil((length * 1.10) / 10) / 10, 1))
        svgw, svgh = width * 4, length * 4
        body = "".join('<path d="M ' + " L ".join(f"{a*4:.1f},{b*4:.1f}" for a, b in q.exterior.coords) + ' Z" fill="#e8e2d0" stroke="#333" stroke-width="0.6"/>' for q in placed if q.geom_type == "Polygon")
        body += "".join('<path d="M ' + " L ".join(f"{a*4:.1f},{b*4:.1f}" for a, b in g.exterior.coords) + ' Z" fill="#e8e2d0" stroke="#333" stroke-width="0.6"/>' for q in placed if q.geom_type == "MultiPolygon" for g in q.geoms)
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{svgw:.0f}" height="{svgh+30:.0f}" viewBox="0 -30 {svgw:.0f} {svgh+30:.0f}">'
               f'<rect y="-30" width="100%" height="100%" fill="white"/><rect width="{svgw}" height="{svgh}" fill="none" stroke="#1a5fb4" stroke-width="1.5"/>'
               f'<text x="4" y="-10" font-family="DejaVu Sans" font-size="14">{_esc(fab)} — width {width:.0f} cm, length {length:.0f} cm (estimate)</text>{body}</svg>')
        fn = re.sub(r"[^a-z0-9]+", "_", fab.lower()).strip("_")
        cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(d, f"layout_{fn}.png"), output_width=700)
        res[fab]["layout_png"] = f"layout_{fn}.png"
    return res


# ------------------------------------------------------------------ embroidery
STITCH_FABRIC = {
    "d1_skirt_band": "ivory_linen", "d2_sleeve_spray": "ivory_linen", "d2_gorset_spray": "black_velvet",
    "d3_huipil_field": "garnet_velvet", "d3_skirt_band": "garnet_velvet", "d3_holan_edge": "white_batiste",
    "d4_gorset_spray": "cobalt_velvet", "poblana_band": "ivory_lawn", "guarda_pampa": "wool_brown",
    "randa_collar_chart": "white_batiste",
}


def build_embroidery(did):
    from . import stitchart as ST
    from . import compositions as KK
    from . import placement as PL
    d = out_dir(did, "embroidery")
    bg = {"D1": "#f2ead8", "D2": "#161616", "D3": "#5a1022", "D4": "#22408f"}[did]
    manifest = []
    for key, kind, obj in DZ.embroidery_assets(did):
        base = os.path.join(d, key)
        fab = STITCH_FABRIC.get(key, "ivory_linen")
        if kind == "motif":
            back = bg
            if key in ("d1_skirt_band", "d2_sleeve_spray") or key.startswith("wianek"):
                back = "#f2ead8"
            if key == "d3_holan_edge":
                back = "#bfc7d5"
            pv = E.preview_svg(obj, background=back)
            open(base + "_colour_key.svg", "w").write(pv)
            ST.render_motif(obj, fab, ppmm=14.0, out_png=base + "_stitched.png")
            tr = E.transfer_svg(obj, obj.name)
            open(base + "_transfer_1to1.svg", "w").write(tr)
            cairosvg.svg2pdf(bytestring=tr.encode(), write_to=base + "_transfer_1to1.pdf")
            x0, y0, x1, y1 = obj.bounds()
            manifest.append(dict(key=key, kind=kind, name=obj.name, source=obj.source, fabric=fab,
                                 size_mm=[round(x1 - x0), round(y1 - y0)], threads=E.thread_table(obj)))
        elif kind == "chart":
            sv = C.chart_svg(obj)
            open(base + "_chart.svg", "w").write(sv)
            cairosvg.svg2pdf(bytestring=sv.encode(), write_to=base + "_chart.pdf")
            cairosvg.svg2png(bytestring=sv.encode(), write_to=base + "_chart.png", output_width=1800)
            ST.render_chart(obj, fab, ppmm=14.0, out_png=base + "_stitched.png",
                            stitch="darn" if key == "randa_collar_chart" else "cross")
            if key in DZ.DESIGNS[did]["machine"]:
                C.chart_to_machine(obj, base + "_machine_2mm")
            manifest.append(dict(key=key, kind=kind, name=obj["name"], source=obj["source"], note=obj["note"], fabric=fab,
                                 size_stitches=[len(obj["grid"][0]), len(obj["grid"])],
                                 threads=[(E.THREADS[t][1], t, E.T(t), "cross stitch" if key != "randa_collar_chart" else "darning (zurcido)")
                                          for t, _ in obj["key"].values()]))
        elif kind == "cutwork":
            sv = C.cutwork_svg(colors=("emerald", "#c8186f", "#22408f", "#e3701f"), n=4)
            open(base + "_appliqué_1to1.svg", "w").write(sv)
            cairosvg.svg2pdf(bytestring=sv.encode(), write_to=base + "_appliqué_1to1.pdf")
            cairosvg.svg2png(bytestring=sv.encode(), write_to=base + "_colour.png", scale=6)
            g, outer = C.cutwork_flag()
            tsv = (f'<svg xmlns="http://www.w3.org/2000/svg" width="70mm" height="85mm" viewBox="-5 -5 70 85"><rect x="-5" y="-5" width="70" height="85" fill="white"/>'
                   f'<path d="{C._poly_d(outer,0,0)}" fill="none" stroke="#111" stroke-width="0.3"/>'
                   + "".join(f'<path d="{C._poly_d(gg,0,0)}" fill="none" stroke="#a51d2d" stroke-width="0.25"/>' for gg in getattr(g, "geoms", [g]))
                   + '<text x="0" y="78" font-family="DejaVu Sans" font-size="3">Flag template 60 x 70 mm, 100 %. Black = outer cut; red = inner cut-outs. Add 3 mm turn-under or use fusible web + satin edge.</text></svg>')
            open(base + "_flag_template_1to1.svg", "w").write(tsv)
            cairosvg.svg2pdf(bytestring=tsv.encode(), write_to=base + "_flag_template_1to1.pdf")
            manifest.append(dict(key=key, kind=kind, name="Papel picado x wycinanki appliqué flags",
                                 source="Mexican papel picado and Polish wycinanki paper-cutting; original design",
                                 size_mm=[60, 70], threads=[]))
    # curved transfers for the D1 skirt band: one quarter per size, drawn on the arc
    if did == "D1":
        for s in ORDER:
            ps = DZ.pieces(did, SIZES[s])
            band = [p for p in ps if p.code == "D1-E"][0]
            r0 = math.hypot(*band.edge("inner").pts[0]); r1 = math.hypot(*band.edge("outer").pts[0])
            rm = (r0 + r1) / 2 * 10.0
            Lq = math.pi * rm / 2 - 20.0                      # leave 10 mm free at each seam
            n = max(1, round(Lq / 120.0))
            m = KK.d1_skirt_band(Lq, period=Lq / n)
            cm = KK.warp_to_arc(m.transformed(dx=10.0), rm)
            cm.name = f"D1 skirt band, curved quarter, size {s} (radius {rm / 10:.1f} cm, {n} repeats)"
            tr = E.transfer_svg(cm, cm.name, key_top=True)
            path = os.path.join(d, f"d1_skirt_band_quarter_{s}_transfer_1to1")
            open(path + ".svg", "w").write(tr)
            cairosvg.svg2pdf(bytestring=tr.encode(), write_to=path + ".pdf")
            # A4 tiles of the curved transfer (it is about 40 x 40 cm)
            vb = [float(v) for v in re.search(r'viewBox="([^"]+)"', tr).group(1).split()]
            inner = tr.split(">", 1)[1].rsplit("</svg>", 1)[0]
            wrapped = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{vb[2]:.1f}mm" height="{vb[3]:.1f}mm" viewBox="0 0 {vb[2]:.2f} {vb[3]:.2f}">'
                       f'<g transform="translate({-vb[0]:.2f},{-vb[1]:.2f})">{inner}</g></svg>')
            tile_pdf(wrapped, vb[2] / 10.0, vb[3] / 10.0, path.replace("_1to1", "_A4_tiled") + ".pdf", f"D1 curved band quarter, size {s}")
            if s == "110":
                ST.render_motif(cm, "ivory_linen", ppmm=5.0, out_png=os.path.join(d, "d1_skirt_band_quarter_110_stitched.png"))
    # placement diagrams and table for all sizes
    pdir = out_dir(did, "embroidery", "placement")
    table = []
    for s in ORDER:
        ps = DZ.pieces(did, SIZES[s])
        P = {p.code: p for p in ps}
        pls = PL.placements(did, s, ps)
        for pl in pls:
            table.append(dict(size=s, piece=pl.piece, piece_name=P[pl.piece].name, key=pl.key, scale=pl.scale,
                              fits=pl.fits, mirror=pl.mirror, anchor=pl.anchor, repeat=pl.repeat, note=pl.note,
                              bbox_cm=[round(v, 1) for v in pl.geom.bounds]))
        if s == "110":
            for code in sorted({pl.piece for pl in pls}):
                sv = PL.placement_svg([pl for pl in pls if pl.piece == code], P[code], f"{code} {P[code].name} — size 110", scale_px=14)
                cairosvg.svg2png(bytestring=sv.encode(), write_to=os.path.join(pdir, f"{did}_110_{code}_placement.png"))
    json.dump(table, open(os.path.join(pdir, "placements.json"), "w"), indent=1, ensure_ascii=False)
    json.dump(manifest, open(os.path.join(d, "manifest.json"), "w"), indent=1, ensure_ascii=False)
    return manifest


def main(argv):
    ids = argv[1:] or list(DZ.DESIGNS)
    report = {}
    for did in ids:
        print("building", did, flush=True)
        pat = build_patterns(did)
        lay = {s: build_layouts(did, s) for s in ORDER}
        emb = build_embroidery(did)
        report[did] = dict(patterns=pat, layouts=lay, embroidery=[m["key"] for m in emb])
        json.dump(report[did], open(os.path.join(out_dir(did), "build_report.json"), "w"), indent=1, ensure_ascii=False)
    return report


if __name__ == "__main__":
    main(sys.argv)
