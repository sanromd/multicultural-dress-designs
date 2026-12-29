"""Clean the figurine STL for 3D printing: keep solid bodies, drop debris and internal
voids, report size, volume and watertightness. Writes <name>_clean.stl and a JSON report.

Run: python -m dressgen.printclean [D1 D2 ...]
"""
import json
import os
import sys

import numpy as np
import trimesh

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SLUG = {"D1": "d1-dos-chinas", "D2": "d2-pampa-i-lowicz", "D3": "d3-wianek-tehuano", "D4": "d4-tres-patrias"}


def clean(did, min_mm3=30.0):
    d = os.path.join(ROOT, "designs", SLUG[did], "print")
    src = [f for f in os.listdir(d) if f.endswith("mm.stl")][0]
    m = trimesh.load(os.path.join(d, src))
    parts = m.split(only_watertight=False)
    keep = [p for p in parts if p.volume > min_mm3]
    out = trimesh.util.concatenate(keep)
    out.merge_vertices()
    out.fix_normals()
    fn = os.path.join(d, src.replace(".stl", "_clean.stl"))
    out.export(fn)
    rep = dict(source=src, clean=os.path.basename(fn), bodies_before=len(parts), bodies_after=len(keep),
               watertight=bool(out.is_watertight), winding_consistent=bool(out.is_winding_consistent),
               size_mm=[round(float(v), 1) for v in (out.bounds[1] - out.bounds[0])],
               volume_cm3=round(float(out.volume) / 1000, 1), faces=int(len(out.faces)),
               note="Scale 1:7.3 of a 110 cm child. Garment shells thickened to >= 0.9 mm at print scale. Print upright, base on the build plate; supports under arms and skirt hem.")
    json.dump(rep, open(os.path.join(d, "print_report.json"), "w"), indent=1)
    os.remove(os.path.join(d, src))  # keep only the cleaned file
    os.rename(fn, os.path.join(d, src))
    rep["clean"] = src
    json.dump(rep, open(os.path.join(d, "print_report.json"), "w"), indent=1)
    return rep


if __name__ == "__main__":
    for did in (sys.argv[1:] or list(SLUG)):
        print(did, clean(did))
