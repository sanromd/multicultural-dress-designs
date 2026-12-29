---
name: seamstress-booklet
description: Assemble the per-dress A4 PDF booklet for a seamstress (concept, palette, renders, flats, sizes, fabrics, pattern inventory, layouts, sewing order in Simplified Technical English, embroidery, safety, open questions, sources). Use after any change to a design's outputs.
---

# Seamstress booklet

Run `python -m dressgen.booklet Dn` after build, textures, flats and illustrations exist. Booklet layout: cover, contents and shopping list, concept, illustrations, flats with callouts, sizes and fitting, fabrics and settings, pieces, layouts, construction, one page per motif (stitched art, placement, threads), figurine, safety, decisions, sources. Seamstress text lives in dressgen/seamstress.py.

Content rules:
- Procedures in Simplified Technical English (one instruction per line, imperative, ≤ 20 words). Edit `dressgen/text.py` → `SEWING`.
- Keep numbers with units and conditions. Say which values are verified, recalled or inferred.
- Every design has a "Decisions to review" list (`DESIGN_FLAGS`) and the global list (`GLOBAL_FLAGS`).
- Sources listed with URLs (`REFERENCES`).
- A4, SI units, Oxford commas in prose.
After building, render the PDF to PNG (`pdftoppm -r 40`) and look at every page for overflow, empty images, or black renders.
