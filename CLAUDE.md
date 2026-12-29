# Project rules — multicultural dress designs

- Read NOTES.md first (handoff state), then docs/decisions.md.
- Units: cm in pattern code, mm in embroidery and SVG output, metres in Blender. SI only. A4 paper.
- Every paragraph in markdown is one line (no hard wrap).
- Label claims: verified (source read or computed), recalled, or inferred. Record sources in docs/research/references.md.
- Embroidery must be original drawing on documented conventions; never copy designer pieces; never call an invented motif traditional.
- Child safety: EN 14682 (no neck cords under 7), no small hard parts at size 110, ribbons <= 35 cm, hem clearance >= 15 cm.
- Fibres: cotton, linen, wool, silk; list exceptions.
- Run `python -m pytest -q tests` after pattern changes; inspect preview PNGs after any visual change.
- Use the skills in .claude/skills and agents in .claude/agents.
