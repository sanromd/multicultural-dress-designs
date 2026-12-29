"""Second-pass seamstress content: construction procedures (Simplified Technical English),
fabric and machine settings, seam finishes, fitting, embroidery technique and thread
estimates.

Sources: standard dressmaking practice (recalled, not re-read: lined-vest "bagging"
order, velvet nap and pressing, French seams on lawn, waste-canvas cross stitch,
stabiliser and topping on pile fabrics). Each item that comes from practice and not
from a measurement is marked as recalled in the booklet's "How sure" column.
"""
from __future__ import annotations

import math

# --------------------------------------------------------------------------- procedures
SEWING = {
    "prep": [
        "Wash and dry the cotton, linen and voile before you cut. Linen can shrink 3-5 %.",
        "Do not wash the velvet or the wool. Steam the wool from 2 cm above the surface.",
        "Print the A4 tiles at 100 %. Measure the 10 cm test square on tile A1. It must measure 10.0 cm.",
        "Tape the tiles together. Overlap each tile 1 cm along the grey dashed line.",
        "Make a toile of the blouse, the gorset and the huipil in calico. Fit it on the child (see Fitting).",
        "Transfer the embroidery placement to the fabric before you cut. Embroider the uncut fabric in a frame. Then cut.",
        "Cut velvet in one layer, pile side down. Lay all pieces in one direction, with the pile running up towards the neck (the colour looks deeper). The cutting layouts keep one direction.",
    ],
    "blouse": [
        "Stay-stitch the necklines of the front and the backs, 0.5 cm from the edge.",
        "Baste the button-stand interfacing (piece -A-7) to the wrong side of each back. Put it between the CB line and the facing edge.",
        "Sew the shoulder seams with a French seam (0.4 cm, then 0.6 cm).",
        "Fold the back facings to the inside on the fold line. Press.",
        "Bind the neckline with the bias strip, finished 0.8 cm. Fold the strip ends over the facing edges. Do not add ties or cords.",
        "Sew two rows of long stitches on the sleeve cap between the gather marks. Pull the threads to fit the armhole.",
        "Sew the sleeve to the armhole flat (before the side seam). Match the single notch (front) and the double notch (back). Finish the seam with overlock or a bias binding.",
        "Sew the side seam and the sleeve seam in one pass with a French seam.",
        "Gather the sleeve hem to the band length. Baste the lace or randa edge to the right side of the sleeve hem.",
        "Sew the band over the lace. Fold the band to the inside. Slip-stitch it on the seam line.",
        "Hem the blouse: turn 1 cm, then 1 cm. Stitch at 2 mm from the fold.",
        "Make 4 horizontal buttonholes 12 mm on the right back. Sew flat 10 mm buttons on the left back. Sew each button through 4 times.",
    ],
    "collar": [
        "D4: put the two collar pieces (randa lace or batiste) on the neckline, wrong side of the collar on the right side of the blouse. Match CF and CB.",
        "Baste the collar on. Bind the neckline over the collar edge with the bias strip.",
        "Randa lace: do not cut the lace mesh. Ask the randera for a collar with a finished neck edge.",
    ],
    "gorset": [
        "Embroider the fronts (D2) or the side fronts (D4) before you cut them. Use a frame, tear-away stabiliser below and water-soluble topping above.",
        "Fuse or baste the interfacing (cotton or silk organza) to the centre-front pieces.",
        "Sew the princess seams of the velvet. Match the notch. Clip the curve every 1 cm to 2 mm from the stitch line.",
        "Press the seams open from the wrong side on a needle board or a thick towel. Do not press the pile.",
        "Sew the shoulder seams of the velvet. Sew the shoulder seams of the lining. Do not sew the side seams yet.",
        "Put the lining on the velvet, right sides together. Sew the neckline, the centre-front edges and the armholes. Leave the side seams and the waist open.",
        "Trim the seams to 0.5 cm. Clip the curves. Turn the gorset through the side openings.",
        "Sew the side seams in one pass: velvet to velvet, then on through the lining to lining. Press.",
        "Understitch the lining along the neckline where you can reach.",
        "D4: fold the tabs. Fold each square on the diagonal, then fold again to a triangle. Bind the two folded edges with rosa bias. Overlap each tab by half. Baste the tabs to the velvet waist edge, points up.",
        "Close the waist edge: turn the lining under and slip-stitch it over the tab seam (D4) or over the velvet seam allowance (D2).",
        "Sew 4 or 5 hook-and-eye pairs on the inside of the centre-front edges. The edges must meet, not overlap.",
        "D4: stitch the teal sawtooth ribbon 0.9 cm from each centre-front edge. Sew the covered buttons flat, 2.7 cm from each edge. Couch the rosa cord in a zigzag between the buttons. Stitch the cord down along its full length.",
    ],
    "circle_skirt": [
        "Cut the four quarters with the grain line parallel to the selvedge.",
        "Stay-stitch the waist edge 0.8 cm from the edge immediately after you cut it. The bias stretches.",
        "Sew the side seams and the centre-front seam. Leave 12 cm open at the top of the centre-back seam for the placket. Finish with overlock.",
        "Hang the skirt from the waist for 24 h. The bias areas drop.",
        "Put the skirt on the child or on a form. Mark the hem at an even height from the floor. Trim.",
        "Finish the hem with a narrow rolled hem (0.5 cm, then 0.5 cm) or with a 1 cm bias facing.",
        "Sew the placket. Sew the waistband (see Waistband).",
    ],
    "circle_two_band": [
        "D1: sew each red quarter to its green quarter along the join curve. Press the seam towards the red.",
        "Embroider the curved ivory band quarters before you cut them. Use the curved transfer for the size.",
        "Turn under 1 cm on both curved edges of each band quarter. Press with steam to the curve.",
        "Pin the band over the join, centred on the seam. Topstitch both edges at 2 mm.",
        "Join the quarters (see Circle skirt). Match the band at every seam.",
    ],
    "gathered_skirt": [
        "Check the stripe direction: the stripes run from the waist to the hem.",
        "Stitch the guarda pampa band on each panel before you join the panels. Use waste canvas or the machine file. Start the repeat at the same stripe on both panels.",
        "Sew the two panels together on one side. Leave 12 cm open at the top of the second seam for the placket. Press the seams open. Finish with overlock or pinking.",
        "Turn up the 4 cm hem. Catch-stitch it by hand. Keep the stitches invisible on the right side.",
        "Sew three rows of long stitches at the top, 0.5, 1.0 and 1.5 cm from the edge. Gather 2.2 : 1.",
        "Sew to the waistband. Put slightly more fullness at the back.",
    ],
    "gored_skirt": [
        "Sew the six gores together. Leave 12 cm open at the top of the centre-back seam. Finish with overlock.",
        "Embroider the floral band across the joined gores, 3 cm above the holán line. Use a frame and topping on the velvet.",
        "Embroider or buy the eyelet edge of the holán. Cut away the fabric outside the buttonhole-stitched scallops after washing out the stabiliser.",
        "Join the holán panels into a ring with French seams. Gather the top 2.5 : 1.",
        "Sew the holán to the hem of the velvet skirt. Overlock the seam. Press the seam up, from the wrong side.",
        "Starch the holán lightly before a parade (Tehuana practice for the lace olán).",
        "Sew the placket and the waistband.",
    ],
    "huipil": [
        "Test the neck opening on the toile. The child's head must pass through without force.",
        "Embroider the front and the back fields on the uncut velvet in a large frame. Use tear-away stabiliser below and water-soluble topping above.",
        "Cut the rectangle on the fold. Cut the lining the same. Do not cut the neck opening yet.",
        "Sew the side seams of the velvet from the hem up to the arm-opening notch. Do the same on the lining. Press open.",
        "Put the lining in the velvet, right sides together. Stitch round the square neck on the marked line. Cut the opening 1 cm inside the stitch line. Clip into each corner to 2 mm.",
        "Turn the lining to the inside. Press the neck edge from the lining side.",
        "Turn in the velvet and the lining at the arm openings and at the hem. Slip-stitch them together.",
        "Stitch the green sawtooth ribbon round the neck and along the hem.",
    ],
    "placket": [
        "Use the placket strip (piece -K): 2 x opening + 2 cm long, 4 cm wide. The opening is 12 cm, at the notches.",
        "Stay-stitch round the opening 0.5 cm from the edges. Clip to the stitch at the bottom of the opening.",
        "Spread the opening into a straight line. Sew the strip to it, right sides together, with a 1 cm seam. Match the strip centre notch to the bottom of the opening.",
        "Fold the strip in half lengthwise. Turn in 1 cm. Slip-stitch it over the seam on the wrong side.",
        "Fold the back side of the placket to the inside (the underlap). Bar-tack the fold at the bottom of the opening.",
    ],
    "waistband": [
        "Baste the waistband interfacing (piece -C-i) to the half of the waistband that is sewn to the skirt.",
        "Match the waistband notches: CB, side, CF, side, CB. The 3 cm underlap is at the left back.",
        "Sew the interfaced half to the skirt waist. Leave the 3 cm underlap at the left back.",
        "Fold the band on the fold line. Close the ends. Slip-stitch the inside edge on the seam line.",
        "Make one buttonhole 17 mm. Sew one flat 15 mm button through 4 times.",
    ],
    "petticoat": [
        "Join the tier-2 pieces into a ring with French seams. Do the same for tier 1.",
        "Gather tier 2 (2 : 1) and sew it to tier 1. Overlock the seam.",
        "Sew the lace to the hem of tier 2. Check on the child: the lace must show 2 cm below the skirt (D1, D2, D4) or stay 3 cm above the holán hem (D3).",
        "Fold the top 3 cm to make a casing. Insert the 20 mm elastic (waist minus 4 cm). Overlap the ends 2 cm. Stitch a box. Close the casing.",
    ],
    "wianek": [
        "Cover a 15 mm headband with green cotton bias.",
        "Make the fabric flowers from felted wool or stiffened cotton. Use the flower drawings on the embroidery pages. Embroider the centres.",
        "Sew the flowers to the band, the largest at the front.",
        "Sew the ribbons to a short tab at the back. Each free ribbon end is 35 cm or shorter. Never tie ribbons round the neck.",
    ],
    "rebozo": [
        "Hem the long edges 0.5 cm, double fold.",
        "Knot the fringe in groups of 6 to 8 threads, 6 cm long.",
        "Tie the sash at the centre back in a flat knot. Tack the knot to the waistband so it stays in place.",
    ],
    "applique": [
        "Iron fusible web (cotton-compatible) to the back of the flag fabrics.",
        "Trace the flag template. Cut the outer shape and the cut-outs with small sharp scissors or a craft cutter.",
        "Join the skirt quarters first. Mark the cord line on the skirt with the placement table for the size.",
        "Couch the brown cord on the cord line. Stitch it down along its full length.",
        "Fuse the flags 2.5 cm apart below the cord. Edge each flag and each cut-out with a 1.5 mm satin stitch or a blanket stitch.",
    ],
    "embroidery_transfer": [
        "Print the 1 : 1 transfer drawing. Check the 10 mm scale bar.",
        "Light fabrics (lawn, linen, batiste): trace with a water-soluble pen on a light box.",
        "Dark fabrics (velvet, black, garnet, cobalt): trace onto water-soluble stabiliser. Baste it on the fabric. Stitch through it. Wash it away after the embroidery.",
        "Work satin and long-and-short with 2 strands on cotton and linen, 3 strands on velvet. Keep each satin stitch 8 mm or shorter; split longer areas.",
        "Work stem stitch with 3 strands. Work chain stitch with perlé no. 8 or 3 strands.",
        "Shade the Łowicz flowers in bands. The numbers on the drawing give the order: 1 = outer (light), highest number = centre (dark). Stitches point to the flower centre.",
        "Cross-stitch bands: use 14-count waste canvas. Use 2 strands over one canvas square. Make all top stitches lie in the same direction. Dampen the canvas and pull its threads out one by one.",
    ],
}

