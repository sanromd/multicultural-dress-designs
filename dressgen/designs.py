"""The four dress designs: concept, palette, garments, fabrics, embroidery, notions.

Each design is plain data plus a `pieces(size)` function, so new designs can be
added by copying one entry (see .claude/skills/new-dress-design).
"""
from __future__ import annotations

from . import garments as g
from . import compositions as K
from . import charts as C
from .blocks import skirt_length
from .sizes import Size

PALETTE = {
    # name: (hex, note)
    "cochineal": ("#a4161a", "Mexican cochineal red"),
    "emerald": ("#1e7b4a", "Łowicz 1930s green / Mexican jade"),
    "grass": ("#4c9a2a", "Łowicz pasiak light green"),
    "ivory": ("#f2ead8", "warm ivory instead of optical white (kinder to olive skin)"),
    "celeste": ("#6fa8dc", "Argentine celeste, one step deeper than the flag tone"),
    "marigold": ("#f2961e", "cempasúchil / Łowicz orange"),
    "saffron": ("#e9a23b", "skirt base of D4"),
    "rosa": ("#c8186f", "rosa mexicano"),
    "garnet": ("#5a1022", "Tehuana-style velvet ground"),
    "black": ("#161616", "Łowicz gorset velvet"),
    "cobalt": ("#22408f", "Kraków-style gorset velvet / talavera blue"),
    "teal": ("#13706e", "Kraków sawtooth ribbon"),
    "pampa_brown": ("#3b2416", "guarda pampa ground"),
    "cream": ("#e8dcc4", "undyed wool (guarda pampa figures)"),
}

# Łowicz-style stripe sequence for D2 (widths in mm, repeat ~ 62 mm). Original sequence:
# green-dominant ground of the 1930s Łowicz pasiak with Argentine celeste and white stripes.
D2_STRIPES = [("emerald", 14), ("black", 2), ("grass", 8), ("celeste", 5), ("ivory", 2), ("celeste", 5),
              ("grass", 8), ("black", 2), ("marigold", 4), ("teal", 6), ("marigold", 2), ("black", 2), ("emerald", 2)]


def _L(sz):
    return skirt_length(sz, "midi")


