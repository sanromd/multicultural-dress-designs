"""One A4 booklet per dress for the seamstress (reportlab), second draft.

Layout: a coloured header band with the design and section on every page, a cover with
the illustration, a contents page with the garments and the shopping list, then
illustrations, technical flats with numbered callouts, sizes and fitting, fabrics and
machine settings, pattern pieces, cutting layouts, construction, embroidery (stitched
art, placement diagram, thread and skein table per motif), print, safety and sources.
"""
from __future__ import annotations

import json
import math
import os
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, CondPageBreak, Flowable, Frame, Image, KeepTogether, NextPageTemplate,
                                PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle)

from . import charts as C
from . import compositions as K
from . import embroidery as E
from . import seamstress as SM
from . import text as TX
from .blocks import skirt_length
from .designs import DESIGNS, PALETTE, D2_STRIPES
from .sizes import SIZES, ORDER

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", FONTS + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", FONTS + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVS", FONTS + "DejaVuSerif.ttf"))
pdfmetrics.registerFont(TTFont("DVSI", FONTS + ("DejaVuSerif-Italic.ttf" if os.path.exists(FONTS + "DejaVuSerif-Italic.ttf") else "DejaVuSerif.ttf")))


ACCENT = {"D1": "#a4161a", "D2": "#1e7b4a", "D3": "#5a1022", "D4": "#22408f"}
INK = colors.HexColor("#231f1d")
MUTED = colors.HexColor("#6b625b")
PAPER = colors.HexColor("#f7f3ea")

H1 = ParagraphStyle("H1", fontName="DVB", fontSize=17, leading=21, spaceAfter=6, textColor=INK)
H2 = ParagraphStyle("H2", fontName="DVB", fontSize=12, leading=15, spaceBefore=7, spaceAfter=4, textColor=INK)
H3 = ParagraphStyle("H3", fontName="DVB", fontSize=9.6, leading=12, spaceBefore=5, spaceAfter=2, textColor=INK)
BODY = ParagraphStyle("B", fontName="DVS", fontSize=9.2, leading=12.8, textColor=INK)
LEAD = ParagraphStyle("L", fontName="DVSI", fontSize=10.5, leading=14.5, textColor=MUTED, spaceAfter=6)
SMALL = ParagraphStyle("S", fontName="DV", fontSize=7.6, leading=9.8, textColor=INK)
TINY = ParagraphStyle("T", fontName="DV", fontSize=6.8, leading=8.6, textColor=MUTED)
STEP = ParagraphStyle("ST", fontName="DV", fontSize=8.6, leading=11.4, leftIndent=14, firstLineIndent=-14, textColor=INK, spaceAfter=1.5)
CAP = ParagraphStyle("C", fontName="DV", fontSize=7.2, leading=9, alignment=TA_CENTER, textColor=MUTED)
TITLE = ParagraphStyle("TT", fontName="DVB", fontSize=34, leading=38, textColor=colors.white)
SUBT = ParagraphStyle("SU", fontName="DVS", fontSize=12, leading=16, textColor=colors.white)


class Section(Flowable):
    """Zero-size marker: sets the section name shown in the page header."""
    def __init__(self, name):
        super().__init__()
        self.name = name
        self.width = self.height = 0

    def draw(self):
        self.canv._section = self.name


def P(t, st=BODY):
    return Paragraph(t, st)


def _embed_copy(path, max_px=1600):
    from PIL import Image as PI
    im = PI.open(path)
    if max(im.size) <= max_px and path.lower().endswith(".jpg"):
        return path
    import hashlib
    import tempfile
    key = hashlib.sha1(f"{os.path.abspath(path)}:{os.path.getmtime(path)}:{max_px}".encode()).hexdigest()[:16]
    out = os.path.join(tempfile.gettempdir(), f"booklet2_{key}.jpg")
    if not os.path.exists(out):
        im = im.convert("RGB")
        im.thumbnail((max_px, max_px), PI.LANCZOS)
        im.save(out, "JPEG", quality=88)
    return out


def img(path, width_mm, max_h_mm=None, max_px=1600):
    from PIL import Image as PI
    w, h = PI.open(path).size
    path = _embed_copy(path, max_px)
    W = width_mm * mm
    Hh = W * h / w
    if max_h_mm and Hh > max_h_mm * mm:
        Hh = max_h_mm * mm
        W = Hh * w / h
    return Image(path, width=W, height=Hh)


