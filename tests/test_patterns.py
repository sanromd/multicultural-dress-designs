"""Seam-matching checks for the generated patterns (run: python -m pytest -q tests)."""
import math

import pytest

from dressgen import designs as DZ
from dressgen.blocks import bodice, sleeve
from dressgen.geom import polylen
from dressgen.sizes import SIZES, ORDER

pieces = DZ.pieces


def seams(did, s):
    return {p.code: p for p in DZ.pieces(did, SIZES[s])}


@pytest.mark.parametrize("s", ORDER)
def test_gorset_princess_seams_match(s):
    for did in ("D2", "D4"):
        P = seams(did, s)
        for c, sd in (("1", "2"), ("3", "4")):
            a = polylen(P[f"{did}-G-{c}"].edge("princess").pts)
            b = polylen(P[f"{did}-G-{sd}"].edge("princess").pts)
            assert abs(a - b) < 0.3, (did, s, c, a, b)


@pytest.mark.parametrize("s", ORDER)
def test_gorset_side_and_shoulder(s):
    P = seams("D4", s)
    fs = polylen(P["D4-G-2"].edge("side").pts)
    bs = polylen(P["D4-G-4"].edge("side").pts)
    assert abs(fs - bs) < 0.5, (fs, bs)
    f = polylen(P["D4-G-1"].edge("shoulder").pts)
    b = polylen(P["D4-G-3"].edge("shoulder").pts)
    assert 0.0 <= b - f <= 0.6, (f, b)   # back shoulder carries up to 0.6 cm ease


@pytest.mark.parametrize("s", ORDER)
def test_blouse_side_seams_match(s):
    P = seams("D4", s)
    f = polylen(P["D4-A-1"].edge("side").pts)
    b = polylen(P["D4-A-2"].edge("side").pts)
    assert abs(f - b) < 0.8, (f, b)


@pytest.mark.parametrize("s", ORDER)
def test_set_in_sleeve_cap_ease(s):
    sz = SIZES[s]
    fr = bodice(sz, True, ease_chest=10)
    bk = bodice(sz, False, ease_chest=10)
    ah = polylen(fr.armhole) + polylen(bk.armhole)
    sd = sleeve(sz, ah, ease=1.0, armhole_depth=fr.pts["UA"][1] - fr.pts["SP"][1])
    cap = polylen(sd.cap_back) + polylen(sd.cap_front)
    assert abs(cap - ah - 1.0) < 0.1


@pytest.mark.parametrize("s", ORDER)
def test_waistband_fits_skirt(s):
    sz = SIZES[s]
    for did in DZ.DESIGNS:
        P = seams(did, s)
        wb = [p for p in P.values() if p.name == "Waistband"][0]
        x0, y0, x1, y1 = wb.bounds(with_sa=False)
        assert abs((x1 - x0) - (sz.waist + 2 + 3 + 2)) < 0.01


def test_circle_skirt_waist_length():
    sz = SIZES["110"]
    P = seams("D4", "110")
    q = P["D4-B-1"]
    w = polylen(q.edge("waist").pts) * 4
    # drafted 1.5 cm under the waistband length: the bias edge stretches when sewn
    assert abs(w - (sz.waist + 0.5)) < 0.2


def test_huipil_goes_over_the_head():
    for code, sz in SIZES.items():
        h = [p for p in pieces("D3", sz) if p.code == "D3-H-1"][0]
        neck = [l for k, l in h.lines if k == "place"][0]   # CF -> corner -> corner -> CB (half)
        perim = 2 * polylen(neck)
        assert perim >= sz.head + 5.0, (code, perim, sz.head)


def test_gorset_strap_inside_blouse_shoulder():
    for code, sz in SIZES.items():
        P = {p.code: p for p in pieces("D4", sz)}
        g_sp = P["D4-G-1"].edge("shoulder").pts[-1][0]
        b_sp = P["D4-A-1"].edge("shoulder").pts[-1][0]
        assert b_sp - g_sp >= 2.0, (code, g_sp, b_sp)