DESIGNS = {
    "D1": dict(
        id="D1", slug="d1-dos-chinas", title="Dos Chinas", countries=["Argentina", "Mexico"],
        tagline="The Argentine 'china' and the china poblana share a name, a white blouse, a full skirt and a lace-edged petticoat.",
        story=("Two nineteenth-century figures carry the same word: the china poblana of central Mexico and the "
               "'china' or paisana, companion of the Argentine gaucho. Both wear a white blouse, a full skirt over a "
               "white petticoat whose lace shows at the hem, and a shawl. This dress keeps that shared skeleton. "
               "From Mexico come the two-colour skirt (cochineal red over green), the bead-band embroidery of the "
               "poblana blouse (charted here as counted stitches) and the rebozo; from Argentina come the ceibo flower "
               "in the skirt band, the randa-style lace at the sleeves and the celeste-and-white of the rebozo sash, "
               "a nod to the blue-and-white rebozos of Santa María del Río and to the Argentine flag at the same time."),
        palette=["cochineal", "emerald", "ivory", "celeste", "marigold", "rosa"],
        garments=[
            ("Blouse", "Ivory cotton lawn, short puff sleeves, round neck, back buttons. Poblana bead band (counted cross stitch, 2.5 cm high) straight across the front yoke 2 cm below the neck, and on the 3.2 cm sleeve bands. Narrow cotton or randa lace under the sleeve bands."),
            ("Circle skirt", "Full circle in mid-weight cotton-linen: upper 55 % cochineal red, lower 45 % emerald. The join is covered by a curved 5 cm ivory linen band (four quarters cut on the curve) embroidered with ceibo, dahlia and cempasúchil."),
            ("Petticoat", "White cotton voile, two tiers, 3 cm cotton lace showing 2 cm below the skirt."),
            ("Rebozo sash", "Celeste-and-ivory striped cotton, 25 x 160 cm (110), knotted fringe (rapacejo) 6 cm, tied at the back."),
            ("Hair", "Ivory ribbon bow with one fabric ceibo flower and one dahlia on a clip."),
        ],
        fabrics=[("Cotton lawn, ivory", "blouse"), ("Cotton-linen 55/45 or linen, cochineal red, 180-220 g/m²", "skirt top band"),
                 ("Cotton-linen, emerald", "skirt lower band"), ("Linen tape or strip, ivory, 5 cm", "embroidered band"),
                 ("Cotton voile, white", "petticoat"), ("Cotton, celeste/ivory stripe (or hand-dyed)", "rebozo sash")],
        notions=["4-5 shell or wooden buttons 10 mm (blouse)", "1 button 15 mm (waistband)", "20 mm elastic (petticoat), natural rubber core",
                 "Cotton lace 3 cm x hem length (petticoat)", "Cotton or randa lace 1.5 cm x 2 band lengths (sleeves)",
                 "DMC mouliné cotton per thread key", "Waste canvas 14-count for the counted band"],
        embroidery=["d1_skirt_band", "poblana_band", "randa_collar_chart"],
        machine=["poblana_band"],
        renders=dict(skirt="circle_two_band", top="blouse", gorset=None),
    ),
    "D2": dict(
        id="D2", slug="d2-pampa-i-lowicz", title="Pampa i Łowicz", countries=["Argentina", "Poland"],
        tagline="A Łowicz striped wełniak meets the guarda pampa of the Argentine poncho.",
        story=("The striped woollen skirt of Łowicz (pasiak) changed colour over time: red until about 1914, orange "
               "until the late 1920s, then green, blue and violet once aniline dyes arrived (State Ethnographic Museum, "
               "Warsaw). This design takes the green-dominant 1930s ground and threads Argentine celeste and white "
               "through the stripe sequence. Where a Łowicz skirt has an embroidered ribbon at the hem, this one has the "
               "guarda pampa: the stepped crosses of the Pampean poncho, cream on dark brown between thin red lines. "
               "The black velvet gorset and the blouse sleeves carry Łowicz flat shaded flowers — roses and cornflowers — "
               "with the ceibo of Argentina among them."),
        palette=["emerald", "grass", "celeste", "ivory", "marigold", "black", "pampa_brown", "cream"],
        garments=[
            ("Blouse", "Ivory linen, three-quarter puff sleeves gathered into a band with a cotton lace frill; Łowicz-style sprays on the upper sleeves."),
            ("Gorset", "Black cotton velvet, princess seams, narrow straps so the puff sleeves show, scooped neck, edge-to-edge front with hidden hooks; Łowicz rose, ceibo and cornflower sprays on both fronts."),
            ("Wełniak skirt", "Striped wool challis or fine wool flannel (stripe sequence in the booklet), gathered 2.2:1 into a black velvet waistband; guarda pampa band 4.7 cm above the hem."),
            ("Petticoat", "White cotton voile, two tiers, lace hem (adds swing for parades)."),
            ("Wianek", "Headband with fabric poppy, cornflower, ceibo and Łowicz rose; ribbons in celeste, ivory, emerald and orange, 35 cm long."),
        ],
        fabrics=[("Linen, ivory, 140-160 g/m²", "blouse"), ("Cotton velvet / velveteen, black", "gorset"),
                 ("Wool challis or fine wool flannel, woven or printed stripes", "skirt"), ("Cotton voile, white", "petticoat"),
                 ("Cotton lawn, black", "gorset lining")],
        notions=["4-5 buttons 10 mm (blouse)", "4-5 pairs hooks and eyes (gorset)", "1 button 15 mm (waistband)", "20 mm elastic (petticoat)",
                 "Cotton lace frill 4 cm x 2 cuff lengths", "Satin or grosgrain ribbons 15 mm (cotton or silk), 4 colours x 35 cm", "Covered headband 15 mm",
                 "DMC mouliné cotton per thread key; waste canvas 14-count"],
        embroidery=["d2_sleeve_spray", "d2_gorset_spray", "guarda_pampa"],
        machine=["guarda_pampa"],
        renders=dict(skirt="gathered_striped", top="blouse34", gorset="lowicz"),
    ),
    "D3": dict(
        id="D3", slug="d3-wianek-tehuano", title="Wianek Tehuano", countries=["Poland", "Mexico"],
        tagline="A Tehuana huipil and enagua with Polish flowers, finished with a Kraków eyelet holán and a ribboned wianek.",
        story=("The gala dress of the Isthmus of Tehuantepec is a short huipil and an enagua of velvet, densely "
               "embroidered with flowers and finished at the hem with a starched lace olán. Kraków has its own white "
               "openwork (eyelet) embroidery and the wianek, a wreath of flowers with long ribbons. Here the huipil "
               "field mixes Tehuana cabbage roses with the poppy and the cornflower of Polish meadows; the white holán "
               "is cut with Kraków-style eyelet scallops; the head carries a wianek whose ribbons fly in a parade. "
               "Garnet velvet, magenta and marigold suit olive skin and brown hair."),
        palette=["garnet", "rosa", "marigold", "emerald", "celeste", "ivory"],
        garments=[
            ("Huipil", "Garnet cotton velvet, short and boxy (rectangular construction, fold at the shoulders), square neck large enough to pass over the head, lined in cotton voile; front and back fields of Tehuana roses with poppies and cornflowers in chain stitch; neck and hem edged with a green sawtooth ribbon (Kraków ząbki)."),
            ("Enagua", "Six-gore A-line skirt in garnet cotton velvet or cotton sateen, floral band above the holán."),
            ("Holán", "White cotton batiste, depth 30 % of skirt length, gathered 2.5:1, lower edge in Kraków eyelet scallops (or ready-made cotton broderie anglaise)."),
            ("Petticoat", "White cotton voile, one tier is enough under the holán."),
            ("Wianek", "Wreath of fabric Tehuana rose, poppies and cornflowers with ribbons 35 cm in rosa, marigold, emerald, celeste, red."),
        ],
        fabrics=[("Cotton velvet, garnet", "huipil and enagua"), ("Cotton lawn, garnet", "skirt placket (velvet is too thick)"), ("Cotton voile, ivory", "huipil lining"),
                 ("Cotton batiste, white", "holán"), ("Cotton voile, white", "petticoat")],
        notions=["Sawtooth (ric-rac or folded-point) ribbon 12 mm, green, 2 x neck + 2 x hem length", "1 button 15 mm (waistband)",
                 "Ready-made cotton broderie anglaise 8-10 cm (if the eyelet edge is not embroidered)", "Ribbons 15 mm x 5 colours x 35 cm",
                 "DMC perlé no. 5 or mouliné cotton for chain stitch (or machine chain)"],
        embroidery=["d3_huipil_field", "d3_skirt_band", "d3_holan_edge"],
        machine=[],
        renders=dict(skirt="gored_holan", top="huipil", gorset=None),
    ),
    "D4": dict(
        id="D4", slug="d4-tres-patrias", title="Tres Patrias · Trzy Ojczyzny", countries=["Argentina", "Poland", "Mexico"],
        tagline="A Kraków gorset with three nations' flowers, a randa collar, and a twirling skirt bordered with papel picado and wycinanki.",
        story=("The gorset follows the cut of a Kraków bodice from Przewóz (Ethnographic Museum in Kraków, bought in "
               "1933): sleeveless, edge-to-edge front, sawtooth ribbons beside the opening, covered buttons and a "
               "peplum of folded tabs. On cobalt velvet it carries the flowers of all three homelands: poppy and "
               "cornflower (Poland), dahlia and cempasúchil (Mexico), ceibo (Argentina). The blouse collar is a "
               "randa-style lace from Tucumán. The saffron circle skirt — the best twirl of the four — is bordered "
               "with appliqué flags that are at once Mexican papel picado and Polish wycinanki paper cuts."),
        palette=["cobalt", "saffron", "ivory", "teal", "rosa", "emerald", "cochineal", "celeste"],
        garments=[
            ("Blouse", "Ivory cotton batiste, short puff sleeves, flat collar in randa lace (commissioned) or batiste edged with lace."),
            ("Gorset", "Cobalt cotton velvet, Kraków cut: princess seams, narrow straps, edge-to-edge front with hidden hooks and stitched-down decorative lacing, teal sawtooth ribbon beside the opening, covered buttons, peplum of folded tabs bound in rosa; three-nation flower spray on each side-front panel."),
            ("Circle skirt", "Full circle in saffron linen or cotton-linen; appliqué border of cut-work flags (papel picado x wycinanki: 32 at size 110, 36 at 122, 44 at 152) in emerald, rosa, cobalt and orange hanging from a brown cord, 6 cm above the hem."),
            ("Petticoat", "White cotton voile, two tiers, lace hem."),
            ("Wianek", "Wreath with poppy, cornflower, dahlia, cempasúchil and ceibo; ribbons in three pairs of flag colours: white-red, green-white-red, celeste-white."),
        ],
        fabrics=[("Cotton batiste, ivory", "blouse"), ("Cotton velvet / velveteen, cobalt", "gorset"), ("Cotton lawn, ivory", "gorset lining"),
                 ("Linen or cotton-linen, saffron", "skirt"), ("Cotton poplin in 4 colours (fat quarters)", "appliqué flags"),
                 ("Cotton voile, white", "petticoat")],
        notions=["Randa lace collar (commission) or 2 cm cotton lace", "4-5 buttons 10 mm (blouse)", "4-5 hooks and eyes (gorset)",
                 "Teal sawtooth ribbon 12 mm, 2 x front length", "8-10 fabric-covered buttons 11 mm (decorative, sewn flat)",
                 "Narrow rosa cotton cord or bias, stitched down (decorative lacing)", "Fusible web (cotton-compatible) for appliqué",
                 "Ribbons 15 mm, 6 colours x 35 cm", "1 button 15 mm (waistband)", "20 mm elastic (petticoat)"],
        embroidery=["d4_gorset_spray", "cutwork_flags", "randa_collar_chart"],
        machine=[],
        renders=dict(skirt="circle_cutwork", top="blouse", gorset="krakow"),
    ),
}


