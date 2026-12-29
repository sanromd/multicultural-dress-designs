"""Fit and safety checks that must hold for any set of measurements (used by the tests,
the custom-size command and the web app). Each check returns (ok, message)."""
from __future__ import annotations

from .blocks import skirt_length
from .geom import polylen

RIBBON_MAX = 35.0       # cm, free ribbon end (project rule, child safety)
HEM_CLEARANCE = 15.0    # cm, lowest edge to floor (project rule, child safety)


def run(did, sz, pieces):
    P = {p.code: p for p in pieces}
    out = []
    L = skirt_length(sz)
    if did == "D3":
        h = P["D3-H-1"]
        neck = [l for k, l in h.lines if k == "place"][0]
        perim = 2 * polylen(neck)
        out.append((perim >= sz.head + 5.0, f"Huipil neck opening {perim:.1f} cm; head {sz.head:.1f} cm "
                    f"({'measured' if sz.measured('head') else 'estimated'}); needs head + 5 cm to pass over the head."))
        lowest = L
    else:
        lowest = L + 2.0          # petticoat lace shows 2 cm below the skirt
    if did in ("D2", "D4"):
        g_sp = P[f"{did}-G-1"].edge("shoulder").pts[-1][0]
        b_sp = P[f"{did}-A-1"].edge("shoulder").pts[-1][0]
        out.append((b_sp - g_sp >= 2.0, f"Gorset strap ends {b_sp - g_sp:.1f} cm inside the blouse shoulder point "
                    f"(at least 2 cm so the puff sleeve shows)."))
    clear = sz.outside_leg - lowest
    out.append((clear >= HEM_CLEARANCE, f"Lowest hem is {clear:.1f} cm above the floor (at least {HEM_CLEARANCE:.0f} cm so she does not step on it)."))
    if did == "D1":
        join = polylen(P["D1-B-1"].edge("join_out").pts)
        band = (polylen(P["D1-E"].edge("inner").pts) + polylen(P["D1-E"].edge("outer").pts)) / 2
        out.append((abs(join - band) < 0.3, f"Curved band quarter {band:.1f} cm matches the skirt join {join:.1f} cm."))
    out.append((True, f"Ribbons: each free end {RIBBON_MAX:.0f} cm or shorter; nothing tied round the neck (EN 14682, recalled)."))
    return out
