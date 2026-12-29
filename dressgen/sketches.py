"""Technical flats (front and back) drawn from the pattern blocks, with colour, folds,
stitch lines and true-scale embroidery placement. Output: SVG + PNG per design.

The flats are drawn at size 110 in centimetres (1 unit = 1 cm), so placements read
directly as distances on the garment.
"""
from __future__ import annotations

import base64
import json
import math
import os

import cairosvg
import numpy as np

from .blocks import bodice, skirt_length
from .designs import DESIGNS, PALETTE
from .sizes import SIZES

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INK = "#2b2522"


def P(name):
    return PALETTE[name][0] if name in PALETTE else name


def _d(pts, close=True):
    return "M " + " L ".join(f"{x:.2f},{y:.2f}" for x, y in pts) + (" Z" if close else "")


def _img(path, x, y, w, h, flip=False, opacity=1.0):
    b = base64.b64encode(open(path, "rb").read()).decode()
    tf = f' transform="translate({2*x+w:.2f},0) scale(-1,1)"' if flip else ""
    return f'<image href="data:image/png;base64,{b}" x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" preserveAspectRatio="none" opacity="{opacity}"{tf}/>'


def _tex(did):
    d = os.path.join(ROOT, "designs", DESIGNS[did]["slug"], "renders", "tex")
    return d, json.load(open(os.path.join(d, "textures.json")))


def full_front(dr, hem_y, flare=1.2):
    """Mirror a half bodice draft into a full outline (CF at x=0)."""
    half = list(dr.neck) + list(dr.shoulder[1:]) + list(dr.armhole[1:]) + [(dr.pts["UA"][0] + flare, hem_y)] + [(0, hem_y)]
    left = [(-x, y) for x, y in reversed(half)]
    return half + left[1:]


def sleeve_puff(sp, ua, side, length=9.0, puff=3.0, band=1.8):
    """Puff sleeve seen flat: rotated balloon (ellipse) from the armhole, band and frill."""
    sx = 1 if side > 0 else -1
    ang = math.radians(32)
    dirv = np.array([math.sin(ang) * sx, math.cos(ang)])
    perp = np.array([dirv[1], -dirv[0]])
    base_mid = (np.array(sp) + np.array(ua)) / 2
    half_w = 0.5 * math.dist(sp, ua) + puff
    c = base_mid + dirv * (length / 2)
    pts = []
    for t in np.linspace(0, 2 * math.pi, 60, endpoint=False):
        p = c + dirv * (length / 2 + 0.6) * math.cos(t) + perp * half_w * math.sin(t)
        pts.append(tuple(p))
    end = base_mid + dirv * length
    bw = half_w * 1.1 if length > 15 else half_w * 1.25
    e1, e2 = end - perp * bw / 2, end + perp * bw / 2
    band_pts = [tuple(e1), tuple(e2), tuple(e2 + dirv * band), tuple(e1 + dirv * band)]
    gathers = [(tuple(base_mid + perp * half_w * k + dirv * 1.0), tuple(base_mid + perp * half_w * k * 0.9 + dirv * 3.0)) for k in np.linspace(-0.6, 0.6, 6)]
    gathers += [(tuple(end + perp * bw * k * 0.5 - dirv * 0.3), tuple(end + perp * bw * k * 0.55 - dirv * 2.4)) for k in np.linspace(-0.8, 0.8, 6)]
    return pts, band_pts, gathers