STEP_TITLES = {"prep": "Before you cut", "blouse": "Blouse", "collar": "Collar (D4)", "gorset": "Gorset (bodice)",
               "circle_skirt": "Circle skirt", "circle_two_band": "Two-colour skirt and curved band (D1)",
               "gathered_skirt": "Wełniak (gathered striped skirt)", "gored_skirt": "Enagua and holán", "huipil": "Huipil",
               "waistband": "Waistband", "petticoat": "Petticoat", "wianek": "Wianek and hair flowers", "rebozo": "Rebozo sash",
               "applique": "Appliqué flags", "embroidery_transfer": "Embroidery: transfer, threads, stitches",
               "placket": "Skirt placket (opening)"}

GARMENT_STEPS = {
    "D1": ["prep", "embroidery_transfer", "blouse", "circle_skirt", "circle_two_band", "placket", "waistband", "petticoat", "rebozo", "wianek"],
    "D2": ["prep", "embroidery_transfer", "blouse", "gorset", "gathered_skirt", "placket", "waistband", "petticoat", "wianek"],
    "D3": ["prep", "embroidery_transfer", "huipil", "gored_skirt", "placket", "waistband", "petticoat", "wianek"],
    "D4": ["prep", "embroidery_transfer", "blouse", "collar", "gorset", "circle_skirt", "applique", "placket", "waistband", "petticoat", "wianek"],
}

