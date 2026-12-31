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
- `renders/` — watercolour illustrations used in the booklet: front, back and twirl (image-generation model, prompts in `render_prompts.md`, known mismatches listed there). `renders/tex/` holds the true-scale textures. Blender renders, if you run them, go to `renders/blender/`.
- `render_prompts.md` — image prompts per view, a short version for tools with length limits, and the known mismatches of the current illustrations.
- `print/` — watertight STL figurine (150 mm tall) and `print_report.json`. The figurine is not yet rebuilt from the current patterns (see `NOTES.md`).

## Engine (atelier submodule)
The pattern engine, Blender scene, tests, skills and agents come from [folk-dress-atelier](https://github.com/sanromd/folk-dress-atelier), included here as the git submodule `atelier/`. The web app is [atelier-studio](https://github.com/sanromd/atelier-studio), which uses the same engine. This repository keeps the four designs' outputs, decisions, research and reviews. After cloning, run `git submodule update --init`.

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
`.claude/skills` and `.claude/agents` link to the atelier's copies (design-brief, new-dress-design, pattern-drafting, folk-embroidery-charting, dress-rendering, seamstress-booklet, seamstress-consultant; costume-researcher, pattern-drafter, embroidery-designer, render-artist, design-critic, seamstress-consultant), so Claude Code loads them here. Change them in the atelier repository. `.claude/settings.json` asks before each Higgsfield call, because generation spends paid credits, and blocks edits inside `atelier/`.

## Status
Judgement calls: `docs/decisions.md`. Sources: `docs/research/references.md`. Handoff state: `NOTES.md`.

## Own measurements, web app and projector
- `DRESSGEN_PROJECT=$PWD PYTHONPATH=atelier python -m dressgen.custom D3 --height 116 --chest 62 ... --out out/name` writes the pattern, A4 tiles, A0 file, size-specific transfers and a README with checks and fabric for one child's measurements.
- The web app is [atelier-studio](https://github.com/sanromd/atelier-studio): chart sizes or own measurements, checks, print at 1:1 on any page size, a projector over the cutting table, an inspiration board whose `.zip` export unzips into `designs/<slug>/` with its `brief.md`, and a Design view that builds a dress from components.