def tbl(data, widths, header=True, font=7.4, accent="#efe8da", zebra=True):
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1 if header else 0)
    st = [("FONT", (0, 0), (-1, -1), "DV", font), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("LINEBELOW", (0, 0), (-1, -1), 0.25, colors.HexColor("#d6cfc2")),
          ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3),
          ("TOPPADDING", (0, 0), (-1, -1), 2), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]
    if header:
        st += [("FONT", (0, 0), (-1, 0), "DVB", font), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(accent)),
               ("LINEBELOW", (0, 0), (-1, 0), 0.8, INK)]
    if zebra:
        for r in range(1 if header else 0, len(data)):
            if r % 2 == 0:
                st.append(("BACKGROUND", (0, r), (-1, r), colors.HexColor("#faf8f3")))
    t.setStyle(TableStyle(st))
    return t


def _dark(h):
    h = h.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.299 * r + 0.587 * g + 0.114 * b < 120


ILLUSTRATION_DIFFS = {
    "D1": ["The rebozo ties at centre back only, not at the front.", "The blouse back has no bead band.", "The skirt is a circle skirt: smooth at the waist, bias folds at the hem."],
    "D2": ["The gorset back is plain velvet, with no flower sprays.", "The wreath ribbons hang down the back only."],
    "D3": ["The huipil has no sleeves: it is a rectangle folded at the shoulder with slit arm openings.", "Five short ribbons hang down the back only."],
    "D4": ["The flower sprays sit on the side-front panels.", "The gorset back is plain velvet with the tabs only: no lacing, buttons or sprays.", "The flags hang 6 cm above the hem."],
}
for _d in ILLUSTRATION_DIFFS:
    ILLUSTRATION_DIFFS[_d] = ILLUSTRATION_DIFFS[_d] + ["The twirl view is drawn from the front; the skirt opens to a full circle."]


def finished_measurements(did):
    rows = [["Measurement (cm)"] + [f"{s} ({SIZES[s].us_label})" for s in ORDER]]

    def row(name, f):
        rows.append([name] + [f(SIZES[s]) for s in ORDER])
    row("Height", lambda z: f"{z.height:.0f}")
    row("Chest / waist / hip (body)", lambda z: f"{z.chest:.0f} / {z.waist:.0f} / {z.hip:.0f}")
    row("Back waist length (body)", lambda z: f"{z.back_waist:.1f}")
    row("Head girth (inferred, measure)", lambda z: f"{z.head:.1f}")
    row("Skirt length, waist to hem (finished)", lambda z: f"{skirt_length(z):.1f}")
    row("Floor clearance (outside leg - skirt)", lambda z: f"{z.outside_leg - skirt_length(z):.1f}")
    if did in ("D1", "D2", "D4"):
        row("Blouse chest (finished, +10 ease)", lambda z: f"{z.chest + 10:.0f}")
    if did in ("D2", "D4"):
        row("Gorset chest / waist (finished)", lambda z: f"{z.chest + 7:.0f} / {z.waist + 3:.0f}")
    if did == "D3":
        row("Huipil width x length (finished)", lambda z: f"{(z.chest + 10) / 2:.1f} x {z.back_waist + 1:.1f}")
        row("Holán depth (30 % of skirt)", lambda z: f"{skirt_length(z) * 0.3:.1f}")
    row("Waistband (finished + 3 cm underlap)", lambda z: f"{z.waist + 2:.0f} + 3")
    return rows


# --------------------------------------------------------------------------- threads
def motif_counts(did, size="110"):
    """(motif, multiplier, fabric) for every embroidered area of one dress at one size."""
    from . import designs as DZ
    from .placement import placements
    sz = SIZES[size]
    ps = DZ.pieces(did, sz)
    P = {p.code: p for p in ps}
    pls = placements(did, size, ps)
    out = []
    for pl in pls:
        k = pl.key
        if k == "d2_sleeve_spray":
            out.append((K.d2_sleeve_spray(), 2 * pl.scale ** 2, "linen"))
        elif k == "d2_gorset_spray":
            out.append((K.d2_gorset_spray(), 2 * pl.scale ** 2, "velvet"))
        elif k == "d4_gorset_spray":
            out.append((K.d4_gorset_spray(), 2 * pl.scale ** 2, "velvet"))
        elif k == "d3_huipil_field":
            out.append((K.d3_huipil_field(), pl.scale ** 2, "velvet"))
        elif k == "d3_skirt_band":
            circ = 6 * (P["D3-B-1"].bounds()[2] - P["D3-B-1"].bounds()[0]) * 10
            out.append((K.d3_skirt_band(), circ / 343.0, "velvet"))
        elif k == "d3_holan_edge":
            L = (P["D3-R"].bounds()[2] - P["D3-R"].bounds()[0]) * 10 * (3 if "3" in P["D3-R"].cut else 2)
            out.append((K.d3_holan_edge(), L / 244.0, "batiste"))
        elif k == "d1_skirt_band":
            circ = 2 * math.pi * (pl.geom.bounds[2] - 2.5) * 10
            out.append((K.d1_skirt_band(), circ / 364.0, "linen"))
    return out


