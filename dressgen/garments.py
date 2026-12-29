"""Garment pattern generators. Each function returns a list of Piece objects for one size.

Seam allowances (cm): 1.0 general, 1.5 side/centre-back seams that may be let out
for growth, 2.0-4.0 hems as stated per piece. Allowances are included on the cut line.
"""
from __future__ import annotations

import math
from typing import List

import numpy as np

from .blocks import bodice, sleeve, circle_radius, skirt_length
from .geom import Edge, Piece, bezier, line, arc, polylen, point_at, reverse, rect_piece, adjust_line, Pt
from .sizes import Size

SA = 1.0
OPENING = 12.0      # skirt placket opening (cm below the waist seam)
INTERFACING = "sew-in silk organza or cotton organdy (natural-fibre interfacing)"


# ------------------------------------------------------------------ helpers
def _mirror(pts):
    return [(-x, y) for x, y in pts]


def _translate(pts, dx, dy):
    return [(x + dx, y + dy) for x, y in pts]


def _extend(pts, dy):
    """Lower the last point of a polyline (used to extend a side seam)."""
    return pts[:-1] + [(pts[-1][0], pts[-1][1] + dy)]


# ------------------------------------------------------------------ blouse
def blouse(sz: Size, code: str, sleeve_style="puff_short", collar=False, length_below_waist=8.0,
           neck_lower=0.6, fabric="cotton lawn / voile (ivory)", band_w=2.0) -> List[Piece]:
    """Gathered-sleeve blouse with back button opening (no cords at the neck, EN 14682)."""
    pieces: List[Piece] = []
    ease = 10.0
    fr = bodice(sz, front=True, ease_chest=ease, neck_widen=0.8, neck_lower=neck_lower)
    bk = bodice(sz, front=False, ease_chest=ease, neck_widen=0.8)
    hem_y = fr.pts["CW"][1] + length_below_waist
    hem_yb = bk.pts["CW"][1] + length_below_waist
    flare = 1.5
    # ---- front, cut on fold at CF (x=0). Outline must be one loop.
    f_side = [fr.pts["UA"], (fr.pts["UA"][0] + flare, hem_y)]
    f_hem = [(fr.pts["UA"][0] + flare, hem_y), (0.0, hem_y)]
    f_cf = [(0.0, hem_y), fr.pts["CN"]]
    front = Piece("Blouse front", f"{code}-1", [
        Edge("neck", reverse(reverse(fr.neck)), 0.6),
        Edge("shoulder", fr.shoulder, SA, notches=[]),
        Edge("armhole", fr.armhole, SA, notches=[polylen(fr.armhole) * 0.55]),
        Edge("side", f_side, 1.5),
        Edge("hem", f_hem, 2.0),
        Edge("cf", f_cf, 0.0, fold=True),
    ], cut="Cut 1 on fold", fabric=fabric,
        grain=((fr.pts["NP"][0] * 0.5 + 2, 8), (fr.pts["NP"][0] * 0.5 + 2, hem_y - 6)))
    # neck edge must start at CN and end at NP: fr.neck already does
    front.edges[0] = Edge("neck", fr.neck, 0.6)
    front.lines.append(("place", line((0, fr.pts["CW"][1]), (fr.pts["SW"][0], fr.pts["SW"][1]))))
    front.labels.append(("waist", (fr.pts["SW"][0] * 0.5, fr.pts["CW"][1] - 0.3), 0.35))
    pieces.append(front)
    # ---- back (cut 2), with 2.5 cm button extension + 4 cm fold-back facing at CB
    ext, fac = 1.5, 4.0
    bx = -(ext + fac)          # fold-back facing edge
    b_side = [bk.pts["UA"], (bk.pts["UA"][0] + flare, hem_yb)]
    back = Piece("Blouse back", f"{code}-2", [
        Edge("neck", [(bx, bk.pts["CN"][1])] + bk.neck, 0.6),
        Edge("shoulder", bk.shoulder, SA),
        Edge("armhole", bk.armhole, SA, notches=[polylen(bk.armhole) * 0.5, polylen(bk.armhole) * 0.5 + 1.0]),
        Edge("side", b_side, 1.5),
        Edge("hem", [(bk.pts["UA"][0] + flare, hem_yb), (bx, hem_yb)], 2.0),
        Edge("facing", [(bx, hem_yb), (bx, bk.pts["CN"][1])], 0.0),
    ], cut="Cut 2 (mirror)", fabric=fabric,
        grain=((bk.pts["UA"][0] * 0.55, 8), (bk.pts["UA"][0] * 0.55, hem_yb - 6)))
    back.lines.append(("fold", [(-ext, bk.pts["CN"][1]), (-ext, hem_yb)]))
    back.lines.append(("place", [(0, bk.pts["CN"][1]), (0, hem_yb)]))
    back.labels.append(("CB", (0.6, hem_yb - 2), 0.4))
    n_btn = 4 if sz.height < 140 else 5
    for i in range(n_btn):
        y = bk.pts["CN"][1] + 1.5 + i * (bk.pts["CW"][1] - bk.pts["CN"][1] - 1.0) / (n_btn - 1)
        back.marks.append(("buttonhole", (-ext / 2 + 0.2, y)))
    back.note = "Fold facing on blue line. Buttons 10 mm, sewn flat (no shank loops)."
    pieces.append(back)
    y_adj = (fr.pts["UA"][1] + fr.pts["CW"][1]) / 2
    adjust_line(front, y_adj)
    adjust_line(back, y_adj)
    # interfacing for the button stand: extension + facing, neck to hem
    stand = rect_piece("Button-stand interfacing", f"{code}-7", ext + fac + 1.0, hem_yb - bk.pts["CN"][1], "Cut 2",
                       sa=0.0, fabric=INTERFACING, note=f"{ext + fac + 1.0:.1f} cm wide; baste to the wrong side of the facing area before folding")
    pieces.append(stand)
    # ---- sleeve
    ah = polylen(fr.armhole) + polylen(bk.armhole)
    sd = sleeve(sz, ah, ease=1.0, armhole_depth=fr.pts["UA"][1] - fr.pts["SP"][1])
    if sleeve_style == "puff_short":
        length, puff_w, puff_h = 0.28 * sz.arm, 1.75, 3.0
    elif sleeve_style == "puff_34":
        length, puff_w, puff_h = 0.72 * sz.arm, 1.6, 2.5
    else:
        length, puff_w, puff_h = sz.arm, 1.0, 0.0
    hw = sd.width * puff_w
    ch = sd.cap_h + puff_h
    top = (0.0, 0.0)
    capb = bezier((-hw, ch), (-hw * 0.6, ch * 0.9), (-hw * 0.4, -0.2), top, 22)
    capf = bezier(top, (hw * 0.4, -0.2), (hw * 0.6, ch * 0.9), (hw, ch), 22)
    yb = ch + length - (sd.cap_h * 0.15)
    hem_curve = bezier((hw, yb), (hw * 0.4, yb + 1.2), (-hw * 0.4, yb + 1.2), (-hw, yb), 16)
    slv = Piece("Puff sleeve" if puff_w > 1 else "Sleeve", f"{code}-3", [
        Edge("cap_back", capb, SA),
        Edge("cap_front", capf, SA, notches=[polylen(capf) * 0.45]),
        Edge("seam_front", [(hw, ch), (hw, yb)], SA),
        Edge("hem", hem_curve, SA),
        Edge("seam_back", [(-hw, yb), (-hw, ch)], SA),
    ], cut="Cut 2 (mirror)", fabric=fabric, grain=((0, ch * 0.4), (0, yb - 2)))
    slv.edges[0].notches = [polylen(capb) * 0.5, polylen(capb) * 0.5 + 1.0]
    if puff_w > 1:
        slv.lines.append(("gather", bezier((-hw * 0.72, ch * 0.62), (-hw * 0.3, -0.2), (hw * 0.3, -0.2), (hw * 0.72, ch * 0.62), 20)))
        slv.lines.append(("gather", line((-hw * 0.85, yb + 0.5), (hw * 0.85, yb + 0.5))))
        slv.note = "Gather cap between green marks; gather hem into band"
    if length > 15:
        adjust_line(slv, ch + (yb - ch) * 0.5)
    pieces.append(slv)
    # ---- sleeve band (finished band_w wide), lace frill sewn under the band
    band_len = sz.upper_arm + 5.0 if sleeve_style == "puff_short" else sz.wrist + 9.0
    band = rect_piece("Sleeve band", f"{code}-4", band_len + 2 * SA, 2 * band_w + 2 * SA, "Cut 2", sa=0.0,
                      fabric=fabric, note=f"finished {band_len:.1f} x {band_w:.1f} cm", grain="horizontal")
    band.lines.append(("fold", [(0, band_w + SA), (band_len + 2 * SA, band_w + SA)]))
    pieces.append(band)
    # ---- neck binding (bias), finished 0.8 cm
    neck_len = 2 * (polylen(fr.neck) + polylen(bk.neck)) + 2 * (ext + fac) + 4
    nb = rect_piece("Neck binding (bias)", f"{code}-5", neck_len, 3.4, "Cut 1 on the bias", sa=0.0, fabric=fabric,
                    note="45° bias strip, finished 0.8 cm", grain="horizontal")
    pieces.append(nb)
    if collar:
        pieces.append(flat_collar(sz, code, fr, bk))
    return pieces


