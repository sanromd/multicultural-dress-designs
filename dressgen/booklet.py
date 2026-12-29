"""One A4 PDF booklet per dress for the seamstress (reportlab)."""
from __future__ import annotations

import json
import os
import sys

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

from . import text as TX
from .blocks import skirt_length
from .designs import DESIGNS, PALETTE, D2_STRIPES
from .sizes import SIZES, ORDER

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
pdfmetrics.registerFont(TTFont("DV", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVS", "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"))

ss = getSampleStyleSheet()
H1 = ParagraphStyle("H1", fontName="DVB", fontSize=18, leading=22, spaceAfter=8, textColor=colors.HexColor("#2b2522"))
H2 = ParagraphStyle("H2", fontName="DVB", fontSize=13, leading=16, spaceBefore=8, spaceAfter=5, textColor=colors.HexColor("#5a1022"))
H3 = ParagraphStyle("H3", fontName="DVB", fontSize=10.5, leading=13, spaceBefore=6, spaceAfter=3)
BODY = ParagraphStyle("B", fontName="DVS", fontSize=9.5, leading=13)
SMALL = ParagraphStyle("S", fontName="DV", fontSize=7.8, leading=10)
STEP = ParagraphStyle("ST", fontName="DV", fontSize=9, leading=12, leftIndent=12, bulletIndent=0)
CAP = ParagraphStyle("C", fontName="DV", fontSize=7.5, leading=9, alignment=TA_CENTER, textColor=colors.HexColor("#555"))
TITLE = ParagraphStyle("T", fontName="DVB", fontSize=30, leading=34, alignment=TA_CENTER)
SUB = ParagraphStyle("SU", fontName="DVS", fontSize=12, leading=16, alignment=TA_CENTER)

GARMENT_STEPS = {
    "D1": ["prep", "blouse", "circle_skirt", "circle_two_band", "waistband", "petticoat", "rebozo", "wianek", "embroidery_transfer"],
    "D2": ["prep", "blouse", "gorset", "gathered_skirt", "waistband", "petticoat", "wianek", "embroidery_transfer"],
    "D3": ["prep", "huipil", "gored_skirt", "waistband", "petticoat", "wianek", "embroidery_transfer"],
    "D4": ["prep", "blouse", "gorset", "circle_skirt", "applique", "waistband", "petticoat", "wianek", "embroidery_transfer"],
}
STEP_TITLES = {"prep": "Before you cut", "blouse": "Blouse", "gorset": "Gorset (bodice)", "circle_skirt": "Circle skirt",
               "circle_two_band": "Two-colour skirt (D1)", "gathered_skirt": "Wełniak (gathered striped skirt)",
               "gored_skirt": "Enagua and holán", "huipil": "Huipil", "waistband": "Waistband", "petticoat": "Petticoat",
               "wianek": "Wianek / hair flowers", "rebozo": "Rebozo sash", "applique": "Appliqué flags",
               "embroidery_transfer": "Embroidery: transfer and threads"}

DESIGN_FLAGS = {
    "D1": ["The china poblana skirt is usually red over green (recalled from museum pieces and folkloric dance dress); the castor wool and sequins are replaced here by cotton-linen and embroidery to keep organic fibres and a child-safe surface.",
           "The rebozo is a sash, not a shawl, so a 4-year-old can run in it. A real rebozo from Santa María del Río (blue-and-white ikat) could replace the striped cotton.",
           "The poblana band is counted cross stitch instead of glass beads (choking hazard at 110). For 152 beads are possible."],
    "D2": ["The stripe sequence is original: Łowicz green ground (1930s) with Argentine celeste and ivory. Woven pasiak is ideal; a digitally printed wool challis is the practical fallback (file: renders/tex/stripes.png, 62 mm repeat).",
           "Łowicz gorsets are usually black velvet with flat floral embroidery or beading; the ceibo among the roses is the Argentine addition.",
           "The guarda pampa band replaces the embroidered ribbon at the Łowicz hem. It can also be a woven jacquard ribbon if one is available."],
    "D3": ["Tehuana huipils are densely embroidered; the field here covers the front only (time and weight for a child). The back field is the same file, optional.",
           "Kraków eyelet (haft dziurkowy) on the holán is drawn from memory of the technique, not from a dated museum piece. Ready-made cotton broderie anglaise is an acceptable substitute.",
           "The huipil is cut with +10 cm ease and ends at the waist; Isthmus huipils vary in length and are often boxier."],
    "D4": ["The gorset follows the Przewóz bodice (Kraków, 1933): sawtooth ribbons, covered buttons, folded tabs. Real Kraków gorsets are often beaded and sequined; here embroidery replaces beads for safety.",
           "The cut-work flags are an original design. Papel picado is Mexican tissue-paper cutting; wycinanki is Polish paper cutting. The joint motif is a new idea, not a historical tradition.",
           "Decorative lacing is stitched down; the real closure is hooks and eyes (EN 14682)."],
}


def _embed_copy(path, max_px=1400):
    """Return a downsized JPEG copy of a large raster so the PDF stays small (about 300 dpi at booklet size)."""
    from PIL import Image as PI
    im = PI.open(path)
    if max(im.size) <= max_px:
        return path
    import hashlib
    import tempfile
    key = hashlib.sha1(f"{os.path.abspath(path)}:{os.path.getmtime(path)}:{max_px}".encode()).hexdigest()[:16]
    out = os.path.join(tempfile.gettempdir(), f"booklet_{key}.jpg")
    if not os.path.exists(out):
        im = im.convert("RGB")
        im.thumbnail((max_px, max_px), PI.LANCZOS)
        im.save(out, "JPEG", quality=90)
    return out


def img(path, width_mm, max_h_mm=None):
    from PIL import Image as PI
    w, h = PI.open(path).size
    path = _embed_copy(path)
    W = width_mm * mm
    Hh = W * h / w
    if max_h_mm and Hh > max_h_mm * mm:
        Hh = max_h_mm * mm
        W = Hh * w / h
    return Image(path, width=W, height=Hh)


def tbl(data, widths, header=True, font=7.8):
    t = Table(data, colWidths=[w * mm for w in widths], repeatRows=1 if header else 0)
    st = [("FONT", (0, 0), (-1, -1), "DV", font), ("VALIGN", (0, 0), (-1, -1), "TOP"),
          ("GRID", (0, 0), (-1, -1), 0.25, colors.HexColor("#bbb")),
          ("LEFTPADDING", (0, 0), (-1, -1), 3), ("RIGHTPADDING", (0, 0), (-1, -1), 3)]
    if header:
        st += [("FONT", (0, 0), (-1, 0), "DVB", font), ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#efe8da"))]
    t.setStyle(TableStyle(st))
    return t


def P(t, st=BODY):
    return Paragraph(t, st)


def finished_measurements(did):
    rows = [["Measurement (cm)"] + [f"{s} ({SIZES[s].us_label})" for s in ORDER]]
    def row(name, f):
        rows.append([name] + [f(SIZES[s]) for s in ORDER])
    row("Height", lambda z: f"{z.height:.0f}")
    row("Chest / waist / hip (body)", lambda z: f"{z.chest:.0f} / {z.waist:.0f} / {z.hip:.0f}")
    row("Back waist length (body)", lambda z: f"{z.back_waist:.1f}")
    row("Skirt length, waist to hem (finished)", lambda z: f"{skirt_length(z):.1f}")
    if did in ("D1", "D2", "D4"):
        row("Blouse chest (finished, +10 ease)", lambda z: f"{z.chest + 10:.0f}")
    if did in ("D2", "D4"):
        row("Gorset chest / waist (finished)", lambda z: f"{z.chest + 5:.0f} / {z.waist + 2.5:.1f}")
    if did == "D3":
        row("Huipil width x length (finished)", lambda z: f"{(z.chest + 10) / 2:.1f} x {z.back_waist + 1:.1f}")
        row("Holán depth (30 % of skirt)", lambda z: f"{skirt_length(z) * 0.3:.1f}")
    row("Waistband (finished, + 3 cm underlap)", lambda z: f"{z.waist + 2:.0f} + 3")
    row("Embroidery scale factor (chest ratio)", lambda z: f"{z.chest / 60:.2f}")
    return rows


def build(did):
    D = DESIGNS[did]
    base = os.path.join(ROOT, "designs", D["slug"])
    rep = json.load(open(os.path.join(base, "build_report.json")))
    man = json.load(open(os.path.join(base, "embroidery", "manifest.json")))
    out = os.path.join(base, "booklet")
    os.makedirs(out, exist_ok=True)
    fn = os.path.join(out, f"{did}_{D['slug']}_booklet.pdf")
    doc = SimpleDocTemplate(fn, pagesize=A4, leftMargin=16 * mm, rightMargin=16 * mm, topMargin=14 * mm, bottomMargin=14 * mm,
                            title=f"{did} {D['title']}", author="Multicultural dress designs")
    S = []
    R = lambda v: os.path.join(base, "renders", f"{did}_{v}.png")
    # ---------------- cover
    S += [Spacer(1, 6 * mm), P(D["title"], TITLE), Spacer(1, 3 * mm),
          P(" · ".join(D["countries"]) + " — girl's festival dress, sizes 110 / 122 / 152", SUB), Spacer(1, 4 * mm)]
    hero = R("twirl") if os.path.exists(R("twirl")) else R("front")
    if os.path.exists(hero):
        S.append(img(hero, 150, 185))
    S += [Spacer(1, 3 * mm), P(f"<i>{D['tagline']}</i>", SUB), PageBreak()]
    # ---------------- concept
    S += [P("1. Concept and sources", H1), P(D["story"]), Spacer(1, 3 * mm), P("Garments", H2)]
    S.append(tbl([["Garment", "Description"]] + [[a, P(b, SMALL)] for a, b in D["garments"]], [32, 146]))
    S += [P("Design brief points covered", H2),
          P("Occasion: parades and cultural afternoons. Movement: every skirt is a full circle, a 2.2:1 gathered skirt or a skirt with a 2.5:1 holán; the wianek ribbons and the rebozo sash move as she walks. "
            "Fibres: cotton, linen and wool (exceptions listed in section 9). Colour: warm, saturated tones and warm ivory instead of optical white, chosen for olive skin, brown eyes and brown hair.")]
    S.append(PageBreak())
    # ---------------- palette
    S += [P("2. Colour palette", H1)]
    rows = [["Swatch", "Name", "Hex", "Note"]]
    for k in D["palette"]:
        hx, note = PALETTE[k]
        rows.append(["", k, hx, P(note, SMALL)])
    t = tbl(rows, [18, 30, 22, 108])
    for i, k in enumerate(D["palette"], start=1):
        t.setStyle(TableStyle([("BACKGROUND", (0, i), (0, i), colors.HexColor(PALETTE[k][0]))]))
    S.append(t)
    if did == "D2":
        S += [P("Stripe sequence (one repeat, mm)", H3), P(", ".join(f"{c} {w}" for c, w in D2_STRIPES) + f" — total {sum(w for _, w in D2_STRIPES)} mm.", SMALL)]
        p = os.path.join(base, "renders", "tex", "stripes.png")
        if os.path.exists(p):
            S.append(img(p, 120, 30))
    # ---------------- views
    S += [PageBreak(), P("3. Illustrations (size 110)", H1)]
    fb = []
    for v in ("front", "back"):
        if os.path.exists(R(v)):
            fb.append(Table([[img(R(v), 84, 205)], [P(v, CAP)]], colWidths=[87 * mm]))
    if fb:
        S.append(Table([fb + [""] * (2 - len(fb))], colWidths=[89 * mm, 89 * mm]))
    S.append(P("Watercolour illustrations made with an image-generation model from the prompts in render_prompts.md "
               "(round 1, 2026-12-29). They show the look and the colours. The technical flats (section 4), the pattern pieces "
               "and the embroidery files are the reference for construction and placement. Known differences from the spec are "
               "listed in render_prompts.md under Generation log.", SMALL))
    if os.path.exists(R("twirl")):
        S += [PageBreak(), img(R("twirl"), 165, 165), P("twirl", CAP)]
    # ---------------- flats
    S += [PageBreak(), P("4. Technical flats (size 110, 5 cm grid)", H1)]
    for v in ("front", "back"):
        f = os.path.join(base, "sketches", f"{did}_flat_{v}.png")
        if os.path.exists(f):
            S += [img(f, 170, 120), P(f"{v} — vector file: sketches/{did}_flat_{v}.svg", CAP)]
    # ---------------- sizes
    S += [PageBreak(), P("5. Sizes and finished measurements", H1),
          P("Body measurements are from the Ottobre size charts (sources in section 10). Fit is based on 110 cm. "
            "Before cutting, measure the child (chest, waist, back waist, arm, outside leg) and compare with this table.", BODY), Spacer(1, 2 * mm)]
    S.append(tbl(finished_measurements(did), [70, 36, 36, 36]))
    # ---------------- fabric & notions
    S += [P("6. Fabrics and notions", H1)]
    rows = [["Fabric", "Use"] + [f"Buy {s}" for s in ORDER]]
    for fab, use in D["fabrics"]:
        q = []
        for s in ORDER:
            lay = rep["layouts"][s]
            match = [v for k, v in lay.items() if k.split(",")[0].split(" (")[0].lower() in fab.lower() or fab.lower().split(",")[0] in k.lower()]
            q.append(f"{match[0]['buy_m']} m x {match[0]['width_cm']:.0f}" if match else "—")
        rows.append([P(fab, SMALL), P(use, SMALL)] + q)
    S.append(tbl(rows, [56, 34, 29, 29, 30]))
    S.append(P("Quantities come from an automatic shelf layout of the self-fabric pieces plus 10 % (estimate, verified only by computation). Linings: same amount as the shell for gorset or huipil. Add 20 cm for embroidery framing on the embroidered pieces.", SMALL))
    S += [P("Notions", H3)] + [P("• " + n, SMALL) for n in D["notions"]]
    # ---------------- patterns
    S += [PageBreak(), P("7. Pattern pieces", H1),
          P(f"Files per size in <b>patterns/&lt;size&gt;/</b>: <b>{did}_&lt;size&gt;_patterns.svg</b> (vector, full scale, editable in Inkscape), "
            f"<b>_A4_tiled.pdf</b> (home printing, 1 cm overlap, 10 cm test square on tile A1), <b>_fullsize_plotter.pdf</b> (copy shop / plotter). "
            f"<b>patterns/{did}_nested_all_sizes.svg</b> shows the three grades overlaid.", BODY)]
    rows = [["Code", "Piece", "Cut", "Fabric", "Note"]]
    for p in rep["patterns"]["110"]["pieces"]:
        rows.append([p["code"], P(p["name"], SMALL), P(p["cut"], SMALL), P(p["fabric"], SMALL), P(p["note"] or "", SMALL)])
    S.append(tbl(rows, [16, 40, 38, 36, 48]))
    S.append(Spacer(1, 2 * mm))
    tiles = ", ".join(f"{s}: {rep['patterns'][s]['a4_tiles'][0]} x {rep['patterns'][s]['a4_tiles'][1]} tiles" for s in ORDER)
    S.append(P(f"A4 tiles (rows x columns): {tiles}.", SMALL))
    pv = os.path.join(base, "patterns", "110", f"{did}_110_patterns_preview.png")
    if os.path.exists(pv):
        S += [img(pv, 178, 150), P("Size 110 sheet (reduced; do not measure from this page)", CAP)]
    nv = os.path.join(base, "patterns", f"{did}_nested_all_sizes_preview.png")
    if os.path.exists(nv):
        S += [PageBreak(), P("Grade check: sizes 110 (red), 122 (blue), 152 (green)", H2), img(nv, 178, 220)]
    # layouts
    S += [PageBreak(), P("Cutting layouts, size 110 (estimates)", H2)]
    lays = rep["layouts"]["110"]
    cells = []
    for fab, v in lays.items():
        f = os.path.join(base, "patterns", "110", v["layout_png"])
        if os.path.exists(f):
            cells.append(Table([[P(f"{fab}: {v['length_cm']:.0f} cm of {v['width_cm']:.0f} cm width", SMALL)], [img(f, 84, 70)]], colWidths=[87 * mm]))
    pairs = [cells[i:i + 2] for i in range(0, len(cells), 2)]
    if pairs:
        S.append(Table([[c[0], c[1] if len(c) > 1 else ""] for c in pairs], colWidths=[89 * mm, 89 * mm]))
    # ---------------- sewing
    S += [PageBreak(), P("8. Sewing order", H1), P("Instructions are written in Simplified Technical English: one step per line.", SMALL)]
    for k in GARMENT_STEPS[did]:
        S.append(P(STEP_TITLES[k], H3))
        for i, s in enumerate(TX.SEWING[k], 1):
            S.append(P(f"{i}. {s}", STEP))
    # ---------------- embroidery
    S += [PageBreak(), P("9. Embroidery", H1),
          P("Each motif has a colour preview (shown here), a 1 : 1 transfer drawing with numbered areas (embroidery/*_transfer_1to1.pdf), and a thread key. "
            "Counted bands have a chart (embroidery/*_chart.pdf). Machine files (DST/PES) exist only for counted bands. DMC numbers are recalled, not checked against a card.", SMALL)]
    for m in man:
        S.append(P(m["name"], H2))
        S.append(P(f"Source: {m.get('source','')}", SMALL))
        prev = None
        for cand in (f"{m['key']}_colour.png", f"{m['key']}_chart.png"):
            p = os.path.join(base, "embroidery", cand)
            if os.path.exists(p):
                prev = p
                break
        if prev:
            S.append(img(prev, 170, 120))
        if m.get("size_mm"):
            S.append(P(f"Size at 110: {m['size_mm'][0]} x {m['size_mm'][1]} mm. For 122 and 152 scale by the factor in section 5, or add repeats on bands.", SMALL))
        if m.get("note"):
            S.append(P(m["note"], SMALL))
        if m["threads"]:
            rows = [["DMC", "Colour", "Stitch"]] + [[t[0], t[1].replace("_", " "), t[3]] for t in m["threads"]]
            tt = tbl(rows, [22, 40, 50])
            for i, t in enumerate(m["threads"], start=1):
                tt.setStyle(TableStyle([("BACKGROUND", (1, i), (1, i), colors.HexColor(t[2])),
                                        ("TEXTCOLOR", (1, i), (1, i), colors.white if _dark(t[2]) else colors.black)]))
            S.append(tt)
    # ---------------- 3D print
    pr = os.path.join(base, "print", "print_report.json")
    if os.path.exists(pr):
        r = json.load(open(pr))
        S += [PageBreak(), P("3D-printable figurine", H1),
              P(f"File: print/{r['clean']} — {r['size_mm'][0]} x {r['size_mm'][1]} x {r['size_mm'][2]} mm, {r['volume_cm3']} cm³, "
                f"{'watertight' if r['watertight'] else 'NOT watertight'}, {r['bodies_after']} solid body, {r['faces']} triangles (checked with trimesh). {r['note']}", SMALL)]
        pp = os.path.join(base, "print", f"{did}_print_preview.png")
        if os.path.exists(pp):
            S.append(img(pp, 120, 150))
        S.append(P("The wianek (flowers, ribbons and band) is left off the print because its parts are thinner than a printer can make at this scale. Scale the STL in the slicer for other heights.", SMALL))
    # ---------------- safety, care, flags, references
    S += [PageBreak(), P("10. Safety, care, open questions and sources", H1), P("Safety", H2)]
    S += [P("• " + s, SMALL) for s in TX.SAFETY]
    S += [P("Care", H2)] + [P("• " + s, SMALL) for s in TX.CARE]
    S += [P("Decisions to review (this design)", H2)] + [P("• " + s, SMALL) for s in DESIGN_FLAGS[did]]
    S += [P("Decisions to review (all designs)", H2)] + [P(f"• <b>{a}.</b> {b}", SMALL) for a, b in TX.GLOBAL_FLAGS]
    S += [P("Sources", H2)] + [P(f"• {t} — {u}", SMALL) for t, u in TX.REFERENCES]
    def footer(c, d):
        c.saveState(); c.setFont("DV", 7); c.setFillColor(colors.HexColor("#777"))
        c.drawString(16 * mm, 8 * mm, f"{did} {D['title']} — seamstress booklet — first draft")
        c.drawRightString(A4[0] - 16 * mm, 8 * mm, f"page {d.page}")
        c.restoreState()
    doc.build(S, onFirstPage=footer, onLaterPages=footer)
    return fn


def _dark(h):
    h = h.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) for i in (0, 2, 4))
    return 0.299 * r + 0.587 * g + 0.114 * b < 120


if __name__ == "__main__":
    for did in (sys.argv[1:] or list(DESIGNS)):
        print(build(did))