def test_petticoat_lace_shows_2cm():
    from dressgen.blocks import skirt_length
    sz = SIZES["110"]
    P = {p.code: p for p in pieces("D1", sz)}
    t1 = P["D1-P-1"].bounds()[3] - P["D1-P-1"].bounds()[1] - 3.0 - 1.0   # minus casing, SA
    t2 = P["D1-P-2"].bounds()[3] - P["D1-P-2"].bounds()[1] - 1.0 - 1.0   # minus SA, lace seam
    assert abs(t1 + t2 + 3.0 - (skirt_length(sz) + 2.0)) < 0.3


def test_d1_band_matches_join():
    import math
    sz = SIZES["110"]
    P = {p.code: p for p in pieces("D1", sz)}
    join = polylen(P["D1-B-1"].edge("join_out").pts)
    band_mid = (polylen(P["D1-E"].edge("inner").pts) + polylen(P["D1-E"].edge("outer").pts)) / 2
    assert abs(join - band_mid) < 0.3


# ---------------------------------------------------------------- custom measurements and web app
def _interp(h):
    """Measurements between the chart sizes (linear in height), as a seamstress would measure them."""
    from dressgen.sizes import SIZES as S
    a, b = (S["110"], S["122"]) if h <= 122 else (S["122"], S["152"])
    t = (h - a.height) / (b.height - a.height)
    keys = ("height", "chest", "waist", "hip", "back_waist", "arm", "outside_leg", "shoulder")
    return {k: round(getattr(a, k) + t * (getattr(b, k) - getattr(a, k)), 1) for k in keys}


def test_custom_size_equals_chart_size():
    from dressgen.sizes import custom_size
    m = {k: getattr(SIZES["110"], k) for k in ("height", "chest", "waist", "hip", "back_waist", "arm", "outside_leg", "shoulder")}
    sz = custom_size(code="110", **m)
    for did in ("D1", "D2", "D3", "D4"):
        a = {p.code: p.cut_outline() for p in pieces(did, SIZES["110"])}
        b = {p.code: p.cut_outline() for p in pieces(did, sz)}
        assert a.keys() == b.keys()
        for k in a:
            assert len(a[k]) == len(b[k]) and max(abs(x - u) + abs(y - w) for (x, y), (u, w) in zip(a[k], b[k])) < 1e-9


def test_custom_sizes_pass_all_checks():
    from dressgen import checks
    from dressgen.sizes import custom_size
    for h in (104, 110, 116, 128, 140):
        sz = custom_size(**_interp(h))
        for did in ("D1", "D2", "D3", "D4"):
            ps = pieces(did, sz)
            bad = [t for ok, t in checks.run(did, sz, ps) if not ok]
            assert not bad, (h, did, bad)


def test_web_generate_json():
    import json
    from dressgen import web
    d = json.loads(web.generate("D2", dict(_interp(116), head=52, neck=27.5)))
    assert d["size"] == "custom" and len(d["pieces"]) >= 15 and all(c["ok"] for c in d["checks"])
    assert d["measurements"]["head"]["source"] == "measured" and d["measurements"]["wrist"]["source"] == "estimated"
    assert all(len(p["outline"]) >= 4 for p in d["pieces"])


def test_every_skirt_has_placket_and_notches():
    for did in ("D1", "D2", "D3", "D4"):
        ps = {p.code: p for p in pieces(did, SIZES["110"])}
        assert f"{did}-K" in ps and f"{did}-C-i" in ps
        assert sum(len(e.notches) for e in ps[f"{did}-C"].edges) >= 10


def test_geometry_js():
    import shutil, subprocess, pathlib
    node = shutil.which("node")
    if not node:
        import pytest
        pytest.skip("node not installed")
    root = pathlib.Path(__file__).resolve().parents[1]
    r = subprocess.run([node, str(root / "tests" / "geometry_test.js")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