def thread_table(did, size="110"):
    """Per thread: DMC, colour, stitches, area cm², skeins (estimate)."""
    acc = {}
    for m, mult, fab in motif_counts(did, size):
        for (th, st), a in SM.motif_areas(m).items():
            k = th
            d = acc.setdefault(k, dict(area=0.0, sk=0.0, st=set()))
            d["area"] += a * mult
            d["sk"] += SM.skeins(a * mult, st, fab)
            d["st"].add(st)
    # counted bands: count cells per colour
    if did in ("D1", "D2"):
        from . import designs as DZ
        from .placement import placements
        ps = DZ.pieces(did, SIZES[size])
        for pl in placements(did, size, ps):
            if pl.key not in ("poblana_band", "guarda_pampa"):
                continue
            ch = C.poblana_band(8) if pl.key == "poblana_band" else C.guarda_pampa(6)
            cols = len(ch["grid"][0])
            length_cm = (pl.geom.bounds[2] - pl.geom.bounds[0])
            mult = {"D1-A-1": 2, "D1-A-4": 2, "D2-B-1": 2}.get(pl.piece, 1)
            n_rep = length_cm * mult / (cols * 0.1814)
            for row in ch["grid"]:
                for c in row:
                    if c in ch["key"]:
                        th = ch["key"][c][0]
                        d = acc.setdefault(th, dict(area=0.0, sk=0.0, st=set()))
                        a = 0.1814 ** 2 * 100 * n_rep
                        d["area"] += a
                        d["sk"] += SM.skeins(a, "cross", "linen")
                        d["st"].add("cross")
    rows = []
    for th, d in sorted(acc.items(), key=lambda kv: -kv[1]["area"]):
        rows.append((E.THREADS[th][1], th, E.THREADS[th][0], ", ".join(sorted(d["st"])), d["area"] / 100.0, max(1, math.ceil(d["sk"]))))
    return rows


