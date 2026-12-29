---
name: dress-rendering
description: Render designs on a procedural 110 cm child mannequin with Blender (bpy as a Python module, Cycles CPU) and export a watertight STL figurine for 3D printing. Use for new renders, view changes, mannequin/skin/hair changes, or print exports.
---

# Rendering and print export

## Setup (Fedora + micromamba)
```bash
micromamba create -n dressrender -c conda-forge python=3.11 -y
micromamba activate dressrender
pip install bpy==5.0.1 numpy pillow scipy trimesh
```
(The cloud build used `uv venv -p 3.11` and the bpy 5.0.1 wheel from PyPI.) On the RTX 4090 set `sc.cycles.device = "GPU"` and enable CUDA/OptiX in `studio()`.

## Pipeline (`blender/scene.py`)
- `mannequin()`: lofted elliptic sections at Ottobre girths (chest 60 / waist 56 / hip 64 cm), arms 17° abducted, voxel-remeshed and smoothed. Skin `SKIN_HEX`, hair `HAIR_HEX`. Faceless by design.
- Garments: parametric shells. Tops = rays from the chest centre onto the body + offset, faces kept by masks (`keep_gorset`, `keep_blouse`). Skirts = analytic surfaces with folds (`skirt_surface`: circle, gathered, gored; `ruffle_surface`).
- Materials: `Fabric` (cotton/linen/wool/velvet/voile) with true-scale decals from `designs/<slug>/renders/tex/textures.json` (`python -m dressgen.textures` builds them).
- Views: front, side, back, top, threequarter, twirl (flared skirt), written to `designs/<slug>/renders/blender/`. `RES_PCT` env var scales resolution.
- Booklet illustrations are not Blender renders. They are watercolour images from an image-generation model, made from `designs/<slug>/render_prompts.md` (template: `docs/render_prompt_template.md`, style references: `docs/references/style/`), saved as `renders/<D>_front.png`, `_back.png`, `_twirl.png`. Image credits need the user's yes on the cost. Check each image against the flats and log mismatches in render_prompts.md.
- Print: `export_print()` thickens shells to 6.5 mm (≈0.9 mm at 150 mm figurine), joins, voxel-remeshes (3.5 mm), scales to mm, writes STL; then `python -m dressgen.printclean Dn` removes debris and internal voids.

## Checks
- Look at every render at 100 %: colour against palette hex, embroidery placement vs flats, no body poking through garments, back view not blocked by the wall.
- Print: `trimesh` watertight, one body, min wall ≥ 0.8 mm at print scale, flat base.
