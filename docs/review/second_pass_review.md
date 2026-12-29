# Second-pass review: patterns, construction and embroidery

Date: 29 Dec 2026. Scope: every pattern piece, construction step and embroidery design of D1-D4, after Damian's note that the booklets fell short on drawings, content and layout. Each finding has a label: **verified** (computed or read in a source), **recalled** (standard practice from memory, not re-read), **inferred** (my judgement). Status: fixed, changed, or open.

## Patterns and fit

| ID | Finding | Label | Fix | Status |
|---|---|---|---|---|
| P1 | D3 huipil neck opening was 50.2 cm round; the head girth at 110 cm is about 51 cm, so the huipil could not go over the head. | verified (computed); head girth recalled | Opening now at least head + 5 cm (58 cm at 110), front 8 cm and back 3 cm deep; test `test_huipil_goes_over_the_head`. | fixed |
| P2 | D2/D4 gorset strap ended 1 cm beyond the blouse shoulder point, so it covered the top of the puff sleeve. | verified (computed) | Strap 5.2 cm at 110, ends 3.4 cm inside the blouse shoulder point; armhole cut in; test `test_gorset_strap_inside_blouse_shoulder`. | fixed |
| P3 | Gorset ease was 5 cm over a gathered lawn blouse. | inferred | 7 cm at the chest, 3 cm at the waist. | changed |
| P4 | The petticoat lace ended level with the skirt hem, but the booklet said it shows 2 cm below. | verified (computed) | Petticoat length now measured to the lace edge: skirt + 2 cm (D1, D2, D4), skirt - 3 cm (D3, hidden); test. | fixed |
| P5 | D1 ivory band over the skirt join was a straight tape. On a circle skirt the two edges of a 5 cm band at r = 34 cm differ by 15 %, so a tape cannot lie flat. | verified (computed) | Band cut as four curved quarters; curved 1:1 transfer per size (A4 tiled); test `test_d1_band_matches_join`. | fixed |
| P6 | D1 sleeve band was 2.0 cm wide but carries a 2.5 cm counted band. | verified (computed) | Sleeve band 3.2 cm finished. | fixed |
| P7 | D1 bead band was described "around the front neckline". A counted band cannot follow a round neck. | inferred | Band runs straight across the front yoke, 2 cm below the CF neck point, ending 2 cm before the armholes. | changed |
| P8 | Circle-skirt waist was drafted at waist + 2 cm with no allowance for the bias stretching while sewn. | recalled | Radius drafted for waist + 0.5 cm; stay-stitch at once; eases to the waistband. | fixed |
| P9 | Circle-skirt quarters had the grain on the 45° line: about twice the fabric (D4: 2.8 m) and bias CF/CB seams. | verified (computed) | Grain parallel to the CF/CB edge; quarters nest two across (D4: 1.5 m at 110). | fixed |
| P10 | Cutting layouts ignored grain lines and velvet nap, laid the bias strip straight, and gave embroidered pieces no frame margin. | verified (code read) | Layouts rotate every piece to its grain, keep one nap direction, turn bias 45°, and reserve a 5 cm frame round embroidered pieces. | fixed |
| P11 | D3 huipil arm opening was 18.5 cm from the shoulder fold (deeper than the armhole needs). | inferred | 16 cm at 110 (scye depth + drop). | changed |
| P12 | Blouse, sleeve cap ease, princess seams, side seams and waistband lengths. | verified (tests) | No change needed; 16 original tests still pass. | ok |

## Construction

| ID | Finding | Label | Fix | Status |
|---|---|---|---|---|
| C1 | Gorset steps sewed the side seams before bagging the lining, then said "turn through the shoulders": the order did not work. | recalled (standard lined-vest method) | Sew shoulders only, join at neck, CF and armholes, turn through the open sides, then sew each side seam velvet-to-velvet and lining-to-lining in one pass. | fixed |
| C2 | Velvet: no instruction on nap direction, pressing or frames. | recalled | Single-layer cutting, nap up, one direction; needle board; slate frame and topping for embroidery. | fixed |
| C3 | Huipil steps cut the neck before testing it and mixed the lining order. | inferred | Head test on the toile, side seams first, neck stitched and cut with the lining, slip-stitched arm openings and hem. | fixed |
| C4 | No seam finishes, machine settings, fabric weights, fitting checklist or adjustment rules. | inferred (content gap) | Added: fabric table (weight, width, needle, stitch length, pressing), seam-finish table, toile checklist, adjustment rules. | fixed |
| C5 | Blouse sleeve setting was ambiguous (flat vs in the round). | inferred | Flat method stated; French seams; lace and band order stated. | fixed |
| C6 | D4 tabs, sawtooth, buttons and cord were mentioned but not measured. | inferred | Positions given (ribbon 0.9 cm, buttons 2.7 cm from CF), tab size and overlap, binding. | fixed |

