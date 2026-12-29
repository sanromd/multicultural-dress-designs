# Decisions to review

First-draft judgement calls. Each item: what I decided, why, and how to change it.

- **Sizes.** The brief says a 4-year-old and lists 5T (110 cm), 7T and 12T. I based the fit on 110 cm (Gaia, confirmed in your second message) and graded the same blocks to 122 cm (7T) and 152 cm (12). The 12 size uses a pre-pubertal girls' chart (Ottobre), so it suits a slim 11-12-year-old and needs a fitting.
- **Measurements.** Chest, waist, hip, back-waist, arm, outside leg and shoulder come from the Ottobre charts (verified). Neck, upper arm, wrist and head are inferred from chest or height. Measure Gaia before cutting; the toile step is in every booklet.
- **Regional choices.** Poland: Łowicz (striped wełniak, flat shaded flowers, black gorset) and Kraków (bodice cut, sawtooth ribbons, tabs, wianek with ribbons, eyelet embroidery). Mexico: Tehuana (huipil, enagua, holán) and china poblana (two-colour skirt, bead bands, rebozo). Argentina: paisana/china (shared blouse-skirt-petticoat), guarda pampa from the Pampean poncho, randa lace of Tucumán, ceibo flower, celeste. I left out ñandutí (mainly Paraguayan) and Andean aguayo (shared with Bolivia/Peru) to keep Argentine elements clearly Argentine.
- **Embroidery authenticity.** All embroidery is original drawing built on documented conventions: Łowicz shading in tonal bands, Tehuana cabbage roses in chain stitch on velvet, stepped-cross guarda pampa, bead-band geometry of the poblana blouse, filet-grid randa. No designer piece was copied. The randa chart is a filet simplification; real randa uses many needle-woven fills. I recommend commissioning the collar and cuff lace from El Cercado randeras.
- **Thread numbers.** DMC numbers are recalled from the DMC range, not checked against a physical card. Confirm every colour on a DMC card before buying.
- **Renders.** Booklet illustrations are watercolour fashion plates from an image-generation model (Higgsfield, seedream_5_5, round 1 on 2026-12-29), made from designs/<dress>/render_prompts.md after the user found the Blender renders below expectation and sent style references (docs/references/style/). They replace the Blender renders in renders/ and in the booklets. Image models move or invent details, so each image is checked against the flats and its mismatches are logged in render_prompts.md; the flats, patterns and embroidery files stay the construction reference. The Blender pipeline is kept for the STL figurine and writes any renders to renders/blender/.
- **Fibres.** All main fabrics are cotton, linen or wool. Exceptions: elastic (natural rubber core), fusible web for the appliqué (polyamide/cotton blends exist), and optional sequins. Interfacing can be cotton or silk organza.
- **Machine embroidery.** DST and PES files are provided only for the counted cross-stitch bands (guarda pampa, poblana band). The satin and chain-stitch flowers are hand-embroidery drawings; a digitiser should convert them if machine work is wanted.

## D1

- The china poblana skirt is usually red over green (recalled from museum pieces and folkloric dance dress); the castor wool and sequins are replaced here by cotton-linen and embroidery to keep organic fibres and a child-safe surface.
- The rebozo is a sash, not a shawl, so a 4-year-old can run in it. A real rebozo from Santa María del Río (blue-and-white ikat) could replace the striped cotton.
- The poblana band is counted cross stitch instead of glass beads (choking hazard at 110). For 152 beads are possible.

## D2

- The stripe sequence is original: Łowicz green ground (1930s) with Argentine celeste and ivory. Woven pasiak is ideal; a digitally printed wool challis is the practical fallback (file: renders/tex/stripes.png, 62 mm repeat).
- Łowicz gorsets are usually black velvet with flat floral embroidery or beading; the ceibo among the roses is the Argentine addition.
- The guarda pampa band replaces the embroidered ribbon at the Łowicz hem. It can also be a woven jacquard ribbon if one is available.

## D3

- Tehuana huipils are densely embroidered; the field here covers the front only (time and weight for a child). The back field is the same file, optional.
- Kraków eyelet (haft dziurkowy) on the holán is drawn from memory of the technique, not from a dated museum piece. Ready-made cotton broderie anglaise is an acceptable substitute.
- The huipil is cut with +10 cm ease and ends at the waist; Isthmus huipils vary in length and are often boxier.

## D4

- The gorset follows the Przewóz bodice (Kraków, 1933): sawtooth ribbons, covered buttons, folded tabs. Real Kraków gorsets are often beaded and sequined; here embroidery replaces beads for safety.
- The cut-work flags are an original design. Papel picado is Mexican tissue-paper cutting; wycinanki is Polish paper cutting. The joint motif is a new idea, not a historical tradition.
- Decorative lacing is stitched down; the real closure is hooks and eyes (EN 14682).

## Palette and the wearer

- Olive skin, brown eyes, brown hair: I used warm saturated tones (cochineal, emerald, marigold, garnet, cobalt, rosa mexicano) and warm ivory instead of optical white. Argentine celeste is one step deeper (#6fa8dc) than the pale flag tone so it does not wash out next to the skin. Inferred from common colour-analysis practice, not a measured skin colour.

## Fit and movement

- Skirt length = 0.68 x outside leg (45 cm at 110), mid-calf, ~20 cm floor clearance. Inferred as a safe parade length.
- Movement: D1 and D4 full circle skirts (D4 = best twirl), D2 gathered 2.2:1 wool, D3 gored skirt with 2.5:1 holán; ribbons and sash add motion.
- Blouse ease +10 cm chest, gorset +5 cm chest / +2.5 cm waist, huipil +10 cm (boxy). Make a toile.
- **Second pass (29 Dec 2026).** D1 bead band runs straight across the front yoke (a counted band cannot follow a round neck). D1 band over the skirt join is cut on the curve. D4 three-nation spray sits on the side-front panels (no room beside the Kraków trim at 110). D3 huipil carries the field front and back. Circle-skirt quarters are cut with the grain along CF/CB. Details and evidence in docs/review/second_pass_review.md.