# --------------------------------------------------------------------------- fabric specs
# fabric keyword -> (weight g/m², width cm, needle, stitch length mm, press, how sure)
FABRIC_SPECS = [
    ("cotton lawn / batiste", "70-90", "140-150", "70/10 microtex", "2.0", "cotton setting, steam", "recalled"),
    ("cotton voile (petticoat)", "60-80", "140-150", "70/10 microtex", "2.0", "cotton setting, steam", "recalled"),
    ("linen (blouse)", "140-160", "140-150", "80/12 universal", "2.5", "linen setting, steam, damp cloth", "recalled"),
    ("linen / cotton-linen (skirt)", "180-220", "140-150", "80/12 universal", "2.5", "linen setting, steam", "recalled"),
    ("cotton velvet / velveteen", "250-320", "140", "80/12 or 90/14 universal, walking foot", "3.0", "from the wrong side on a needle board or towel; never on the pile", "recalled"),
    ("wool challis", "140-170", "140-150", "80/12 universal", "2.5", "wool setting, press cloth, steam", "recalled"),
    ("cotton poplin (flags)", "110-130", "110-150", "80/12 universal", "satin 1.5 mm wide", "cotton setting", "recalled"),
]
THREAD_SPEC = ("Sewing thread: mercerised cotton 50 wt in each fabric colour (organic-fibre rule). Embroidery: DMC mouliné 6-strand "
               "cotton (8 m skeins), DMC perlé no. 8 for chain stitch. Topstitching: same as sewing thread, stitch 3.0 mm.")

