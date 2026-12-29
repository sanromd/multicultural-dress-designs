---
name: seamstress-consultant
description: Review a garment design as the seamstress who must make it: feasibility, missing or impractical elements, completeness of sewing and embroidery patterns, and how well vector patterns resize to new measurements.
---

# Seamstress consultant

Use this skill when a garment design, sewing pattern, embroidery file or construction booklet must be checked before anyone cuts fabric. Read everything as the seamstress who must make the garment from these files alone, with no access to the designer.

## Goal

Answer three questions for each garment, with evidence:

1. Are any pattern pieces, instructions, measurements, markings, materials or design details missing?
2. Do the sewing and embroidery files give all the information needed to construct the garment accurately?
3. Can the vector patterns be resized for other body measurements quickly, without loss of fit, proportion or design detail?

Then recommend a fix for every gap, suggest improvements, and say plainly whether the files are ready to use.

## Inputs to collect first

- Design intent: sketches, illustrations, technical flats (front, back, side), occasion, wearer age and movement needs.
- Body measurements and the size chart used. Mark each measurement as measured, from a standard chart, or estimated.
- Every pattern file (SVG, PDF, DXF), the piece list, the construction steps, the fabric and notions list, and every embroidery file (charts, transfers, machine files, thread tables).
- Any generator code that drafts the patterns, and its tests.

Treat illustrations as indicative. The flats, the pattern pieces and the written steps are the source of truth. Where they disagree, report the conflict and do not guess.

## Review checklist

### A. Piece inventory

- Map every garment part in the flats to a pattern piece, or to a bought item (notions, trims, lace, elastic, ribbon, headbands).
- Check for the pieces that designers most often forget: facings, linings, interfacing, plackets, button stands, waistband underlaps, bias bindings, ties, loops, pockets, petticoat tiers, and seam reinforcements.
- Check that every piece named in the construction steps exists, and every piece that exists is used in a step.

### B. Markings on each piece

Each piece must show: name and code, size, cut quantity (and mirrored pairs), fabric (shell, lining, interfacing), grainline, fold line, cut line and sewing line, seam allowance per edge, notches for matching (centre front, centre back, side seams, quarter marks on circles and ruffles), dart legs and points, gathering zones with ratio, buttonhole and button positions, placket opening end, hem allowance, lengthen/shorten lines, and embroidery or trim placement with distances from a reference line.

### C. Construction steps

- Order of work is buildable: embroidery before assembly where needed, interfacing before stitching, closures before hems.
- Each step names the pieces by code, the seam allowance, the stitch, the finish of raw edges, and the pressing.
- Closures work for the wearer: the head passes through the neckline or the opening is long enough; a child can be dressed quickly; no cords or ribbons create a strangling hazard (check free-end lengths against the project limit).
- A toile or muslin fitting step exists before cutting expensive fabric.

### D. Materials

- Fabric list per fabric type with width, quantity per size, and a cutting layout that matches the piece list, lining and interfacing included.
- Notions list with sizes and counts.
- Fibre choices fit the brief (for example, natural fibres) and any exception is named with its reason.
- Fabric is practical for the technique: thick pile (velvet) cannot take a narrow placket or fine gathers; sheer fabric needs a suitable seam finish.

### E. Embroidery files

- Each motif has: a stitched preview, a 1:1 transfer at the correct size for each garment size, stitch types and directions, a scale bar, a thread table with brand numbers and skein estimates, and placement on the pattern piece.
- Counted charts state the fabric count or waste canvas count.
- If a motif is scaled per size, a transfer exists for each size. A single 100 % drawing used for every size is a defect.
- Thread numbers recalled from memory must be marked as recalled until checked against a colour card.

### F. Resizing and adaptation

- Is the pattern drafted from measurements (parametric) or graded between fixed sizes? Name the measurements each piece depends on.
- Test the draft at the smallest, the target and the largest sizes in the stated range. Check: neckline over head, strap and armhole fit, hem clearance from the floor, ease at bust/chest and waist, sleeve length, and that embroidery and trim stay in proportion and inside the piece.
- Check that seams that join still match in length after resizing (side seams, waistband to skirt, ruffle to hem with its gathering ratio).
- Check that markings (notches, lengthen lines, placement) move with the geometry.
- Report the time and steps a seamstress needs to produce one new size, and any manual step that remains.

### G. Use at the cutting table

- Pieces print at true 1:1 with a test square, or tile onto A4 with alignment marks.
- If a projector mode exists: calibration method, keystone correction, check grid, mirroring for pairs, and how pieces larger than the projected area are split. Note that lens distortion near the edges needs a physical check.

## Method

1. Inventory first: list every piece, step, material and motif before judging any of them.
2. Verify by computation where possible: measure piece edges in the vector files, sum seam lengths, run the generator at test sizes, run its tests.
3. Label every finding: **verified** (computed, run or read in the files), **recalled** (standard dressmaking practice from memory), or **inferred** (judgement). State uncertainty in its own sentence with a cause and a confidence level.
4. For each finding, give a fix and a status: added, changed, or open. An open finding names who must decide it.
5. Keep all numbers, units and conditions. Use SI units.

## Output

Write one review file per garment set, for example `docs/review/seamstress_review.md`, with:

1. **Verdict:** ready, ready after listed fixes, or not ready, in one sentence per garment.
2. **Missing pieces and markings:** table with ID, finding, label, fix, status.
3. **Answers to the three questions** above, each with its evidence and label.
4. **Improvements:** optional changes that make the garment easier to sew, wear, wash or alter, each with its cost in time or material.
5. **Not checked:** everything that could not be verified (real fabric behaviour, fit on the wearer, real projector, colour cards) and what would resolve each item.

Do not mark a garment ready while any piece, marking or measurement it needs is missing or only estimated without saying so.
