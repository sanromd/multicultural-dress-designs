"""Pattern generation for the web app (runs in the browser under Pyodide, and in CPython).

generate(design_id, measurements) -> JSON string with every pattern piece in cm (y down),
the embroidery placements, fit and safety checks, and a fabric estimate.
Only numpy and shapely are needed (no cairo, no reportlab).
"""
from __future__ import annotations

import json
import math

from . import checks as CK
from . import designs as DZ
from . import embroidery as E
from . import compositions as K
from . import layout as LY
from .geom import point_at, polylen, sa_summary
from .placement import placements
from .sizes import SIZES, MEASUREMENTS, custom_size, check


def _r(v):
    return round(float(v), 3)


def _pts(pts):
    return [[_r(x), _r(y)] for x, y in pts]


def size_from(measurements):
    """A standard size ("110", "122", "152") or a dict of measurements (cm)."""
    if isinstance(measurements, str):
        return SIZES[measurements]
    m = {k: v for k, v in measurements.items() if v not in (None, "", 0)}
    return custom_size(**m)


def piece_json(p):
    edges = []
    for e in p.edges:
        L = polylen(e.pts)
        notches = []
        for d in e.notches:
            q, tg = point_at(e.pts, min(max(d, 0), L))
            notches.append([_r(q[0]), _r(q[1]), _r(tg[1]), _r(-tg[0])])
        edges.append(dict(name=e.name, pts=_pts(e.pts), sa=e.sa, fold=e.fold, notches=notches))
    cut = p.cut_outline()
    xs, ys = [x for x, _ in cut], [y for _, y in cut]
    return dict(code=p.code, name=p.name, cut=p.cut, fabric=p.fabric, note=p.note, sa=sa_summary(p),
                bounds=[_r(min(xs)), _r(min(ys)), _r(max(xs)), _r(max(ys))], outline=_pts(cut), edges=edges,
                lines=[dict(style=s, pts=_pts(q)) for s, q in p.lines],
                grain=_pts(p.grain) if p.grain else None,
                marks=[dict(kind=k, x=_r(q[0]), y=_r(q[1])) for k, q in p.marks],
                labels=[dict(text=t, x=_r(q[0]), y=_r(q[1]), size=s) for t, q, s in p.labels])


MOTIFS = {"d1_skirt_band": "curved", "d2_sleeve_spray": K.d2_sleeve_spray, "d2_gorset_spray": K.d2_gorset_spray,
          "d3_huipil_field": K.d3_huipil_field, "d3_skirt_band": K.d3_skirt_band, "d3_holan_edge": K.d3_holan_edge,
          "d4_gorset_spray": K.d4_gorset_spray}


def transfer(key, scale=1.0, design_id=None, measurements=None):
    """1:1 transfer drawing (SVG, mm) of a motif at the given enlargement.
    The D1 band is drawn on the curve of this size's band quarter."""
    if key == "d1_skirt_band":
        sz = size_from(measurements or "110")
        band = [p for p in DZ.pieces("D1", sz) if p.code == "D1-E"][0]
        cm = K.d1_curved_band_for(band, f"size {sz.code}")
        return E.transfer_svg(cm, cm.name, key_top=True)
    f = MOTIFS.get(key)
    if f is None:
        return ""
    m = f()
    if abs(scale - 1.0) > 1e-3:
        m = m.transformed(s=scale)
        m.name = f"{m.name} — enlarged x{scale:.2f} for this size"
    return E.transfer_svg(m, m.name)


def generate(design_id, measurements="110"):
    sz = size_from(measurements)
    D = DZ.DESIGNS[design_id]
    ps = DZ.pieces(design_id, sz)
    pls = placements(design_id, sz.code, ps, sz)
    lay = LY.yardage(ps, {pl.piece for pl in pls}, sz.waist, sz.height, D["fabrics"])
    meas = {}
    for k, label, req, how in MEASUREMENTS:
        v = getattr(sz, k, None) if k != "skirt_length" else None
        if k == "skirt_length":
            from .blocks import skirt_length
            v = skirt_length(sz)
        src = "measured" if (req or sz.measured(k)) else ("computed" if k == "skirt_length" else "estimated")
        if sz.code in SIZES:
            src = "size chart" if req else ("computed" if k == "skirt_length" else "estimated")
        meas[k] = dict(label=label, value=_r(v), measured=src in ("measured", "size chart"), source=src, how=how)
    return json.dumps(dict(
        design=design_id, title=D["title"], slug=D["slug"], countries=D["countries"], size=sz.code,
        measurements=meas, warnings=check(sz) if sz.code not in SIZES else [],
        checks=[dict(ok=bool(ok), text=t) for ok, t in CK.run(design_id, sz, ps)],
        pieces=[piece_json(p) for p in ps],
        placements=[dict(piece=pl.piece, key=pl.key, kind=pl.kind, scale=float(pl.scale), fits=bool(pl.fits),
                         anchor=pl.anchor, repeat=pl.repeat, transfer=bool(MOTIFS.get(pl.key))) for pl in pls],
        fabrics=[dict(fabric=f, width_cm=v["width_cm"], length_cm=v["length_cm"], buy_m=v["buy_m"]) for f, v in lay.items()],
        notions=D.get("notions", []),
    ))


ENGINE_FILES = ["__init__.py", "sizes.py", "geom.py", "blocks.py", "garments.py", "embroidery.py", "charts.py",
                "compositions.py", "placement.py", "designs.py", "layout.py", "checks.py", "web.py"]


def write_webapp_data(out_dir="webapp/data"):
    """Precompute the three standard sizes for the web app (instant, no Pyodide needed)."""
    import os
    os.makedirs(out_dir, exist_ok=True)
    for did in DZ.DESIGNS:
        for s in SIZES:
            open(os.path.join(out_dir, f"{did}_{s}.json"), "w").write(generate(did, s))
    meta = dict(designs=[dict(id=k, title=v["title"], countries=v["countries"]) for k, v in DZ.DESIGNS.items()],
                sizes=list(SIZES), measurements=[dict(key=k, label=l, required=r, how=h) for k, l, r, h in MEASUREMENTS],
                standard={s: {k: getattr(SIZES[s], k) for k, _, r, _ in MEASUREMENTS if k != "skirt_length"} for s in SIZES},
                engine_files=ENGINE_FILES)
    open(os.path.join(out_dir, "meta.json"), "w").write(json.dumps(meta, indent=1, ensure_ascii=False))


if __name__ == "__main__":
    write_webapp_data()
    print("wrote webapp/data")