_INTERFACING_USE = {"D1": "sew-in interfacing: waistband, blouse button stand",
                    "D2": "sew-in interfacing: waistband, blouse button stand, gorset fronts",
                    "D3": "sew-in interfacing: waistband",
                    "D4": "sew-in interfacing: waistband, blouse button stand, gorset fronts"}
for _k, _u in _INTERFACING_USE.items():
    DESIGNS[_k]["fabrics"].append(("Silk organza or cotton organdy, white", _u))


def pieces(design_id: str, sz: Size):
    L = _L(sz)
    d = design_id
    out = []
    if d == "D1":
        # sleeve band 3.2 cm finished: the counted bead band is 2.5 cm high (draft 1 band was 2.0 cm)
        out += g.blouse(sz, "D1-A", sleeve_style="puff_short", fabric="cotton lawn, ivory", band_w=3.2)
        out += g.circle_skirt_quarters(sz, "D1-B", L, "cotton-linen", bands=[(round(L * 0.55, 1), "cotton-linen, cochineal"), (round(L * 0.45, 1), "cotton-linen, emerald")], hem=1.0)
        out.append(g.waistband(sz, "D1-C", "cotton-linen, cochineal"))
        out += [g.waistband_interfacing(sz, "D1-C-i"), g.placket("D1-K", "cotton-linen, cochineal")]
        out += g.petticoat(sz, "D1-P", L + 2.0)   # lace shows 2 cm below the skirt
        out.append(g.sash("D1-S", "Rebozo sash", round(sz.waist * 2.9, 0), 25.0 + (sz.height - 110) * 0.15, "cotton stripe celeste/ivory", note="fringe 6 cm knotted, not in the size"))
        import math as _m
        r_join = (sz.waist + 0.5) / (2 * _m.pi) + round(L * 0.55, 1)
        out.append(g.ring_band(sz, "D1-E", r_join, 5.0, "linen, ivory", name="Embroidered band (curved, over the join)"))
    elif d == "D2":
        out += g.blouse(sz, "D2-A", sleeve_style="puff_34", fabric="linen, ivory")
        out += g.gorset(sz, "D2-G", fabric="cotton velvet, black", tabs=False)
        out += g.gathered_skirt(sz, "D2-B", L, 2.2, "wool, striped (pasiak)", hem=4.0, panels=2, name="Wełniak skirt")
        out.append(g.waistband(sz, "D2-C", "cotton velvet, black"))
        out += [g.waistband_interfacing(sz, "D2-C-i"), g.placket("D2-K", "wool, striped (pasiak)")]
        out += g.petticoat(sz, "D2-P", L + 2.0)
    elif d == "D3":
        out += g.huipil(sz, "D3-H", fabric="cotton velvet, garnet")
        hol = round(L * 0.30, 1)
        out += g.gored_skirt(sz, "D3-B", L - hol + 1.0, 6, 2.4, "cotton velvet, garnet")
        hem_circ = (sz.waist + 2.0) * 2.4
        out.append(g.ruffle("D3-R", "Holán (white ruffle)", hem_circ * 2.5, hol, "cotton batiste, white", hem=0.0, panels=3 if hem_circ * 2.5 > 280 else 2))
        out.append(g.waistband(sz, "D3-C", "cotton velvet, garnet"))
        out += [g.waistband_interfacing(sz, "D3-C-i"), g.placket("D3-K", "cotton lawn, garnet (velvet is too thick for a placket)")]
        out += g.petticoat(sz, "D3-P", L - 3.0)   # hidden under the holán
    elif d == "D4":
        out += g.blouse(sz, "D4-A", sleeve_style="puff_short", collar=True, fabric="cotton batiste, ivory")
        out += g.gorset(sz, "D4-G", fabric="cotton velvet, cobalt", tabs=True)
        out += g.circle_skirt_quarters(sz, "D4-B", L, "linen, saffron")
        out.append(g.waistband(sz, "D4-C", "linen, saffron"))
        out += [g.waistband_interfacing(sz, "D4-C-i"), g.placket("D4-K", "linen, saffron")]
        out += g.petticoat(sz, "D4-P", L + 2.0)
    _mark_placements(design_id, sz, out)
    return out


