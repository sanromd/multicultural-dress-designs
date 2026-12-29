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
- `embroidery/` — stitched art (`*_stitched.png`, stitch-level rendering), vector colour keys, 1:1 transfer drawings (SVG/PDF) with thread keys and satin-direction guides, counted charts, DST/PES machine files for the counted bands, `manifest.json`. `placement/` holds placement diagrams and `placements.json` (position, scale and fit for every size). D1 has curved band transfers per size (1:1 and A4 tiled).
- `sketches/` — technical flats drawn from the pattern pieces, front and back, colour and line versions with numbered callouts (SVG/PDF/PNG).
- `renders/` — watercolour illustrations used in the booklet: front, back and twirl (image-generation model, prompts in `render_prompts.md`, known differences logged there). `renders/tex/` holds the true-scale textures. Blender renders, if you run them, go to `renders/blender/`.
- `render_prompts.md` — image prompts per view, a short version for tools with length limits, and the generation log with mismatches.
- `print/` — watertight STL figurine (150 mm tall) and `print_report.json`.

## Engine (atelier submodule)
The pattern engine, web app, Blender scene, tests, skills and agents come from [folk-dress-atelier](https://github.com/sanromd/folk-dress-atelier), included here as the git submodule `atelier/`. This repository keeps the four designs' outputs, decisions, research and reviews. After cloning, run `git submodule update --init`.

## Rebuild
```bash
git submodule update --init
micromamba create -n dress -c conda-forge python=3.12 -y && micromamba activate dress
pip install -r requirements.txt     # = atelier/requirements.txt
make patterns textures sketches prompts booklets   # outputs to ./designs/<slug>/
make test                           # atelier tests
# renders and print mesh (bpy needs Python 3.11):
micromamba create -n dressrender -c conda-forge python=3.11 -y && micromamba activate dressrender
pip install bpy==5.0.1 numpy pillow scipy trimesh
make renders print                  # Blender views to renders/blender/ + STL; RES_PCT=40 for quick tests
```
Or `make all`. Without make, prefix each command with `DRESSGEN_PROJECT=$PWD PYTHONPATH=atelier`, for example `DRESSGEN_PROJECT=$PWD PYTHONPATH=atelier python -m dressgen.build D2`.

## Skills and agents
`.claude/skills` and `.claude/agents` link to the atelier's copies (new-dress-design, pattern-drafting, folk-embroidery-charting, dress-rendering, seamstress-booklet, seamstress-consultant; costume-researcher, pattern-drafter, embroidery-designer, render-artist, design-critic), so Claude Code loads them here. Change them in the atelier repository.

## Status
First draft. Open questions and judgement calls: `docs/decisions.md`. Sources: `docs/research/references.md`. Handoff state: `NOTES.md`.

## Second pass (29 Dec 2026)
The review of every pattern piece, construction step and embroidery design is in `docs/review/second_pass_review.md`, with each finding labelled verified, recalled or inferred and its fix.

## Own measurements, web app and projector (29 Dec 2026)
- `DRESSGEN_PROJECT=$PWD PYTHONPATH=atelier python -m dressgen.custom D3 --height 116 --chest 62 ... --out out/name` writes the pattern, A4 tiles, A0 file, size-specific transfers and a README with checks and fabric for one child's measurements.
- The web app is in `atelier/webapp/`: chart sizes or own measurements, checks, downloads at 1:1, and a projector mode with four-corner calibration. Serve this repository root (`python -m http.server 8000`) and open `http://localhost:8000/atelier/webapp/?designs=../../designs/`. See `atelier/webapp/README.md`.
- The seamstress review (missing pieces, markings, adaptability) is in `docs/review/seamstress_review.md`.
