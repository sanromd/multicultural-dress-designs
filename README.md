# Multicultural dress designs

Four festival dresses for a girl (base size 110 cm, graded to 122 and 152 cm) that combine garments and embroidery from **Poland**, **Mexico** and **Argentina**. Each design has a seamstress booklet, vector sewing patterns, embroidery transfers and charts, technical flats, renders and a 3D-printable figurine.

| ID | Title | Countries | Booklet |
|---|---|---|---|
| D1 | Dos Chinas | Argentina + Mexico | `designs/d1-dos-chinas/booklet/` |
| D2 | Pampa i Łowicz | Argentina + Poland | `designs/d2-pampa-i-lowicz/booklet/` |
| D3 | Wianek Tehuano | Poland + Mexico | `designs/d3-wianek-tehuano/booklet/` |
| D4 | Tres Patrias · Trzy Ojczyzny | Argentina + Poland + Mexico | `designs/d4-tres-patrias/booklet/` |

## Folder map (per design)
- `booklet/` — A4 PDF for the seamstress (start here).
- `patterns/<size>/` — `*_patterns.svg` (full scale, editable vector, mm), `*_A4_tiled.pdf` (home printer, 1 cm overlap, 10 cm test square), `*_fullsize_plotter.pdf`, preview PNG, cutting layouts. `patterns/*_nested_all_sizes.svg` overlays the three sizes.
- `embroidery/` — colour previews, 1:1 transfer drawings (SVG/PDF) with thread keys, counted charts, DST/PES machine files for the counted bands, `manifest.json`.
- `sketches/` — technical flats, front and back (SVG/PDF/PNG).
- `renders/` — Cycles renders: front, side, back, top, three-quarter, twirl. `renders/tex/` holds the true-scale textures.
- `print/` — watertight STL figurine (150 mm tall) and `print_report.json`.

## Rebuild
```bash
micromamba create -n dress -c conda-forge python=3.12 -y && micromamba activate dress
pip install -r requirements.txt
python -m dressgen.build            # patterns + embroidery for all designs
python -m dressgen.textures         # render textures
python -m dressgen.sketches         # technical flats
# renders and print mesh (bpy needs Python 3.11):
micromamba create -n dressrender -c conda-forge python=3.11 -y && micromamba activate dressrender
pip install bpy==5.0.1 numpy pillow scipy trimesh
python blender/scene.py D1          # all views + STL; RES_PCT=40 for quick tests
python -m dressgen.printclean       # remove debris/voids from the STL
python -m dressgen.booklet          # booklets
python -m pytest -q tests           # seam-matching tests
```
Or `make all`.

## Skills and agents
`.claude/skills/` (new-dress-design, pattern-drafting, folk-embroidery-charting, dress-rendering, seamstress-booklet) and `.claude/agents/` (costume-researcher, pattern-drafter, embroidery-designer, render-artist, design-critic) let Claude Code repeat this pipeline for new dresses.

## Status
First draft. Open questions and judgement calls: `docs/decisions.md`. Sources: `docs/research/references.md`. Handoff state: `NOTES.md`.