def _mark_placements(design_id, sz, out):
    """Draw each embroidery placement on its pattern piece (outline + label)."""
    from .placement import placements
    P = {p.code: p for p in out}
    for pl in placements(design_id, sz.code, out, sz):
        pc = P[pl.piece]
        for g in getattr(pl.geom, "geoms", [pl.geom]):
            if g.geom_type != "Polygon" or g.is_empty:
                continue
            g = g.simplify(0.08)
            pc.lines.append(("place", [tuple(map(float, c)) for c in g.exterior.coords]))
        c = pl.geom.representative_point()
        pc.labels.append((f"embroidery {pl.key} {'(x' + format(pl.scale, '.2f') + ')' if pl.scale != 1.0 else ''}".strip(),
                          (float(c.x), float(pl.geom.bounds[3]) + 0.8), 0.3))


def embroidery_assets(design_id: str):
    """Return [(key, kind, object)] where kind is 'motif', 'chart' or 'cutwork'."""
    d = DESIGNS[design_id]
    out = []
    for k in d["embroidery"]:
        if k == "guarda_pampa":
            out.append((k, "chart", C.guarda_pampa(6)))
        elif k == "poblana_band":
            out.append((k, "chart", C.poblana_band(8)))
        elif k == "randa_collar_chart":
            out.append((k, "chart", C.randa_collar_chart()))
        elif k == "cutwork_flags":
            out.append((k, "cutwork", None))
        else:
            out.append((k, "motif", getattr(K, k)()))
    out.append((f"wianek_{design_id.lower()}", "motif", K.wianek_flowers(design_id.lower())))
    return out
