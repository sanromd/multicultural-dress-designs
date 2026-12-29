"""Parametric child blocks (half bodice front/back, sleeve, skirts).

Drafting method: a simplified flat-block draft in the manner of metric children's
blocks (Aldrich, "Metric Pattern Cutting for Children's Wear and Babywear" — recalled,
not re-read). Proportions that are not measured are derived from chest and neck and
are labelled as inferred in docs/decisions.md. Make a toile at size 110 before cutting
final fabric.

All draft points use x to the right, y downwards, cm.
Bodice halves: centre line at x = 0, side seam towards +x, neck-point level at y = 0.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Dict, List

import numpy as np

from .geom import bezier, line, polylen, Pt
from .sizes import Size


@dataclass
class BodiceDraft:
    pts: Dict[str, Pt]
    neck: List[Pt]        # from centre (CB/CF) to neck point
    shoulder: List[Pt]    # neck point -> shoulder point
    armhole: List[Pt]     # shoulder point -> underarm
    side: List[Pt]        # underarm -> side waist
    waist: List[Pt]       # side waist -> centre waist
    centre: List[Pt]      # centre waist -> centre neck

    @property
    def armhole_len(self):
        return polylen(self.armhole)


def _armhole(sp: Pt, shoulder_dir, ua: Pt, across_x: float, across_y: float) -> List[Pt]:
    """Armhole from shoulder point to underarm via the across-back/chest point."""
    # tangent at SP: perpendicular to the shoulder line, pointing down
    sx, sy = shoulder_dir
    tx, ty = -sy, sx
    if ty < 0:
        tx, ty = -tx, -ty
    ab = (across_x, across_y)
    k1 = 0.45 * (across_y - sp[1])
    seg1 = bezier(sp, (sp[0] + tx * k1, sp[1] + ty * k1), (ab[0], ab[1] - k1 * 0.6), ab, 16)
    k2 = 0.55 * (ua[1] - ab[1])
    k3 = 0.55 * (ua[0] - ab[0])
    seg2 = bezier(ab, (ab[0], ab[1] + k2), (ua[0] - k3, ua[1]), ua, 20)
    return seg1 + seg2[1:]


def bodice(sz: Size, front: bool, ease_chest=8.0, ease_waist=None, scye_extra=0.0,
           neck_widen=0.0, neck_lower=0.0, waist_drop=0.0, shoulder_len=None, across_in=None) -> BodiceDraft:
    """Half bodice block.

    ease_chest: total ease added to the chest girth (cm).
    ease_waist: total ease at the waist; None = straight side seam (no waist shaping).
    scye_extra: lower the underarm by this much (sleeveless garments).
    neck_widen / neck_lower: open the neckline (front or back draft).
    shoulder_len: finished shoulder length from the (widened) neck point; None = body
        shoulder. A shorter value cuts the armhole in (narrow straps on a vest worn over
        puff sleeves).
    across_in: how far the across-chest/back point sits inside the shoulder point (cm);
        None = block default (1.4 front, 0.9 back).
    """
    C, N = sz.chest, sz.neck
    quarter = (C + ease_chest) / 4.0
    width = quarter + (-0.5 if front else 0.5)
    nw = N / 6.0 + 0.6 + neck_widen                       # neck width from centre line
    nd = (N / 6.0 + 1.2 + neck_lower) if front else (1.6 + neck_lower)  # neck depth below NP level
    drop = 2.6 if front else 1.9                         # shoulder slope
    sl = (sz.shoulder if shoulder_len is None else shoulder_len) + (0.0 if front else 0.4)  # back shoulder slightly longer (ease)
    sx = math.sqrt(max(sl ** 2 - drop ** 2, 1.0))
    npnt = (nw, 0.0)
    sp = (nw + sx, drop)
    scye = C / 5.0 + 3.2 + scye_extra                    # NP level -> underarm
    ua = (width, scye)
    across = sp[0] - ((1.4 if front else 0.9) if across_in is None else across_in)
    across_y = drop + 0.55 * (scye - drop)
    arm = _armhole(sp, ((sp[0] - npnt[0]) / sl, (sp[1] - npnt[1]) / sl), ua, across, across_y)
    # waist level (back measured from nape; front taken equal at the side)
    yw = 1.6 + sz.back_waist + waist_drop
    if ease_waist is None:
        swx = width
    else:
        swx = (sz.waist + ease_waist) / 4.0 + (-0.3 if front else 0.3)
    sw = (swx, yw)
    cw = (0.0, yw + (0.6 if front else 0.0))   # child front: small belly allowance
    cn = (0.0, nd)
    # neck curve: centre -> NP
    if front:
        neck = bezier(cn, (nw * 0.62, nd), (nw, nd * 0.45), npnt, 18)
    else:
        neck = bezier(cn, (nw * 0.55, nd), (nw * 0.95, nd * 0.5), npnt, 14)
    side = line(ua, sw, 2)
    waist = bezier(sw, (swx * 0.66, yw + (0.15 if front else 0)), (swx * 0.33, cw[1]), cw, 10)
    centre = line(cw, cn, 2)
    pts = dict(NP=npnt, SP=sp, UA=ua, SW=sw, CW=cw, CN=cn, AB=(across, across_y))
    return BodiceDraft(pts, neck, line(npnt, sp, 2), arm, side, waist, centre)


@dataclass
class SleeveDraft:
    cap_back: List[Pt]   # back underarm -> cap top
    cap_front: List[Pt]  # cap top -> front underarm
    width: float
    cap_h: float
    length: float


def sleeve(sz: Size, armhole_total: float, ease=1.2, length=None, cap_ratio=0.62,
           armhole_depth=None) -> SleeveDraft:
    """Set-in sleeve block; solves the half-width so the cap fits the armhole + ease."""
    depth = armhole_depth if armhole_depth else (sz.chest / 5.0 + 3.2 - 2.2)
    ch = cap_ratio * depth
    target = armhole_total + ease

    def caps(hw):
        top = (0.0, 0.0)
        bl, fr = (-hw, ch), (hw, ch)
        back = bezier(bl, (-hw * 0.55, ch * 0.95), (-hw * 0.42, 0.0), top, 20)
        frnt = bezier(top, (hw * 0.38, 0.0), (hw * 0.58, ch * 0.98), fr, 20)
        return back, frnt

    lo, hi = 3.0, 30.0
    for _ in range(60):
        mid = 0.5 * (lo + hi)
        b, f = caps(mid)
        if polylen(b) + polylen(f) < target:
            lo = mid
        else:
            hi = mid
    b, f = caps(0.5 * (lo + hi))
    return SleeveDraft(b, f, 0.5 * (lo + hi), ch, length if length else sz.arm)


def circle_radius(waist_len: float, fraction=1.0) -> float:
    """Waist radius for a circle skirt that is `fraction` of a full circle."""
    return waist_len / (2 * math.pi * fraction)


def skirt_length(sz: Size, kind="midi") -> float:
    """Finished skirt length from the natural waist.

    midi = mid-calf. Chosen 0.68 x outside leg (inferred: leaves ~20 cm floor
    clearance at 110 cm so a running child does not step on the hem).
    """
    if sz.extra.get("skirt_length"):
        return round(float(sz.extra["skirt_length"]), 1)
    f = {"midi": 0.68, "knee": 0.55, "tea": 0.75}[kind]
    return round(sz.outside_leg * f, 1)