def flat_collar(sz, code, fr, bk) -> Piece:
    """Flat (Peter Pan style) collar drafted by laying the back bodice on the front at the
    shoulder with 1.5 cm overlap at the shoulder point (gives a slight roll)."""
    import math as m
    from shapely.geometry import LineString, Point
    depth = 5.0 + (sz.height - 110) * 0.04
    NPf, SPf = fr.pts["NP"], fr.pts["SP"]
    NPb, SPb = bk.pts["NP"], bk.pts["SP"]
    af = m.atan2(SPf[1] - NPf[1], SPf[0] - NPf[0])
    ab = m.atan2(SPb[1] - NPb[1], SPb[0] - NPb[0])
    def tb(p):
        # translate to front NP, rotate shoulder onto front shoulder
        x, y = p[0] - NPb[0], p[1] - NPb[1]
        r = af - ab
        x, y = x * m.cos(r) - y * m.sin(r), x * m.sin(r) + y * m.cos(r)
        # reflect across the shoulder line (back lies on the other side)
        c, s_ = m.cos(2 * af), m.sin(2 * af)
        x, y = x * c + y * s_, x * s_ - y * c
        # overlap rotation (towards the front body)
        ov = 1.5 / sz.shoulder
        x, y = x * m.cos(ov) - y * m.sin(ov), x * m.sin(ov) + y * m.cos(ov)
        return (x + NPf[0], y + NPf[1])
    bneck = [tb(p) for p in reversed(bk.neck)]          # NP -> CB
    inner = list(fr.neck) + bneck[1:]                    # CF -> NP -> CB
    ls = LineString(inner)
    body_pt = Point(SPf)
    cand = [ls.offset_curve(d, join_style="mitre", mitre_limit=2.0) for d in (depth, -depth)]
    outer = max(cand, key=lambda g: g.distance(Point(fr.pts["CW"])))  # side away from the body centre
    # choose the side that is on the shoulder side (towards SP)
    outer = min(cand, key=lambda g: g.distance(body_pt))
    oc = list(outer.coords)
    if m.hypot(oc[0][0] - inner[0][0], oc[0][1] - inner[0][1]) > m.hypot(oc[-1][0] - inner[0][0], oc[-1][1] - inner[0][1]):
        oc.reverse()
    # round the CF corner: replace the first 15 % of the outer edge with a curve into CF
    k = max(2, len(oc) // 6)
    cfc = bezier(inner[0], (inner[0][0] + depth * 0.15, inner[0][1] + depth * 0.55), (oc[k][0] - depth * 0.1, oc[k][1] + depth * 0.25), oc[k], 12)
    outer_pts = cfc + oc[k + 1:]
    pc = Piece("Flat collar (randa lace or self + lace edge)", f"{code}-6", [
        Edge("neck", list(reversed(inner)), 0.6),        # CB -> CF
        Edge("outer", outer_pts, 0.6),                   # CF -> CB (outer)
        Edge("cb", [outer_pts[-1], inner[-1]], 0.0, fold=True),
    ], cut="Cut 1 pair: 2 self + 2 lining (or 2 in randa lace)", fabric="cotton batiste or randa lace",
        grain=((inner[-1][0] - 1.5, inner[-1][1] + 0.5), (outer_pts[-1][0] - 1.5, outer_pts[-1][1] + 0.5)))
    pc.note = f"collar depth {depth:.1f} cm; CB on fold"
    return pc


# ------------------------------------------------------------------ gorset (Kraków/Łowicz style bodice)
def gorset(sz: Size, code: str, fabric="cotton velvet", tabs=True) -> List[Piece]:
    """Princess-seamed sleeveless bodice, edge-to-edge centre front.

    Closure: hidden hooks and eyes at CF; decorative lacing is stitched down (no
    free cords — EN 14682 caution for children under 7)."""
    out: List[Piece] = []
    for front in (True, False):
        # Ease 7 cm over the blouse (5 cm in draft 1 was tight over gathered lawn).
        # Narrow straps: the shoulder ends ~2.5 cm inside the blouse shoulder point so the
        # puff sleeve shows (Kraków/Łowicz gorsets are cut in at the armhole).
        strap = max(sz.shoulder - 1.8 - 2.2, 4.0)
        d = bodice(sz, front=front, ease_chest=7.0, ease_waist=3.0, scye_extra=1.6,
                   neck_widen=1.8, neck_lower=(3.2 if front else 0.8), shoulder_len=strap,
                   across_in=0.5)
        yw = d.pts["SW"][1]
        ext = 1.5  # length below the waist (tabs attach here)
        # princess split point on armhole
        L = polylen(d.armhole)
        A, _ = point_at(d.armhole, L * 0.42)
        # index split
        acc, idx = 0.0, 0
        for i in range(1, len(d.armhole)):
            acc += math.hypot(d.armhole[i][0] - d.armhole[i - 1][0], d.armhole[i][1] - d.armhole[i - 1][1])
            if acc >= L * 0.42:
                idx = i
                break
        arm1 = d.armhole[:idx] + [A]
        arm2 = [A] + d.armhole[idx:]
        cx_w = d.pts["SW"][0]
        xp = 0.52 * cx_w           # princess line x at the waist
        supp = (sz.chest + 7.0 - (sz.waist + 3.0)) / 4.0 - (d.pts["UA"][0] - d.pts["SW"][0])  # remaining suppression
        supp = max(supp, 0.4)
        yc = d.pts["UA"][1]
        wc = (xp - supp / 2, yw + ext)
        ws = (xp + supp / 2, yw + ext)
        bust = (xp + 0.15, yc + 0.5)
        pr_c = bezier(A, (A[0] - 0.4, A[1] + 2.5), (bust[0], bust[1] - 1.5), bust, 12) + line(bust, wc, 6)[1:]
        pr_s = bezier(A, (A[0] - 0.4, A[1] + 2.5), (bust[0], bust[1] - 1.5), bust, 12) + line(bust, ws, 6)[1:]
        sw2 = (d.pts["SW"][0], yw + ext)
        cw2 = (0.0, d.pts["CW"][1] + ext)
        nm = "front" if front else "back"
        centre_edge = Edge("cf" if front else "cb", [cw2, d.pts["CN"]], SA if front else 0.0, fold=not front)
        centre = Piece(f"Gorset {nm}", f"{code}-{'1' if front else '3'}", [
            Edge("neck", d.neck, 0.6),
            Edge("shoulder", d.shoulder, SA),
            Edge("armhole", arm1, 0.6),
            Edge("princess", pr_c, SA, notches=[polylen(pr_c) * 0.5]),
            Edge("waist", [wc, cw2], SA),
            centre_edge,
        ], cut=("Cut 2 self + 2 lining + 2 interfacing" if front else "Cut 1 on fold self + 1 lining"),
            fabric=fabric, grain=((xp * 0.45, d.pts["CN"][1] + 2), (xp * 0.45, yw - 1)))
        if front:
            centre.lines.append(("place", [(0.9, d.pts["CN"][1] + 1.0), (0.9, yw)]))
            centre.labels.append(("trim line (sawtooth ribbon)", (2.2, d.pts["CN"][1] + 4), 0.3))
            nh = 4 if sz.height < 140 else 5
            for i in range(nh):
                y = d.pts["CN"][1] + 1.0 + i * (yw - d.pts["CN"][1] - 1.5) / (nh - 1)
                centre.marks.append(("hook", (0.3, y)))
        side = Piece(f"Gorset side {nm}", f"{code}-{'2' if front else '4'}", [
            Edge("princess", list(reversed(pr_s)), SA, notches=[polylen(pr_s) * 0.5]),
            Edge("armhole", arm2, 0.6),
            Edge("side", [d.pts["UA"], sw2], 1.5),
            Edge("waist", [sw2, ws], SA),
        ], cut="Cut 2 self + 2 lining", fabric=fabric,
            grain=(((ws[0] + sw2[0]) / 2, yc + 1), ((ws[0] + sw2[0]) / 2, yw - 0.5)))
        y_adj = (yc + yw) / 2 + 0.5
        adjust_line(centre, y_adj)
        adjust_line(side, y_adj)
        out += [centre, side]
    if tabs:
        # prairie-point tab: square folded twice into a triangle (Kraków peplum "ząbki")
        s = 5.0 if sz.height < 140 else 6.0
        tab = rect_piece("Peplum tab (fold to triangle)", f"{code}-5", s + 0.0, s + 0.0, "Cut see table", sa=0.0,
                         fabric=fabric + " + contrast binding", note=f"square {s:.0f} cm, no SA", grain="vertical")
        tab.lines.append(("fold", [(0, 0), (s, s)]))
        tab.lines.append(("fold", [(s / 2, s / 2), (s, 0)]))
        out.append(tab)
    return out


def gorset_waist(sz):
    return sz.waist + 3.0


# ------------------------------------------------------------------ huipil (Tehuana-style)
def huipil(sz: Size, code: str, fabric="cotton velvet (garnet)") -> List[Piece]:
    """Short boxy huipil: one rectangle folded at the shoulders, square neck,
    side seams closed below the arm opening. Traditional rectangular construction."""
    W = (sz.chest + 10.0) / 2.0                 # half girth + ease (boxy, drop shoulder)
    Lf = sz.back_waist + 1.0                    # finished length from shoulder fold (to the waist)
    # Square neck. The huipil goes on over the head, so the finished opening must be at
    # least head girth + 5 cm (draft 1 gave 50.2 cm for a 51 cm head: it did not fit).
    neck_df, neck_db = 8.0 + (sz.height - 110) * 0.03, 3.0
    neck_w = max(sz.neck / 2.0 + 4.4, (sz.head + 5.0) / 2.0 - (neck_df + neck_db))
    arm_open = sz.chest / 5.0 + 4.0              # shoulder fold to underarm (drop shoulder ~2.5 cm)
    hem = 2.5
    # draw full width (cut on fold at CF/CB -> half width piece), shoulder fold at y = 0
    hwid = W / 2.0
    top = -Lf  # back hem at y = -Lf, front hem at y = +Lf
    p = Piece("Huipil (front + back in one, fold at shoulders)", f"{code}-1", [
        Edge("hem_back", [(hwid, -Lf), (0.0, -Lf)], hem),
        Edge("cb_fold", [(0.0, -Lf), (0.0, Lf)], 0.0, fold=True),
        Edge("hem_front", [(0.0, Lf), (hwid, Lf)], hem),
        Edge("side", [(hwid, Lf), (hwid, -Lf)], 1.5,
             notches=[Lf - arm_open, Lf + arm_open]),
    ], cut="Cut 1 on fold (fold = CF/CB); lining the same in cotton voile", fabric=fabric,
        grain=((hwid * 0.6, -Lf + 4), (hwid * 0.6, Lf - 4)))
    # neck opening (square), cut after embroidery
    nw = neck_w / 2.0
    p.lines.append(("place", [(0, neck_df), (nw, neck_df), (nw, -neck_db), (0, -neck_db)]))
    p.labels.append(("cut neck opening after embroidery (face with lining)", (hwid * 0.5, neck_df + 1.2), 0.32))
    p.lines.append(("fold", [(0, 0), (hwid, 0)]))
    p.labels.append(("SHOULDER FOLD", (hwid * 0.55, -0.4), 0.4))
    p.labels.append(("arm opening", (hwid - 1.2, 0.0), 0.3))
    p.lines.append(("place", [(hwid, -arm_open), (hwid - 0.8, -arm_open)]))
    p.lines.append(("place", [(hwid, arm_open), (hwid - 0.8, arm_open)]))
    # embroidery fields
    p.lines.append(("place", [(0, neck_df + 2), (hwid - 2, neck_df + 2), (hwid - 2, Lf - 2), (0, Lf - 2)]))
    p.labels.append(("front embroidery field", (hwid * 0.5, Lf - 3.5), 0.35))
    p.note = (f"finished width {W:.1f} cm, length {Lf:.1f} cm front and back; neck {neck_w:.1f} x "
              f"{neck_df + neck_db:.1f} cm (opening {2 * (neck_w + neck_df + neck_db):.0f} cm)")
    return [p]


# ------------------------------------------------------------------ skirts
def waistband(sz: Size, code: str, fabric, ease=2.0, width=3.0) -> Piece:
    L = sz.waist + ease + 3.0  # 3 cm underlap for button
    wb = rect_piece("Waistband", code, L + 2 * SA, 2 * width + 2 * SA, "Cut 1 (interface half)", sa=0.0,
                    fabric=fabric, note=f"finished {L:.1f} x {width:.1f} cm; 3 cm underlap; 1 button 15 mm",
                    grain="horizontal")
    wb.lines.append(("fold", [(0, width + SA), (L + 2 * SA, width + SA)]))
    wb.marks.append(("buttonhole", (SA + 1.5, (width + SA) / 2 + SA * 0.5)))
    # match points: CB (underlap end), sides, CF, CB. The opening is at the left back.
    g = sz.waist + ease
    xs = [SA + 3.0 + g * f for f in (0.0, 0.25, 0.5, 0.75, 1.0)]
    W = L + 2 * SA
    wb.edges[0].notches = list(xs)                       # top edge runs left -> right
    wb.edges[2].notches = [W - x for x in xs]            # bottom edge runs right -> left
    for x, t in zip(xs, ("CB", "side", "CF", "side", "CB")):
        wb.labels.append((t, (x, width + SA - 0.4), 0.3))
    wb.labels.append(("underlap", (SA + 1.5, width + SA - 0.4), 0.28))
    return wb


def waistband_interfacing(sz: Size, code: str, ease=2.0, width=3.0) -> Piece:
    L = sz.waist + ease + 3.0
    return rect_piece("Waistband interfacing", code, L + 2 * SA, width + SA, "Cut 1", sa=0.0, fabric=INTERFACING,
                      note="baste to the half of the waistband that is sewn to the skirt", grain="horizontal")


def placket(code: str, fabric, opening=OPENING) -> Piece:
    """Continuous lap placket for the skirt opening (finished 1 cm wide)."""
    pc = rect_piece("Skirt placket (continuous lap)", code, 2 * opening + 2.0, 4.0, "Cut 1", sa=0.0, fabric=fabric,
                    note=f"for a {opening:.0f} cm opening; 1 cm seams; fold in half lengthwise", grain="horizontal")
    pc.lines.append(("fold", [(0, 2.0), (2 * opening + 2.0, 2.0)]))
    pc.edges[0].notches = [opening + 1.0]
    pc.labels.append(("centre = bottom of the opening", (opening + 1.0, 1.4), 0.28))
    return pc


def circle_skirt_quarters(sz: Size, code: str, length: float, fabric, bands=None, hem=1.0,
                          name="Circle skirt") -> List[Piece]:
    """Full circle skirt cut as 4 quarter panels (seams at CF, CB, sides; CB has the
    placket). `bands` = list of (radial_length, fabric) from the waist outwards to
    split the skirt into concentric colour bands (each band = its own quarter piece)."""
    # The bias waist edge stretches while it is sewn. Draft the radius for waist + 0.5 cm;
    # after stay-stitching it eases to the waistband (waist + 2 cm).
    wl = sz.waist + 0.5
    rw = circle_radius(wl)
    bands = bands or [(length, fabric)]
    pieces = []
    r0 = rw
    for i, (bl, fab) in enumerate(bands):
        r1 = r0 + bl
        last = i == len(bands) - 1
        inner = arc(0, 0, r0, 0, math.pi / 2, 30)          # from +x axis to +y axis
        outer = arc(0, 0, r1, math.pi / 2, 0, 60)
        pc = Piece(f"{name} quarter{'' if len(bands) == 1 else f' band {i+1}'}", f"{code}-{i+1}", [
            Edge("waist" if i == 0 else "join_in", inner, SA),
            Edge("seam_a", [(0, r0), (0, r1)], 1.5),
            Edge("hem" if last else "join_out", outer, hem if last else SA),
            Edge("seam_b", [(r1, 0), (r0, 0)], 1.5),
        ], cut="Cut 4 (one per quarter)", fabric=fab,
            grain=((2.0, r0 + 1.0), (2.0, r1 - 2.0)))
        # Straight grain along the CF/CB edge: the quarters nest two across 140-150 cm
        # fabric. Draft 1 put the grain on the 45° line, which needs about twice the fabric.
        pc.note = f"inner radius {r0:.2f} cm, outer {r1:.2f} cm; grain parallel to the CF/CB edge"
        # match points: mid-arc on curved edges; placket stop on both straight edges (used at CB only)
        for e in pc.edges:
            if e.name in ("waist", "join_in", "hem", "join_out"):
                e.notches = [polylen(e.pts) / 2]
        if i == 0:
            pc.edges[1].notches = [OPENING]
            pc.edges[3].notches = [polylen(pc.edges[3].pts) - OPENING]
            pc.labels.append((f"CB only: opening {OPENING:.0f} cm to the notch", (1.6, r0 + OPENING / 2), 0.3))
        if last:
            pc.labels.append(("lengthen or shorten at the hem: change the outer radius", ((r1 - 3) * 0.45, (r1 - 3) * 0.86), 0.3))
        if last:
            pc.labels.append(("Hang 24 h before levelling the hem (bias drop)", ((r1 - 6) * 0.6, (r1 - 6) * 0.78), 0.35))
        pieces.append(pc)
        r0 = r1
    return pieces


def gathered_skirt(sz: Size, code: str, length: float, ratio: float, fabric, hem=4.0, panels=2,
                   name="Gathered skirt", fabric_width=140.0) -> List[Piece]:
    total = ratio * (sz.waist + 2.0)
    pw = total / panels
    pc = rect_piece(f"{name} panel", f"{code}-1", pw + 2 * 1.5, length + SA + hem, f"Cut {panels}",
                    sa=0.0, fabric=fabric, note=f"gather ratio {ratio:.1f}:1; hem {hem:.0f} cm included")
    pc.lines.append(("gather", [(1.5, SA + 0.6), (pw + 1.5, SA + 0.6)]))
    pc.lines.append(("place", [(0, length + SA - 9), (pw + 3, length + SA - 9)]))
    pc.edges[0].notches = [(pw + 3.0) / 2]                       # CF / CB
    pc.edges[1].notches = [SA + OPENING]                         # placket stop (one seam only)
    pc.edges[3].notches = [length + SA + hem - SA - OPENING]
    pc.labels.append((f"one side seam: opening {OPENING:.0f} cm to the notch", (pw / 2, SA + 3.0), 0.3))
    pc.labels.append(("lengthen or shorten at the hem", (pw / 2, length + SA - 1.5), 0.3))
    return [pc]


def gored_skirt(sz: Size, code: str, length: float, gores: int, hem_flare: float, fabric) -> List[Piece]:
    """A-line gored skirt (enagua). hem_flare = hem circumference / waist circumference."""
    wl = sz.waist + 2.0
    top = wl / gores
    bot = top * hem_flare
    h = length
    dx = (bot - top) / 2
    # slight hem curve so side seams meet the hem at right angles
    hemc = bezier((top / 2 + dx, h), (bot * 0.2, h + 0.9), (-bot * 0.2, h + 0.9), (-top / 2 - dx, h), 14)
    waistc = bezier((-top / 2, 0.25), (-top * 0.2, 0), (top * 0.2, 0), (top / 2, 0.25), 8)
    pc = Piece("Gored skirt panel (enagua)", f"{code}-1", [
        Edge("waist", waistc, SA),
        Edge("seam_r", [(top / 2, 0.25), (top / 2 + dx, h)], 1.5),
        Edge("hem", hemc, SA),
        Edge("seam_l", [(-top / 2 - dx, h), (-top / 2, 0.25)], 1.5),
    ], cut=f"Cut {gores}", fabric=fabric, grain=((0, 3), (0, h - 3)))
    sl = polylen(pc.edges[1].pts)
    pc.edges[1].notches = [OPENING]
    pc.edges[3].notches = [polylen(pc.edges[3].pts) - OPENING]
    pc.edges[2].notches = [polylen(hemc) / 2]
    pc.labels.append((f"CB seam only: opening {OPENING:.0f} cm", (0, OPENING - 1.0), 0.3))
    adjust_line(pc, h * 0.45)
    return [pc]


def ruffle(code: str, name: str, length: float, depth: float, fabric, hem=1.0, panels=1) -> Piece:
    pc = rect_piece(name, code, length / panels + 2 * SA, depth + SA + hem, f"Cut {panels}", sa=0.0,
                    fabric=fabric, note=f"total length {length:.0f} cm before gathering", grain="horizontal")
    pc.lines.append(("gather", [(SA, SA + 0.5), (length / panels + SA, SA + 0.5)]))
    w = length / panels + 2 * SA
    pc.edges[0].notches = [SA + (w - 2 * SA) * f for f in (0.25, 0.5, 0.75)]   # quarter marks to match the skirt
    return pc


def petticoat(sz: Size, code: str, length: float, lace_depth=3.0) -> List[Piece]:
    """Two-tier petticoat (enagua / halka) in cotton voile, lace at the hem; elastic waist."""
    # `length` = waist to the lower edge of the lace. The lace is sewn on below tier 2.
    body = length - lace_depth
    t1 = body * 0.45
    t2 = body - t1
    w1 = 1.6 * (sz.hip + 4.0)          # must pass over the hips (elastic waist)
    w2 = 2.0 * w1
    p1 = rect_piece("Petticoat tier 1", f"{code}-1", w1 / 2 + 3, t1 + 3.0 + SA, "Cut 2", sa=0.0,
                    fabric="cotton voile (white)", note="top 3 cm = elastic casing (20 mm elastic)")
    p2 = rect_piece("Petticoat tier 2", f"{code}-2", w2 / 4 + 2, t2 + SA + 1.0, "Cut 4", sa=0.0,
                    fabric="cotton voile (white)", note=f"lace {lace_depth:.0f} cm deep sewn to hem, {w2:.0f} cm long")
    W1 = w1 / 2 + 3
    p1.edges[2].notches = [W1 / 2]          # bottom edge: centre (matches the tier-2 seam)
    W2 = w2 / 4 + 2
    p2.edges[0].notches = [W2 / 2]
    p1.labels.append(("casing fold", (W1 / 2, 1.6), 0.3))
    p1.lines.append(("fold", [(0, 3.0), (W1, 3.0)]))
    return [p1, p2]


def apron(sz: Size, code: str, length: float, fabric) -> Piece:
    w = 0.95 * (sz.hip / 2 + 6) * 1.6
    pc = rect_piece("Apron (zapaska)", code, w + 3, length + SA + 3, "Cut 1", sa=0.0, fabric=fabric,
                    note="gather top into the waistband front; side hems 1.5 cm")
    pc.lines.append(("gather", [(1.5, SA + 0.5), (w + 1.5, SA + 0.5)]))
    return pc


def sash(code: str, name: str, length: float, width: float, fabric, note="") -> Piece:
    return rect_piece(name, code, length, width, "Cut 1", sa=1.0, fabric=fabric, note=note, grain="horizontal")


def ring_band(sz: Size, code: str, r_mid: float, width: float, fabric, name="Embroidered band",
              turn=1.0) -> Piece:
    """A curved band that lies flat over a circle-skirt join: one quarter of an annulus.
    A straight tape cannot follow a circle (draft 1 error): the inner and outer edges of a
    5 cm band at r = 34 cm differ by 15 %. `turn` = allowance turned under on both edges."""
    r0, r1 = r_mid - width / 2.0, r_mid + width / 2.0
    inner = arc(0, 0, r0, 0, math.pi / 2, 40)
    outer = arc(0, 0, r1, math.pi / 2, 0, 60)
    pc = Piece(name, code, [
        Edge("inner", inner, turn),
        Edge("seam_a", [(0, r0), (0, r1)], 1.0),
        Edge("outer", outer, turn),
        Edge("seam_b", [(r1, 0), (r0, 0)], 1.0),
    ], cut="Cut 4 (one per quarter)", fabric=fabric,
        grain=((1.0, r0 + 0.5), (1.0, r1 - 0.5)))
    pc.note = f"finished width {width:.1f} cm on radius {r_mid:.1f} cm; embroider before cutting out"
    return pc
