# NOTES

## Handoff
- Goal: four multicultural festival dresses (AR+MX, AR+PL, PL+MX, AR+PL+MX) for Gaia (110 cm, 4-5 y), graded to 122 and 152 cm; seamstress booklets, vector patterns, embroidery, renders (front/side/back/top), 3D-print mesh, skills and agents.
- Status: first draft complete; awaiting the user's second-opinion notes for a full second pass.
- Completed work (evidence): patterns for 4 designs x 3 sizes (designs/*/patterns, 16 seam tests pass in tests/); embroidery motifs, charts, transfers, DST/PES (designs/*/embroidery); flats (designs/*/sketches); Cycles renders 6 views each (designs/*/renders); watertight single-body STL figurines (designs/*/print/print_report.json); booklets (designs/*/booklet).
- Failed approaches: metaball mannequin was far too slim (hip 45 cm instead of 64 cm) — replaced by lofted sections + voxel remesh. AgX view transform desaturated the palette — switched to Standard. Bing image search via browser is too verbose; Google Arts & Culture museum pages work.
- Open issues: see docs/decisions.md. Renders are not cloth-simulated; mannequin faceless; DMC numbers recalled; randa chart is a filet simplification; cutting layouts are estimates.
- Assumptions: Ottobre body charts; derived neck/upper arm/head; mid-calf skirt; EN 14682 rules recalled.
- Next steps: apply second-opinion notes; toile at 110 on Gaia; confirm DMC colours; decide on commissioning randa; optional cloth simulation (Blender cloth or Marvelous Designer) for drape-accurate renders; optional paid photoreal pass (Higgsfield) only after the user approves cost.

## Journal
- 2026-12-29: research (museum pages via Google Arts & Culture), pattern engine, embroidery library, four designs, renders, STL, booklets, skills, agents. Environment: Python 3.13 system for dressgen; bpy 5.0.1 on Python 3.11 venv for Blender.

- 2026-12-29 14:10: User found renders and booklets below expectation; sent four style references (watercolour/gouache fashion plates, front/back, top-down twirl). Saved them in docs/references/style/. Wrote designs/<dress>/render_prompts.md (front, back, twirl; full and short versions) from the booklet specs, and docs/render_prompt_template.md. No image generated; no credits spent. Booklet rework waits for the user's notes.
- 2026-12-29 14:08: Coordinator generated 12 Higgsfield images from render_prompts.md (round 1). Host d8j0ntlcm91z4.cloudfront.net is refused by the proxy in both sessions, so the images are not in the repo. Logged the coordinator's reported mismatches (twirl not top-down, back heads turned, skin too light, D1 back yoke band, D2 black shoes, D3 long ribbons, D4 front lacing on back) in each render_prompts.md, with prompt fixes for round 2. No regeneration, no booklet changes.
- 2026-12-29 16:25: User allowed the image host. Copied the 12 round-1 illustrations into designs/<dress>/renders/illustrated/ (checksums match the shared-folder copies). Checked each by eye against flats and specs; replaced the reported mismatches with my own findings and round-2 prompt fixes in each render_prompts.md. Extra findings: petticoat shows 5-10 cm (spec 2 cm), circle skirts drawn as gathered, D1 keyhole neck and side-front rebozo knot, D2 back sprays, D3 sleeves and gathered skirt, D4 flags mid-skirt. No regeneration, no booklet changes.