def flats(did, view="front"):
    sz = SIZES["110"]
    D = DESIGNS[did]
    texdir, meta = _tex(did)
    L = skirt_length(sz) * 1.0
    out = []
    W, H = 110.0, 120.0
    ox, oy = 55.0, 12.0
    g = lambda s: f'<g transform="translate({ox},{oy})">{s}</g>'
    els = []
    def path(pts, fill, stroke=INK, sw=0.18, close=True, dash=None, op=1.0):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        els.append(f'<path d="{_d(pts, close)}" fill="{fill}" fill-opacity="{op}" stroke="{stroke}" stroke-width="{sw}"{da} stroke-linejoin="round"/>')
    def line(a, b, sw=0.12, dash=None, stroke=INK):
        da = f' stroke-dasharray="{dash}"' if dash else ""
        els.append(f'<path d="M{a[0]:.2f},{a[1]:.2f} L{b[0]:.2f},{b[1]:.2f}" stroke="{stroke}" stroke-width="{sw}" fill="none"{da}/>')
    def img(key, cx, cy, w=None, h=None, flip=False):
        if key not in meta:
            return
        mw, mh = (v / 10 for v in meta[key]["size_mm"])
        w = w or mw; h = h or mh
        els.append(_img(os.path.join(texdir, meta[key]["file"]), cx - w / 2, cy - h / 2, w, h, flip))

    fr = bodice(sz, front=(view == "front"), ease_chest=10, neck_widen=0.8, neck_lower=0.6)
    yw = fr.pts["CW"][1]
    sk_top = yw
    kind = D["renders"]["skirt"]
    # ---------------- skirt (inserted after the blouse, before the gorset)
    mark0 = len(els)
    wl = (sz.waist + 2) / 2.0
    if kind.startswith("circle"):
        hem_w = wl * 2.4
    elif kind == "gathered_striped":
        hem_w = wl * 1.65
    else:
        hem_w = wl * 1.9
    hem_y = sk_top + L
    sk = [(-wl / 2 - 0.5, sk_top), (wl / 2 + 0.5, sk_top)]
    # wavy hem
    hem = [(hem_w / 2 - hem_w * t, hem_y + 1.2 * math.sin(t * math.pi * (9 if kind.startswith("circle") else 16))) for t in np.linspace(0, 1, 120)]
    skirt = [(-wl / 2 - 0.5, sk_top), (wl / 2 + 0.5, sk_top)] + hem[:1] + hem + [(-hem_w / 2, hem_y)]
    skirt = [(wl / 2 + 0.5, sk_top)] + hem + [(-wl / 2 - 0.5, sk_top)]
    # petticoat lace showing
    pet = [(hem_w / 2 - 0.5 - (hem_w - 1) * t, hem_y + 1.0 + 0.8 * abs(math.sin(t * math.pi * 40))) for t in np.linspace(0, 1, 160)]
    path([(hem_w / 2 - 0.5, hem_y - 1)] + pet + [(-hem_w / 2 + 0.5, hem_y - 1)], "#fbfaf5", sw=0.12)
    els.append(f'<defs><clipPath id="skclip" clipPathUnits="userSpaceOnUse"><path d="{_d(skirt)}"/></clipPath></defs><g clip-path="url(#skclip)">')
    clip_open = True
    if did == "D1":
        path(skirt, P("cochineal"))
        # lower emerald band
        yb = sk_top + L * 0.55
        wb = wl + (hem_w - wl) * 0.55
        low = [(wb / 2, yb)] + hem + [(-wb / 2, yb)]
        path(low, P("emerald"))
        band = [(-wb / 2 - 0.3, yb - 2.5), (wb / 2 + 0.3, yb - 2.5), (wb / 2 + 0.6, yb + 2.5), (-wb / 2 - 0.6, yb + 2.5)]
        path(band, P("ivory"), sw=0.12)
        for k in range(-2, 3):
            img("skirt_band", k * 12.6, yb, 12.6, 3.0)
    elif did == "D2":
        path(skirt, P("emerald"))
        # stripes (vertical, fanning)
        x = -wl / 2
        seq = [(c, w / 10) for c, w in __import__("dressgen.designs", fromlist=["D2_STRIPES"]).D2_STRIPES]
        i = 0
        xt = -wl / 2 - 0.5
        scale = hem_w / (wl + 1)
        while xt < wl / 2 + 0.5:
            c, w = seq[i % len(seq)]
            w *= 0.62
            q = [(xt, sk_top), (xt + w, sk_top), ((xt + w) * scale, hem_y), (xt * scale, hem_y)]
            path(q, P(c), stroke="none", sw=0)
            xt += w; i += 1
        path(skirt, "none")
        yg = hem_y - 4.7
        wg = wl + (hem_w - wl) * ((yg - sk_top) / L)
        for k in range(int(-wg / 2 / 3.6) - 1, int(wg / 2 / 3.6) + 1):
            img("guarda", k * 3.6 + 1.8, yg, 3.6, 5.0)
    elif did == "D3":
        hol = L * 0.30
        yh = hem_y - hol
        path(skirt, "#fbfaf5")
        wb = wl + (hem_w - wl) * 0.7
        path([(wl / 2 + 0.5, sk_top), (wb / 2, yh), (-wb / 2, yh), (-wl / 2 - 0.5, sk_top)], P("garnet"))
        for k in range(-2, 3):
            img("skirt_band", k * 9.0, yh - 3.2, 9.0, 4.0)
        img("holan_edge", 0, hem_y - 1.0, hem_w * 0.95, 2.2)
        for t in np.linspace(-0.45, 0.45, 18):
            line((t * wb, yh + 0.6), (t * hem_w, hem_y - 0.6), 0.08, "0.6,0.4")
    else:
        path(skirt, P("saffron"))
        yf = hem_y - 6.5
        for k in range(-3, 4):
            img("flags", k * 11.0, yf, 11.0, 2.66)
    els.append('</g>')
    # skirt fold lines
    n = 9 if kind.startswith("circle") else 22
    for t in np.linspace(-0.42, 0.42, n):
        a = (t * wl, sk_top + 2.5)
        b = (t * hem_w * 0.98, hem_y - 0.5)
        line(a, b, 0.08)
    # waistband
    path([(-wl / 2 - 0.6, sk_top - 1.5), (wl / 2 + 0.6, sk_top - 1.5), (wl / 2 + 0.6, sk_top + 1.5), (-wl / 2 - 0.6, sk_top + 1.5)],
         {"D1": P("cochineal"), "D2": P("black"), "D3": P("garnet"), "D4": P("saffron")}[did], sw=0.15)
    skirt_els = els[mark0:]
    del els[mark0:]
    # ---------------- top
    skirt_done = False
    if did == "D3":
        els.extend(skirt_els); skirt_done = True
        Wh = (sz.chest + 10) / 2
        Lh = sz.back_waist + 1
        hu = [(-Wh / 2, -1.0), (-6.0, -1.0), (-6.0, 5.5 if view == "front" else 1.5), (6.0, 5.5 if view == "front" else 1.5), (6.0, -1.0), (Wh / 2, -1.0),
              (Wh / 2 + 0.3, Lh), (-Wh / 2 - 0.3, Lh)]
        path(hu, P("garnet"), sw=0.2)
        img("huipil_field", 0, Lh * 0.55, 17.4 * 0.95, 19.2 * 0.95)
        # sawtooth trim at hem and neck
        for k in range(int(Wh / 1.2)):
            x = -Wh / 2 + 0.6 + k * 1.2
            path([(x - 0.5, Lh), (x + 0.5, Lh), (x, Lh + 0.9)], P("emerald"), sw=0.05)
        for k in range(10):
            x = -6 + 0.6 + k * 1.2
            yy = 5.5 if view == "front" else 1.5
            path([(x - 0.5, yy), (x + 0.5, yy), (x, yy + 0.9)], P("emerald"), sw=0.05)
    else:
        hem_b = yw + 0.8
        outline = full_front(fr, hem_b if did != "D2" else hem_b, 1.0)
        blouse = P("ivory")
        # sleeves
        sp, ua = fr.pts["SP"], fr.pts["UA"]
        long = did == "D2"
        for side in (1, -1):
            spp = (sp[0] * side, sp[1]); uap = (ua[0] * side, ua[1])
            pts, band, gath = sleeve_puff(spp, uap, side, length=(22.0 if long else 8.5), puff=(2.6 if long else 2.8))
            path(pts, blouse)
            path(band, blouse, sw=0.15)
            # lace frill
            b0, b1, b2, b3 = band
            fr_pts = [b3] + [(b3[0] + (b2[0] - b3[0]) * t, b3[1] + (b2[1] - b3[1]) * t + 1.4 + 0.5 * abs(math.sin(t * 25))) for t in np.linspace(0, 1, 30)] + [b2]
            path(fr_pts, "#fbfaf5", sw=0.08)
            for a, b in gath:
                line(a, b, 0.07)
            if did == "D2" and view == "front":
                c = ((spp[0] + band[0][0]) / 2 + 1.5 * side, (spp[1] + band[0][1]) / 2 + 2)
                img("sleeve_spray", c[0], c[1], 5.0, 9.9)
        path(outline, blouse, sw=0.18)
        if did == "D1" and view == "front":
            img("poblana_band", 0, fr.pts["CN"][1] + 1.8, 9.0, 2.52)
        if did == "D4":
            # randa collar
            col = []
            for t in np.linspace(math.pi * 0.05, math.pi * 0.95, 30):
                col.append((math.cos(t) * 9.2, -0.5 + math.sin(t) * 6.5 + (2 if view == "front" else 0)))
            inner = [(x * 0.62, y * 0.62 + 0.4) for x, y in reversed(col)]
            path(col + inner, "#fbfaf5", sw=0.12)
            img("randa", 0, 4.5 if view == "front" else 2.5, 13.0, 2.0)
        if view == "back":
            line((0, fr.pts["CN"][1]), (0, hem_b), 0.1)
            for k in range(4):
                els.append(f'<circle cx="0.6" cy="{fr.pts["CN"][1] + 1.5 + k*4.5:.2f}" r="0.45" fill="#e8dcc4" stroke="{INK}" stroke-width="0.06"/>')
        els.extend(skirt_els); skirt_done = True
        # gorset
        if D["renders"]["gorset"]:
            gd = bodice(sz, front=(view == "front"), ease_chest=5, ease_waist=2.5, scye_extra=1.6, neck_widen=1.8, neck_lower=(3.2 if view == "front" else 0.8))
            go = list(gd.neck) + list(gd.shoulder[1:]) + list(gd.armhole[1:]) + [gd.pts["SW"], (0, gd.pts["CW"][1] + 1.5)]
            gfull = go + [(-x, y) for x, y in reversed(go)][1:]
            gcol = P("black") if did == "D2" else P("cobalt")
            path(gfull, gcol, sw=0.2)
            # princess lines
            for side in (1, -1):
                A = gd.armhole[int(len(gd.armhole) * 0.42)]
                line((A[0] * side, A[1]), (0.52 * gd.pts["SW"][0] * side, gd.pts["SW"][1] + 1.5), 0.1, "0.5,0.3", "#888")
            if view == "front":
                if did == "D2":
                    img("gorset_spray", -4.3, (gd.pts["CN"][1] + gd.pts["CW"][1]) / 2 + 0.5, 4.5, 13.7 * 0.8)
                    img("gorset_spray", 4.3, (gd.pts["CN"][1] + gd.pts["CW"][1]) / 2 + 0.5, 4.5, 13.7 * 0.8, flip=True)
                    line((0, gd.pts["CN"][1]), (0, gd.pts["CW"][1] + 1.5), 0.15)
                else:
                    img("gorset_spray", -4.6, (gd.pts["CN"][1] + gd.pts["CW"][1]) / 2 + 0.8, 4.6, 12.4 * 0.85)
                    img("gorset_spray", 4.6, (gd.pts["CN"][1] + gd.pts["CW"][1]) / 2 + 0.8, 4.6, 12.4 * 0.85, flip=True)
                    # sawtooth trim, buttons, lacing
                    for side in (1, -1):
                        for k in range(14):
                            y = gd.pts["CN"][1] + 0.6 + k * 1.15
                            path([(side * 1.0, y), (side * 1.0, y + 1.0), (side * 2.0, y + 0.5)], P("teal"), sw=0.04)
                    for k in range(7):
                        y = gd.pts["CN"][1] + 1.0 + k * 2.3
                        for side in (1, -1):
                            els.append(f'<circle cx="{side*0.55:.2f}" cy="{y:.2f}" r="0.42" fill="{P("rosa") if k%2 else P("teal")}" stroke="{INK}" stroke-width="0.05"/>')
                        line((-0.55, y), (0.55, y + 1.15), 0.12, None, P("rosa")); line((0.55, y + 1.15), (-0.55, y + 2.3), 0.12, None, P("rosa"))
            if did == "D4":
                # peplum tabs
                yt = gd.pts["SW"][1] + 1.5
                for k in range(16):
                    x = -gd.pts["SW"][0] + 0.2 + k * (2 * gd.pts["SW"][0] - 0.4) / 15
                    path([(x - 1.1, yt), (x + 1.1, yt), (x, yt + 2.3)], P("cobalt"), stroke=P("rosa"), sw=0.18)
    if not skirt_done:
        els.extend(skirt_els)
    # ---------------- headpiece flowers + ribbons (front only, small)
    body = "".join(els)
    title = f"{did} {D['title']} — technical flat, {view} (size 110, 1 grid square = 5 cm)"
    grid = "".join(f'<path d="M{x},0 L{x},{H}" stroke="#ddd" stroke-width="0.05"/>' for x in range(0, int(W) + 1, 5))
    grid += "".join(f'<path d="M0,{y} L{W},{y}" stroke="#ddd" stroke-width="0.05"/>' for y in range(0, int(H) + 1, 5))
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W*2}mm" height="{H*2}mm" viewBox="0 0 {W} {H}">'
           f'<rect width="100%" height="100%" fill="white"/>{grid}'
           f'<text x="2" y="4" font-family="DejaVu Sans" font-size="2.2" font-weight="bold">{title}</text>'
           f'{g(body)}</svg>')
    return svg


def build(did):
    d = os.path.join(ROOT, "designs", DESIGNS[did]["slug"], "sketches")
    os.makedirs(d, exist_ok=True)
    for v in ("front", "back"):
        svg = flats(did, v)
        open(os.path.join(d, f"{did}_flat_{v}.svg"), "w").write(svg)
        cairosvg.svg2png(bytestring=svg.encode(), write_to=os.path.join(d, f"{did}_flat_{v}.png"), output_width=1400)
        cairosvg.svg2pdf(bytestring=svg.encode(), write_to=os.path.join(d, f"{did}_flat_{v}.pdf"))


if __name__ == "__main__":
    import sys
    for did in (sys.argv[1:] or list(DESIGNS)):
        build(did)
        print("flats", did)