# --------------------------------------------------------------------------- build
def build(did):
    from .flats import CALLOUTS
    D = DESIGNS[did]
    acc = ACCENT[did]
    base = os.path.join(ROOT, "designs", D["slug"])
    rep = json.load(open(os.path.join(base, "build_report.json")))
    man = json.load(open(os.path.join(base, "embroidery", "manifest.json")))
    plc = json.load(open(os.path.join(base, "embroidery", "placement", "placements.json")))
    out = os.path.join(base, "booklet")
    os.makedirs(out, exist_ok=True)
    fn = os.path.join(out, f"{did}_{D['slug']}_booklet.pdf")
    W, H = A4
    M = 15 * mm

    def header(c, doc):
        c.saveState()
        c.setFillColor(colors.HexColor(acc))
        c.rect(0, H - 11 * mm, W, 11 * mm, stroke=0, fill=1)
        c.setFillColor(colors.white)
        c.setFont("DVB", 8.5)
        c.drawString(M, H - 7.2 * mm, f"{did}  ·  {D['title']}")
        c.setFont("DV", 8)
        c.drawRightString(W - M, H - 7.2 * mm, getattr(c, "_section", ""))
        c.setFillColor(MUTED)
        c.setFont("DV", 6.8)
        c.drawString(M, 8 * mm, f"Seamstress booklet · second draft · 29 Dec 2026 · " + " · ".join(D["countries"]))
        c.drawRightString(W - M, 8 * mm, f"{doc.page}")
        c.restoreState()

    def cover(c, doc):
        c.saveState()
        c.setFillColor(colors.HexColor(acc))
        c.rect(0, H - 70 * mm, W, 70 * mm, stroke=0, fill=1)
        c.restoreState()

    doc = BaseDocTemplate(fn, pagesize=A4, leftMargin=M, rightMargin=M, topMargin=17 * mm, bottomMargin=14 * mm,
                          title=f"{did} {D['title']} — seamstress booklet", author="Multicultural dress designs")
    frame = Frame(M, 14 * mm, W - 2 * M, H - 31 * mm, id="f", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    cframe = Frame(M, 14 * mm, W - 2 * M, H - 20 * mm, id="c", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    doc.addPageTemplates([PageTemplate("cover", [cframe], onPage=cover), PageTemplate("body", [frame], onPage=header)])
    R = lambda v: os.path.join(base, "renders", f"{did}_{v}.png")
    SK = lambda n: os.path.join(base, "sketches", n)
    EMB = lambda n: os.path.join(base, "embroidery", n)
    CW = (W - 2 * M) / mm          # content width in mm (180)
    S = []

    # ================================================================ cover
    S += [Spacer(1, 6 * mm), P(D["title"], TITLE), Spacer(1, 2 * mm),
          P(" · ".join(D["countries"]) + " — girl's festival dress for parades and cultural afternoons", SUBT), Spacer(1, 1 * mm),
          P("Sizes 110 (5T, base fit), 122 (7T) and 152 (12)", SUBT), Spacer(1, 16 * mm)]
    left = img(R("front"), 104, 182) if os.path.exists(R("front")) else Spacer(1, 1)
    right = []
    for v in ("back", "twirl"):
        if os.path.exists(R(v)):
            right += [img(R(v), 66, 88), P(v, CAP), Spacer(1, 2 * mm)]
    t = Table([[left, right]], colWidths=[110 * mm, 70 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
    S += [t, Spacer(1, 3 * mm), P(f"<i>{D['tagline']}</i>", LEAD)]
    S += [NextPageTemplate("body"), PageBreak()]

    # ================================================================ contents / at a glance
    S += [Section("Contents"), P("Contents and the dress at a glance", H1)]
    toc = [("1", "Concept, story and colours"), ("2", "Illustrations"), ("3", "Technical flats with callouts"),
           ("4", "Sizes, finished measurements and fitting"), ("5", "Fabrics, notions, threads and machine settings"),
           ("6", "Pattern pieces and seam allowances"), ("7", "Cutting layouts"), ("8", "Construction"),
           ("9", "Embroidery: stitched art, placement, threads"), ("10", "Figurine, safety, care, decisions and sources")]
    S.append(tbl([["", "Section"]] + [[a, b] for a, b in toc], [10, 90], font=8.2, zebra=False))
    S += [Spacer(1, 4 * mm), P("Garments", H2)]
    S.append(tbl([["Garment", "Description"]] + [[P(f"<b>{a}</b>", SMALL), P(b, SMALL)] for a, b in D["garments"]], [32, 148]))
    S += [P("Shopping list (all sizes)", H2)]
    rows = [["Fabric", "Use"] + [f"{s}" for s in ORDER]]
    for fab, use in D["fabrics"]:
        q = []
        for s in ORDER:
            lay = rep["layouts"][s]
            match = [v for k, v in lay.items() if k.split(",")[0].split(" (")[0].lower() in fab.lower() or fab.lower().split(",")[0] in k.lower()]
            if match:
                q.append(f"{match[0]['buy_m']} m")
            elif "lining" in use:
                q.append("as shell")
            elif "fat quarter" in fab:
                q.append("4 × FQ")
            else:
                q.append("—")
        rows.append([P(fab, SMALL), P(use, SMALL)] + q)
    S.append(tbl(rows, [70, 50, 20, 20, 20]))
    S.append(P("Metres at 140-150 cm width from the cutting layouts (section 7) plus 10 %. Embroidered pieces include a 5 cm frame margin. Estimates (computed, not cut).", TINY))
    thr = thread_table(did)
    if thr:
        S += [P("Embroidery threads, size 110 (estimate)", H3)]
        S.append(P(", ".join(f"DMC {d} × {n}" for d, _, _, _, _, n in thr) + " skeins.", SMALL))
    S.append(PageBreak())

    # ================================================================ 1 concept
    S += [Section("1  Concept"), P("1  Concept, story and colours", H1), P(D["tagline"], LEAD), P(D["story"]), Spacer(1, 3 * mm),
          P("Design brief points", H2),
          P("Occasion: parades and cultural afternoons. Movement: every skirt swings — full circle, 2.2 : 1 gathers, or a 2.5 : 1 holán — and the "
            "wianek ribbons and the rebozo move as she walks. Fibres: cotton, linen and wool (exceptions in section 10). Colour: warm, saturated "
            "tones and warm ivory instead of optical white, chosen for olive skin, brown eyes and brown hair.")]
    S += [P("Palette", H2)]
    sw = []
    for k in D["palette"]:
        hx, note = PALETTE[k]
        cell = Table([[""], [P(f"<b>{k}</b><br/>{hx}", TINY)], [P(note, TINY)]], colWidths=[28 * mm], rowHeights=[16 * mm, None, None])
        cell.setStyle(TableStyle([("BACKGROUND", (0, 0), (0, 0), colors.HexColor(hx)), ("LEFTPADDING", (0, 0), (-1, -1), 1),
                                  ("BOX", (0, 0), (0, 0), 0.3, colors.HexColor("#999"))]))
        sw.append(cell)
    rows_sw = [sw[i:i + 6] for i in range(0, len(sw), 6)]
    for r in rows_sw:
        tt = Table([r + [""] * (6 - len(r))], colWidths=[30 * mm] * 6)
        tt.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
        S.append(tt)
    if did == "D2":
        S += [P("Stripe sequence, one repeat (mm)", H3), P(", ".join(f"{c} {w}" for c, w in D2_STRIPES) + f" — total {sum(w for _, w in D2_STRIPES)} mm.", SMALL)]
    S.append(PageBreak())

    # ================================================================ 2 illustrations
    S += [Section("2  Illustrations"), P("2  Illustrations", H1)]
    fb = []
    for v in ("front", "back"):
        if os.path.exists(R(v)):
            fb.append([img(R(v), 86, 205), P(v, CAP)])
    if fb:
        t = Table([[f[0] for f in fb], [f[1] for f in fb]], colWidths=[90 * mm] * len(fb))
        t.setStyle(TableStyle([("ALIGN", (0, 0), (-1, -1), "CENTER")]))
        S.append(t)
    S.append(P("Watercolour illustrations from an image-generation model (round 2, 29 Dec 2026). They show the look and the colours; the flats, the "
               "pattern and the embroidery files are the reference for construction. Where they differ, follow the flats:", TINY))
    for line in ILLUSTRATION_DIFFS.get(did, []):
        S.append(P("• " + line, TINY))
    if os.path.exists(R("twirl")):
        S += [PageBreak(), img(R("twirl"), 175, 200), P("twirl", CAP)]
    S.append(PageBreak())

    # ================================================================ 3 flats
    S += [Section("3  Technical flats"), P("3  Technical flats", H1),
          P("Drawn from the size-110 pattern pieces, so proportions, seam lines and embroidery positions are the garment's own. "
            "Numbers refer to the callout list below each drawing. 10 cm scale bar at the bottom left.", SMALL)]
    co = CALLOUTS[did]
    for v in ("front", "back"):
        f = SK(f"{did}_flat_{v}.png")
        if os.path.exists(f):
            if v == "back":
                S.append(PageBreak())
            S.append(img(f, CW, 165, max_px=2400))
            used = sorted({n for n in co})
            items = [[P(f"<b>{n}</b>", SMALL), P(co[n], SMALL)] for n in used]
            half = (len(items) + 1) // 2
            l, r = items[:half], items[half:]
            r += [["", ""]] * (len(l) - len(r))
            t = Table([[a[0], a[1], b[0], b[1]] for a, b in zip(l, r)], colWidths=[6 * mm, 84 * mm, 6 * mm, 84 * mm])
            t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 1), ("TOPPADDING", (0, 0), (-1, -1), 1)]))
            S.append(t)
    lines = [SK(f"{did}_flat_front_line.png"), SK(f"{did}_flat_back_line.png")]
    if all(os.path.exists(x) for x in lines):
        S += [PageBreak(), P("Line drawings (for notes and fittings)", H2),
              img(lines[0], CW, 120, max_px=2400), Spacer(1, 2 * mm), img(lines[1], CW, 120, max_px=2400)]
    S.append(PageBreak())

    # ================================================================ 4 sizes and fitting
    S += [Section("4  Sizes and fitting"), P("4  Sizes, finished measurements and fitting", H1),
          P("Body measurements from the Ottobre size charts (verified). Fit is based on 110 cm. Measure the child before cutting "
            "(chest, waist, back waist, arm, outside leg, head) and compare with this table.", SMALL), Spacer(1, 2 * mm)]
    S.append(tbl(finished_measurements(did), [74, 35, 35, 36]))
    S += [P("Toile fitting checklist", H2)]
    S.append(tbl([["Check", "Pass when"]] + [[P(f"<b>{a}</b>", SMALL), P(b, SMALL)] for a, b in SM.FITTING
                                              if not (a.startswith("Gorset") and did in ("D1", "D3")) and not (a == "Huipil" and did != "D3")
                                              and not (a.startswith("Blouse") and did == "D3")], [40, 140]))
    S += [P("Adjusting the pattern", H2)] + [P(f"• {a}", SMALL) for a in SM.ADJUST]
    S.append(PageBreak())

    # ================================================================ 5 fabrics
    S += [Section("5  Fabrics and settings"), P("5  Fabrics, notions, threads and machine settings", H1)]
    S.append(tbl([["Fabric", "g/m²", "Width cm", "Needle", "Stitch mm", "Pressing", "How sure"]] +
                 [[P(a, SMALL), b, c, P(d, SMALL), e, P(f, SMALL), g] for a, b, c, d, e, f, g in SM.FABRIC_SPECS],
                 [38, 15, 16, 32, 14, 50, 15]))
    S += [Spacer(1, 2 * mm), P(SM.THREAD_SPEC, SMALL), P("Notions", H2)] + [P("• " + n, SMALL) for n in D["notions"]]
    S += [P("Seam finishes", H2)]
    S.append(tbl([["Garment", "Finish"]] + [[P(f"<b>{a}</b>", SMALL), P(b, SMALL)] for a, b in SM.SEAM_FINISH], [44, 136]))
    S.append(PageBreak())

    # ================================================================ 6 pattern pieces
    S += [Section("6  Pattern pieces"), P("6  Pattern pieces and seam allowances", H1),
          P(f"Files per size in <b>patterns/&lt;size&gt;/</b>: <b>{did}_&lt;size&gt;_patterns.svg</b> (vector, full scale, editable), "
            f"<b>_A4_tiled.pdf</b> (home printer, 1 cm overlap, 10 cm test square on tile A1) and <b>_fullsize_plotter.pdf</b>. "
            f"<b>patterns/{did}_nested_all_sizes.svg</b> overlays the three sizes. Embroidery outlines are drawn on the pieces.", SMALL),
          P("Seam allowances are included: 1.0 cm in general, 1.5 cm on side and centre-back seams (growth), 0.6 cm on necklines and "
            "armholes, hems as printed on each piece (1-4 cm). Notches: single = front, double = back.", SMALL), Spacer(1, 2 * mm)]
    rows = [["Code", "Piece", "Cut", "Fabric", "Note"]]
    for p in rep["patterns"]["110"]["pieces"]:
        rows.append([p["code"], P(p["name"], SMALL), P(p["cut"], SMALL), P(p["fabric"], SMALL), P(p["note"] or "", SMALL)])
    S.append(tbl(rows, [16, 40, 36, 34, 54]))
    tiles = ", ".join(f"{s}: {rep['patterns'][s]['a4_tiles'][0]} × {rep['patterns'][s]['a4_tiles'][1]}" for s in ORDER)
    S.append(P(f"A4 tiles (rows × columns): {tiles}.", TINY))
    pv = os.path.join(base, "patterns", "110", f"{did}_110_patterns_preview.png")
    if os.path.exists(pv):
        S += [PageBreak(), P("Size 110 sheet (reduced — do not measure from this page)", H3), img(pv, CW, 230, max_px=2400)]
    nv = os.path.join(base, "patterns", f"{did}_nested_all_sizes_preview.png")
    if os.path.exists(nv):
        S += [PageBreak(), P("Grade check: 110 (red), 122 (blue), 152 (green)", H3), img(nv, CW, 230, max_px=2400)]
    S.append(PageBreak())

    # ================================================================ 7 cutting
    S += [Section("7  Cutting"), P("7  Cutting layouts (size 110)", H1),
          P("Every piece lies with its grain line along the selvedge; velvet pieces all point the same way (nap up). Bias strips are turned "
            "45°. Pieces that carry embroidery are cut as a rectangle with a 5 cm margin for the frame: embroider first, then cut the "
            "exact shape. Layouts are automatic shelf packs (estimate); a skilled cutter will save some fabric.", SMALL), Spacer(1, 2 * mm)]
    cells = []
    for fab, v in rep["layouts"]["110"].items():
        f = os.path.join(base, "patterns", "110", v["layout_png"])
        if os.path.exists(f):
            cells.append([P(f"<b>{fab}</b>: {v['length_cm']:.0f} cm of {v['width_cm']:.0f} cm width — buy {v['buy_m']} m", SMALL), img(f, 86, 95)])
    for i in range(0, len(cells), 2):
        pair = cells[i:i + 2]
        t = Table([[c[0] for c in pair] + [""] * (2 - len(pair)), [c[1] for c in pair] + [""] * (2 - len(pair))], colWidths=[90 * mm, 90 * mm])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
        S.append(KeepTogether(t))
    S.append(PageBreak())

    # ================================================================ 8 construction
    S += [Section("8  Construction"), P("8  Construction", H1),
          P("Steps in Simplified Technical English: one action per step. Order of work: prepare and embroider, then sew the garments "
            "in the order below.", SMALL)]
    for k in SM.GARMENT_STEPS[did]:
        block = [P(SM.STEP_TITLES[k], H2)]
        for i, s in enumerate(SM.SEWING[k], 1):
            block.append(P(f"{i}.&nbsp;&nbsp;{s}", STEP))
        S.append(KeepTogether(block[:4]))
        S += block[4:]
    S.append(PageBreak())

    # ================================================================ 9 embroidery
    S += [Section("9  Embroidery"), P("9  Embroidery", H1),
          P("Each motif: stitched art (what the finished work should look like), placement on the pattern piece, and the thread table. "
            "Files in <b>embroidery/</b>: <b>*_transfer_1to1.pdf</b> (outlines with numbered areas, print at 100 %), <b>*_chart.pdf</b> "
            "(counted bands), <b>*_machine_2mm.dst/.pes</b> (counted bands only), <b>placement/</b> (diagrams and placements.json for all "
            "sizes). DMC numbers are recalled, not checked against a card: confirm colours on a DMC card before buying.", SMALL),
          P("Technique", H2)]
    S.append(tbl([["Item", "Specification"]] + [[P(f"<b>{a}</b>", SMALL), P(b, SMALL)] for a, b in SM.EMBROIDERY_TECH], [30, 150]))
    if thr:
        S += [P("Thread list and skeins, size 110 (estimate)", H2)]
        rows = [["DMC", "Colour", "Stitches", "Area cm²", "Skeins"]]
        for dmc, name, hx, st, area, n in thr:
            rows.append([dmc, name.replace("_", " "), st, f"{area:.1f}", str(n)])
        t = tbl(rows, [18, 40, 60, 30, 20])
        for i, r in enumerate(thr, start=1):
            t.setStyle(TableStyle([("BACKGROUND", (1, i), (1, i), colors.HexColor(r[2])),
                                   ("TEXTCOLOR", (1, i), (1, i), colors.white if _dark(r[2]) else colors.black)]))
        S.append(t)
        S.append(P("Skeins = stitched area × thread use per mm² (satin about 5.3 mm of strand per mm², front and back) ÷ 24 m of "
                   "2-strand working thread per skein, + 30 %. Inferred model; buy one extra skein of each main colour.", TINY))
    for m in man:
        S.append(PageBreak())
        S += [P(m["name"], H2), P(f"Source: {m.get('source', '')}", TINY)]
        st = EMB(f"{m['key']}_stitched.png")
        if not os.path.exists(st):
            st = EMB(f"{m['key']}_colour.png")
        if os.path.exists(st):
            S.append(img(st, CW, 120, max_px=2000))
        if m["key"] == "d1_skirt_band" and os.path.exists(EMB("d1_skirt_band_quarter_110_stitched.png")):
            S += [P("The band follows the curve of the skirt: use the curved transfer for the size (d1_skirt_band_quarter_&lt;size&gt;_transfer_1to1.pdf).", SMALL),
                  img(EMB("d1_skirt_band_quarter_110_stitched.png"), 90, 90)]
        rows_p = [r for r in plc if r["key"] == m["key"]]
        if rows_p:
            pd = os.path.join(base, "embroidery", "placement")
            diag = [os.path.join(pd, f"{did}_110_{r['piece']}_placement.png") for r in rows_p if r["size"] == "110"]
            diag = [d for i, d in enumerate(diag) if d not in diag[:i] and os.path.exists(d)]
            info = [P("Placement", H3)]
            seen = set()
            for r in rows_p:
                if r["size"] == "110" and (r["piece"], r["anchor"]) not in seen:
                    seen.add((r["piece"], r["anchor"]))
                    info.append(P(f"<b>{r['piece']} {r['piece_name']}</b>: {r['anchor']}." + (f" {r['repeat']}." if r["repeat"] else "") +
                                  (" Mirror on the other side." if r["mirror"] else ""), SMALL))
            sc = {}
            for r in rows_p:
                sc.setdefault(r["size"], r["scale"])
            info.append(P("Transfer scale: " + ", ".join(f"{s}: {int(round(sc[s] * 100))} %" for s in ORDER if s in sc) +
                          " (fit-checked inside the seam line with 1.2 cm margin).", SMALL))
            if diag:
                t = Table([[img(diag[0], 70, 95), info]], colWidths=[74 * mm, 106 * mm])
                t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"), ("LEFTPADDING", (0, 0), (-1, -1), 0)]))
                S.append(t)
            else:
                S += info
        if m.get("threads"):
            rows = [["DMC", "Colour", "Stitch"]] + [[t[0], t[1].replace("_", " "), t[3]] for t in m["threads"]]
            tt = tbl(rows, [20, 40, 50])
            for i, t in enumerate(m["threads"], start=1):
                tt.setStyle(TableStyle([("BACKGROUND", (1, i), (1, i), colors.HexColor(t[2])),
                                        ("TEXTCOLOR", (1, i), (1, i), colors.white if _dark(t[2]) else colors.black)]))
            S += [P("Threads", H3), tt]
        ch = EMB(f"{m['key']}_chart.png")
        if os.path.exists(ch):
            S += [P("Chart", H3), img(ch, CW, 70, max_px=2400)]
        if m.get("note"):
            S.append(P(m["note"], TINY))

    # ================================================================ 10 print, safety, sources
    S.append(PageBreak())
    S += [Section("10  Safety and sources"), P("10  Figurine, safety, care, decisions and sources", H1)]
    pr = os.path.join(base, "print", "print_report.json")
    if os.path.exists(pr):
        r = json.load(open(pr))
        pp = os.path.join(base, "print", f"{did}_print_preview.png")
        txt = [P("3D-printable figurine", H2),
               P(f"File print/{r['clean']}: {r['size_mm'][0]} × {r['size_mm'][1]} × {r['size_mm'][2]} mm, {r['volume_cm3']} cm³, "
                 f"{'watertight' if r['watertight'] else 'NOT watertight'}, {r['bodies_after']} body, {r['faces']} triangles (checked with trimesh). "
                 f"The figurine shows the first-draft garment shapes; the wianek is left off (too thin to print at this scale).", SMALL)]
        if os.path.exists(pp):
            t = Table([[img(pp, 50, 70), txt]], colWidths=[55 * mm, 125 * mm])
            t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP")]))
            S.append(t)
        else:
            S += txt
    S += [P("Safety", H2)] + [P("• " + s, SMALL) for s in TX.SAFETY]
    S += [P("Care", H2)] + [P("• " + s, SMALL) for s in TX.CARE]
    S += [P("Decisions to review (this design)", H2)] + [P("• " + s, SMALL) for s in DESIGN_FLAGS[did]]
    S += [P("Decisions to review (all designs)", H2)] + [P(f"• <b>{a}.</b> {b}", SMALL) for a, b in TX.GLOBAL_FLAGS]
    S += [P("Sources", H2)] + [P(f"• {t} — {u}", TINY) for t, u in TX.REFERENCES]
    doc.build(S)
    return fn