SEAM_FINISH = [
    ("Blouse", "French seams on shoulders and side/sleeve; armhole overlocked or bias-bound; neckline bias-bound 0.8 cm; hem 1 + 1 cm"),
    ("Gorset", "Fully lined (bagged), seams pressed open and clipped; no raw edges"),
    ("Huipil", "Fully lined; side seams pressed open; neck faced by the lining; sawtooth ribbon on neck and hem"),
    ("Circle skirt", "Seams overlocked; waist stay-stitched; hem rolled 0.5 + 0.5 cm or 1 cm bias facing"),
    ("Gathered wool skirt", "Seams pressed open and pinked or overlocked; 4 cm hem, hand catch-stitch"),
    ("Gored velvet skirt + holán", "Gores overlocked; holán joined with French seams; holán seam overlocked, pressed up"),
    ("Petticoat", "French seams; lace topstitched to the hem; elastic casing 3 cm"),
]

FITTING = [
    ("Blouse neck", "Lies flat without gaping; 1 finger fits under the binding at the front"),
    ("Blouse shoulder point", "Sits on the shoulder bone; the puff sleeve starts there"),
    ("Gorset strap", "Ends at least 2 cm inside the blouse shoulder point so the puff shows"),
    ("Gorset fronts", "The CF edges meet without strain; 1 finger of ease at the chest over the blouse"),
    ("Armholes", "1.5-2 cm below the armpit; she can lift both arms to shoulder height"),
    ("Waistline", "Gorset and waistband at the natural waist; the blouse stays tucked when she raises her arms"),
    ("Huipil", "Goes over the head without force; the hem reaches 1 cm below the waistband"),
    ("Skirt length", "Hem at mid-calf with her parade shoes on; at least 15 cm clearance to the floor"),
    ("Petticoat", "Lace shows 2 cm (D1, D2, D4) or is hidden (D3)"),
    ("Growth", "1.5 cm side-seam allowance on blouse and gorset can be let out; the 4 cm wool hem can be let down"),
]

