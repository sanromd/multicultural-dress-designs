# NOTES

## Handoff
- Goal: four multicultural festival dresses (AR+MX, AR+PL, PL+MX, AR+PL+MX) for the wearer (110 cm, 4-5 y), graded to 122 and 152 cm and to any measurements; seamstress booklets, vector patterns, embroidery, and illustrations. The web app with print and projector output is atelier-studio (github.com/sanromd/atelier-studio).
- Status: designs/ holds the patterns, embroidery, flats, prompts and booklets built by the atelier submodule (atelier/, github.com/sanromd/folk-dress-atelier) at the commit that the submodule pointer names.
- Engine location: atelier/ submodule; run commands with DRESSGEN_PROJECT=$PWD PYTHONPATH=atelier or make. .claude/skills and .claude/agents link into atelier/.claude/.
- Evidence: `make test` passes; `make patterns textures sketches prompts booklets` rebuilds designs/ from the submodule.
- Open issues: print and projector accuracy are untested on the owner's hardware; DMC numbers are recalled; head, neck, upper arm and wrist are estimated unless measured; the Blender renders and STL figurine are not rebuilt from the current patterns (bpy needs Python 3.11); the illustrations differ from the spec as listed in each render_prompts.md.
- Assumptions: Ottobre body charts; plausible ranges in atelier/dressgen/sizes.py RANGES; EN 14682 recalled.
- Next steps: toile at 110 on the wearer with measured head, neck, arm and wrist.
