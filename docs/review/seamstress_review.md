# Seamstress review: can a seamstress make these dresses from the repository?

Date: 29 Dec 2026. Read as the seamstress who must cut and sew the four dresses from the booklets, the pattern files and the embroidery files alone. Labels: **verified** (computed or checked in the code and outputs), **recalled** (standard dressmaking practice from memory, not re-read), **inferred** (my judgement). Status: added, changed, or open.

## Missing pieces and markings

| ID | Finding | Label | What changed | Status |
|---|---|---|---|---|
| S1 | Every skirt has a 12 cm opening in the steps, but no placket piece and no notch for the end of the opening. | verified (piece list read) | New placket piece per skirt (D1-K to D4-K: continuous lap, 2 x 12 + 2 cm by 4 cm) with a centre notch; opening notch 12 cm below the waist on the seam edges; placket steps in the booklet. D3 placket in cotton lawn (velvet is too thick). | added |
| S2 | Interfacing was named in the steps ("interface half the waistband") but had no piece, fabric or quantity. The blouse button stand had none at all. | verified | Waistband interfacing (-C-i) and blouse button-stand interfacing (-A-7) pieces; sew-in silk organza or cotton organdy keeps the fibres natural; shopping list and fabric estimate include it. Gorset fronts are interfaced from the front pattern (cut line already said so). | added |
| S3 | Waistbands, skirts, ruffles and petticoat tiers had no notches, so CF, side seams and CB could not be matched. | verified | Waistband: notches and labels at CB, side, CF, side, CB and the underlap. Circle-skirt quarters: mid-arc notches on every curved edge (band joins and hem). Gathered panels: centre notch. Gores: hem centre. Holán: quarter marks. Petticoat tiers: matching centre notches; casing fold line. | added |
| S4 | No lengthen/shorten lines, the first thing a seamstress uses to adjust a pattern. | verified | Lengthen/shorten lines (double brown lines) on the blouse front and back, the long sleeve, all gorset panels and the gores; circle skirts and rectangles say "lengthen or shorten at the hem". | added |
| S5 | Pieces did not print their seam allowances; the seamstress had to look them up in the booklet table. | verified | Each piece label now prints its allowances by edge, for example "SA 1 cm; neck 0.6; side 1.5; hem 2", or "allowances included" for rectangles. | added |
| S6 | Lining yardage was "as shell" and the fabric estimate ignored lining copies. | verified (layout code read) | The cutting estimate now counts "+ N lining" and "lining the same" and adds them to the lining fabric. | changed |
| S7 | Embroidery that is enlarged or reduced for a size (D3 huipil field: x0.90 at 110, x1.05 at 122, x1.40 at 152) had only the size-110 drawing at 100 %, which is the wrong size for every size. | verified | Size-specific 1:1 transfers (`<motif>_transfer_<size>_1to1.pdf`); the web app and the command line draw the transfer for any measurements. | added |
| S8 | Wianek bases (15 mm headband), hooks and eyes, buttons, elastic and ribbons are bought, not cut. | verified | Listed under notions; ribbons capped at 35 cm free end (project rule). Elastic has a rubber core: an exception to the natural-fibre rule. | open (exception) |
| S9 | The velvet enagua (D3) is unlined. | inferred | Left unlined: the petticoat sits under it and velvet is warm. A seamstress may add a voile lining cut from the gore pattern. | open (choice) |

## Can the patterns be made from the files?

| ID | Question | Answer | Label |
|---|---|---|---|
| Q1 | Do the sewing patterns give everything needed to cut? | Yes for the three chart sizes and now for any measurements: every piece has cut line, sewing line, grain, notches, fold, seam allowances, cutting quantity, fabric, placement of embroidery and lace, lengthen lines. | verified (files generated and inspected) |
| Q2 | Do the construction steps cover every piece? | Yes after S1 and S2. Each step names the piece by code. A toile is required before cutting the shell. | verified |
| Q3 | Do the embroidery files give what is needed? | Yes: stitched preview, 1:1 transfer per size with satin directions and a 10 mm scale bar, counted charts with 14-count waste canvas, thread table with DMC numbers and skein estimates, placement on the pattern piece with distances. DMC numbers are recalled, not checked against a colour card. | verified, DMC recalled |
| Q4 | Can the vector patterns be adapted quickly to other measurements? | Yes. Enter the measurements in the web app (`webapp/`) or run `python -m dressgen.custom`; the parametric draft redraws every piece, regrades the embroidery placement, reruns the fit and safety checks, and re-estimates fabric. Before this pass the patterns existed only for 110, 122 and 152 cm. | verified (tests at 104, 110, 116, 128 and 140 cm pass all checks) |
| Q5 | Can a piece be projected on the cutting table? | Yes. The web app's projector mode draws one piece at a time at 1:1 through a four-corner calibration (it corrects keystone), with a 10 cm check grid, rotation, mirroring for pairs, and sections with 10 cm reference crosses for pieces larger than the projected area. | verified in headless Chrome (drawing), not on a real projector |

## Not checked

- The web app's own-measurement path in a real browser: the Pyodide engine loads `numpy` and `shapely` from the Pyodide CDN, which this environment cannot reach. The same Python code runs under CPython (tests pass), and Pyodide 314.0.8 with numpy loaded the package and drafted a size; shapely could not be loaded here.
- Projection accuracy on a real projector and table (calibration math tested to 1e-9 cm; lens distortion is not corrected, only keystone).
- Fit on Gaia: head, neck, upper arm and wrist are still estimates unless measured.
- The placket and interfacing quantities on real fabric.
