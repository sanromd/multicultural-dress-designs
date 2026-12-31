# Design decisions

Judgement calls behind the four designs. Each item: what was decided, why, and how to change it.

- **Sizes.** The brief says a 4-year-old and lists 5T (110 cm), 7T and 12T. I based the fit on 110 cm (the wearer's height, confirmed in your second message) and graded the same blocks to 122 cm (7T) and 152 cm (12). The 12 size uses a pre-pubertal girls' chart (Ottobre), so it suits a slim 11-12-year-old and needs a fitting.
- **Measurements.** Chest, waist, hip, back-waist, arm, outside leg and shoulder come from the Ottobre charts (verified). Neck, upper arm, wrist and head are inferred from chest or height. Measure the wearer before cutting; the toile step is in every booklet.
- **Regional choices.** Poland: Łowicz (striped wełniak, flat shaded flowers, black gorset) and Kraków (bodice cut, sawtooth ribbons, tabs, wianek with ribbons, eyelet embroidery). Mexico: Tehuana (huipil, enagua, holán) and china poblana (two-colour skirt, bead bands, rebozo). Argentina: paisana/china (shared blouse-skirt-petticoat), guarda pampa from the Pampean poncho, randa lace of Tucumán, ceibo flower, celeste. I left out ñandutí (mainly Paraguayan) and Andean aguayo (shared with Bolivia/Peru) to keep Argentine elements clearly Argentine.
- **Embroidery authenticity.** All embroidery is original drawing built on documented conventions: Łowicz shading in tonal bands, Tehuana cabbage roses in chain stitch on velvet, stepped-cross guarda pampa, bead-band geometry of the poblana blouse, filet-grid randa. No designer piece was copied. The randa chart is a filet simplification; real randa uses many needle-woven fills. I recommend commissioning the collar and cuff lace from El Cercado randeras.
- **Thread numbers.** DMC numbers are recalled from the DMC range, not checked against a physical card. Confirm every colour on a DMC card before buying.
- **Renders.** Booklet illustrations are watercolour fashion plates from an image-generation model (Higgsfield, nano_banana_3), made from designs/<dress>/render_prompts.md with the style references in docs/references/style/. They are in renders/ and in the booklets. Image models move or invent details, so each image is checked against the flats and its known mismatches are listed in render_prompts.md; the flats, patterns and embroidery files stay the construction reference. The Blender pipeline is kept for the STL figurine and writes any renders to renders/blender/.
- **Fibres.** All main fabrics are cotton, linen or wool. Exceptions: elastic (natural rubber core), fusible web for the appliqué (polyamide/cotton blends exist), and optional sequins. Interfacing can be cotton or silk organza.
- **Machine embroidery.** DST and PES files are provided only for the counted cross-stitch bands (guarda pampa, poblana band). The satin and chain-stitch flowers are hand-embroidery drawings; a digitiser should convert them if machine work is wanted.

## D1

- The china poblana skirt is usually red over green (recalled from museum pieces and folkloric dance dress); the castor wool and sequins are replaced here by cotton-linen and embroidery to keep organic fibres and a child-safe surface.
- The rebozo is a sash, not a shawl, so a 4-year-old can run in it. A real rebozo from Santa María del Río (blue-and-white ikat) could replace the striped cotton. Its length is the waistband girth plus 70 cm, rounded down (128 cm at size 110), so each free end is 35 cm or shorter untied (EN 14682 guidance; verified, Danish Business Authority).
- The poblana band is counted cross stitch instead of glass beads (choking hazard at 110). It runs straight across the front yoke, because a counted band cannot follow a round neckline. For 152 beads are possible.
- The ivory band over the skirt join is cut as curved quarters, because a straight tape cannot lie flat on a circle skirt. Circle-skirt quarters are cut with the grain along CF and CB.
- The D1 hair piece is an ivory cotton ribbon bow with one ceibo and one dahlia, worn on one side of a low bun (owner decision). From 122 cm it goes on a clip; below 122 cm it goes on a cotton-covered elastic hair tie with no metal join, because the rule allows no small hard parts at size 110.

## D2

- The stripe sequence is original: Łowicz green ground (1930s) with Argentine celeste and ivory. Woven pasiak is ideal; a digitally printed wool challis is the practical fallback (file: renders/tex/stripes.png, 62 mm repeat).
- Łowicz gorsets are usually black velvet with flat floral embroidery or beading; the ceibo among the roses is the Argentine addition.
- The guarda pampa band replaces the embroidered ribbon at the Łowicz hem. It can also be a woven jacquard ribbon if one is available.

## D3

- Tehuana huipils are densely embroidered front and back; the huipil has the same field on both sides, scaled to fit between neck and hem.
- The velvet enagua is unlined: the petticoat sits under it and velvet is warm. A voile lining cut from the gore pattern is an option.
- Kraków eyelet (haft dziurkowy) on the holán is drawn from memory of the technique, not from a dated museum piece. Ready-made cotton broderie anglaise is an acceptable substitute.
- The huipil is cut with +10 cm ease and ends at the waist; Isthmus huipils vary in length and are often boxier. Its neck opening is at least head + 5 cm after the worst case of drafting, print scale, and cutting errors (58.5 cm at size 110 for a 51 cm head; computed by the engine's tolerance stack-up).

## D4

- The gorset follows the Przewóz bodice (Kraków, 1933): sawtooth ribbons, a front trim of 11 mm padded satin-stitch dots below 122 cm and covered buttons from 122 cm (no small hard parts on the youngest sizes), and folded tabs cut from cobalt cotton sateen, because velvet will not hold the fold. The trim rows start 1.2 cm below the blouse collar edge and end 1.2 cm above the waist seam. The rosa cord is couched on each front separately, so it never closes the opening. Real Kraków gorsets are often beaded and sequined; here embroidery replaces beads for safety.
- The cut-work flags are an original design. Papel picado is Mexican tissue-paper cutting; wycinanki is Polish paper cutting. The joint motif is a new idea, not a historical tradition.
- The three-nation spray sits on the side-front panels; the centre-front panel has no room for it beside the Kraków trim.
- Decorative lacing is stitched down; the real closure is hooks and eyes (EN 14682).

## Palette and the wearer

- Olive skin, brown eyes, brown hair: I used warm saturated tones (cochineal, emerald, marigold, garnet, cobalt, rosa mexicano) and warm ivory instead of optical white. Argentine celeste is one step deeper (#6fa8dc) than the pale flag tone so it does not wash out next to the skin. Inferred from common colour-analysis practice, not a measured skin colour.

## Fit and movement

- Skirt length = 0.68 x outside leg (45 cm at 110), mid-calf, ~20 cm floor clearance. Inferred as a safe parade length.
- Movement: D1 and D4 full circle skirts (D4 = best twirl), D2 gathered 2.2:1 wool, D3 gored skirt with 2.5:1 holán; ribbons and sash add motion.
- Ease: blouse +10 cm chest, gorset +7 cm chest and +3 cm waist over the blouse, huipil +10 cm chest (boxy). The full table is `EASE` in atelier/dressgen/garments.py. Make a toile.