DESIGN_FLAGS = {
    "D1": ["The china poblana skirt is usually red over green in folkloric dress (recalled); cotton-linen and embroidery replace castor wool and sequins to keep organic fibres and a child-safe surface.",
           "The bead band of the poblana blouse is counted cross stitch (glass beads are a choking hazard at 110). It runs straight across the front yoke, because a counted band cannot follow a round neckline.",
           "The ivory band over the skirt join is now cut as curved quarters with a curved transfer per size; a straight tape cannot lie flat on a circle skirt.",
           "The rebozo is a sash, not a shawl, so a 4-year-old can run in it. A real blue-and-white rebozo from Santa María del Río could replace the striped cotton."],
    "D2": ["The stripe sequence is original: Łowicz green ground (1930s) with Argentine celeste and ivory. Woven pasiak is ideal; a printed wool challis is the practical fallback.",
           "Łowicz gorsets are usually black velvet with flat floral embroidery or beading; the ceibo among the roses is the Argentine addition.",
           "The guarda pampa band replaces the embroidered ribbon at the Łowicz hem. A woven jacquard ribbon is an alternative."],
    "D3": ["Tehuana huipils are densely embroidered front and back; this huipil now has the field on both sides (scaled to 90 % at 110 to fit between neck and hem).",
           "The neck opening was enlarged in the second draft: the first draft (50 cm) did not pass over a 51 cm head.",
           "Kraków eyelet (haft dziurkowy) on the holán is drawn from the technique (recalled), not from a dated museum piece. Cotton broderie anglaise is an acceptable substitute."],
    "D4": ["The gorset follows the Przewóz bodice (Kraków, 1933): sawtooth ribbons, covered buttons, folded tabs. Real Kraków gorsets are often beaded and sequined; embroidery replaces beads for safety.",
           "The three-nation spray moved to the side-front panels: at 110 the centre front has only 2.7 cm between the Kraków trim and the princess seam.",
           "The cut-work flags are an original design (papel picado × wycinanki), not a historical tradition. At 110 the border needs 32 flags.",
           "Decorative lacing is stitched down; the real closure is hooks and eyes (EN 14682)."],
}


if __name__ == "__main__":
    for did in (sys.argv[1:] or list(DESIGNS)):
        print(build(did))