## Embroidery

| ID | Finding | Label | Fix | Status |
|---|---|---|---|---|
| E1 | Embroidery previews were flat colour shapes with a hatch pattern: they did not show stitches. | verified (looked) | New stitch renderer: satin stitches 0.38 mm apart along the stitch direction, split satin over 8 mm, radial stitches in Łowicz shaded bands, long-and-short rows, chain-stitch rows following the outline (Tehuana), stem, French knots, cross stitch on waste canvas, darned filet. | fixed |
| E2 | No placement: motifs had sizes but no positions, and fit was never checked. | verified | Placement module puts every motif on its pattern piece for each size, checks a 1.2 cm margin inside the seam line, prints anchors and the enlargement per size, and draws the outline on the pattern sheets. | fixed |
| E3 | D3 huipil field (19 cm) was taller than the space between neck and hem (17.5 cm at 110). | verified (computed) | Field scaled to 90 % at 110 (105 % at 122, 140 % at 152); back field added (Tehuana huipils are worked on both sides — recalled). | fixed |
| E4 | D4 spray was 44 mm wide; at 110 only 2.7 cm remain between the Kraków trim and the princess seam. | verified (computed) | Spray redrawn as a 31 mm vine and moved to the side-front panels. | changed |
| E5 | D4 flag count said 10-14; at 2.5 cm spacing the hem needs 32 (110), 36 (122), 44 (152). | verified (computed) | Count corrected in the spec, the flats and the prompts. | fixed |
| E6 | Satin areas longer than about 8-10 mm snag; draft 1 did not say so. | recalled | Split satin shown in the stitch art and stated in the steps. | fixed |
| E7 | Velvet embroidery needs topping above and a frame, not a hoop, and more strands. | recalled | Technique table and steps. | fixed |
| E8 | No thread quantities. | inferred model | Skein estimate per colour from the stitched area (satin ≈ 5.3 mm of strand per mm², 24 m working thread per skein, + 30 %). | added (estimate) |
| E9 | Transfers had no stitch direction or scale bar. | inferred | Blue dotted satin-direction guides and a 10 mm bar on every transfer. | fixed |
| E10 | DMC colour numbers are recalled, not checked against a card. | recalled | Unchanged; flagged in every booklet. | open |
| E11 | Machine files (DST/PES) exist only for the counted bands; satin and chain flowers need a digitiser. | verified | Unchanged; flagged. | open |

## Drawings and layout

| ID | Finding | Label | Fix | Status |
|---|---|---|---|---|
| D1 | Flats were coloured blocks with balloon sleeves, not usable as technical drawings. | verified (looked) | Flats now drawn from the size-110 pattern pieces with seam lines, topstitching, gathers, folds, buttons, trims and true-scale embroidery; colour and line versions; numbered callouts with a list in the booklet. | fixed |
| D2 | Booklet layout was a plain document: no navigation, small images, embroidery pages without context. | verified (looked) | New layout: coloured header with section, cover with illustrations, contents and shopping list, full-width flats, one page per motif with stitched art, placement diagram and thread table. | fixed |
| D3 | Round-1 illustrations differ from the spec (twirl not top-down, head turned in back views, skin too light, piece errors per dress). | verified (looked) | Round-2 prompts written with the fixes and the second-pass changes; not generated (needs credits). | open |

## Not checked

- DMC numbers against a physical card; thread estimates against a stitched sample.
- The bodice block against Aldrich's published draft (method recalled; proportions computed).
- Head, neck, upper-arm and wrist girths (inferred from height or chest): measure Gaia.
- EN 14682 wording in the current edition (recalled).
- Cutting layouts against a real cut (automatic shelf packing; a cutter will do better).
- Fabric behaviour: velvet drape, wool challis gathers, holán starch.
- The 3D figurine still shows the first-draft garments.