ADJUST = [
    "Bodice length: lengthen or shorten blouse, gorset and huipil halfway between armhole and waist. Change all pieces by the same amount.",
    "Chest: add or take a quarter of the change at each side seam (blouse, huipil) or split it over side and princess seams (gorset).",
    "Skirt length: change the hem only. For the circle skirt keep the waist radius and change the outer radius.",
    "Waist: recalculate the circle-skirt waist radius as (waist + 0.5 cm) / 2π for a full circle cut in four quarters.",
]

EMBROIDERY_TECH = [
    ("Frame", "Hoop 15-20 cm for linen and lawn. Velvet: slate or scroll frame, never a hoop (the hoop crushes the pile)."),
    ("Needles", "Crewel no. 7-9 for mouliné; chenille no. 22 for perlé; tapestry no. 24 for waste-canvas cross stitch."),
    ("Stabiliser", "Lawn and linen: light tear-away below. Velvet: tear-away below and water-soluble topping above, so the stitches stay on top of the pile."),
    ("Strands", "Satin and long-and-short: 2 strands (cotton, linen), 3 strands (velvet). Stem: 3 strands. Chain: perlé no. 8 or 3 strands. Cross stitch: 2 strands."),
    ("Stitch length", "Satin 8 mm or shorter; split longer areas into staggered rows (the stitch art shows where)."),
    ("Direction", "Łowicz flowers: stitches point to the flower centre. Leaves: herringbone from the vein. Tehuana flowers: rows of chain stitch follow the petal outline inwards."),
    ("Finishing", "Press face down on a towel. Velvet: steam from the back, do not press."),
]


def skeins(area_mm2: float, stitch: str, fabric: str) -> float:
    """Estimated DMC 8 m skeins for an area (inferred model, not measured).

    Satin at 0.38 mm spacing uses about 2 x 1/0.38 = 5.3 mm of strand per mm² (front +
    back). A skein gives 8 m x 6 strands; with 2 strands per needle that is 24 m of
    working thread (16 m with 3 strands). 30 % is added for travel, ends and waste."""
    strands = 3 if ("velvet" in fabric and stitch in ("satin", "longshort", "chain", "stem")) else 2
    per_mm2 = {"satin": 5.3, "longshort": 4.8, "chain": 4.2, "stem": 3.0, "cross": 4.4}.get(stitch, 5.0)
    working_m = 8.0 * 6 / strands
    need_m = area_mm2 * per_mm2 / 1000.0 * strands / strands
    return need_m * 1.3 / working_m


def motif_areas(m) -> dict:
    """Visible stitched area per (thread, stitch) in mm² (fills minus what covers them;
    lines as length x width; knots as 2 mm² each)."""
    from shapely.geometry import LineString, Polygon
    from shapely.ops import unary_union
    out = {}
    covered = None
    for e in reversed(m.elements):
        if e.kind == "fill" and len(e.pts) >= 3:
            p = Polygon(e.pts)
            p = p if p.is_valid else p.buffer(0)
            vis = p if covered is None else p.difference(covered)
            covered = p if covered is None else unary_union([covered, p])
            a = vis.area
        elif e.kind == "line":
            a = LineString(e.pts).length * max(e.width, 0.8)
        else:
            a = 2.0 * len(e.pts)
        k = (e.thread, e.stitch)
        out[k] = out.get(k, 0.0) + a
    return out
