"""Seam-matching checks for the generated patterns (run: python -m pytest -q tests)."""
import math

import pytest

from dressgen import designs as DZ
from dressgen.blocks import bodice, sleeve
from dressgen.geom import polylen
from dressgen.sizes import SIZES, ORDER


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
    assert abs(w - (sz.waist + 2)) < 0.2
