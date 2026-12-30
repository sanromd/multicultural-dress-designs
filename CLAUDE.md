# Project rules — multicultural dress designs

- Read NOTES.md first (handoff state), then docs/decisions.md.
- Keep only current, correct values and decisions in files, docs, design outputs, and PR descriptions. Remove a superseded value, a fixed fault, or an old decision when it changes; do not log history or keep a journal. Git history keeps the past.
- Fix every fault that the seamstress-consultant skill, the design-critic agent, or any review finds; do not leave it as a flagged note. Ask the client only about a client item or a choice between designs.
- Keep no lessons-learned notebook or other working notes about Claude's process in this repository.
- The engine, web app, Blender scene, tests, skills and agents live in the `atelier/` git submodule (github.com/sanromd/folk-dress-atelier). Run `git submodule update --init` after cloning.
- `.claude/skills` and `.claude/agents` are links into `atelier/.claude/`. Where a skill names `dressgen/`, `blender/`, `webapp/` or `tests/`, read `atelier/dressgen/` and so on. `designs/`, `docs/decisions.md` and `docs/research/references.md` are in this repository.
- Run engine commands from this repository root with `DRESSGEN_PROJECT=$PWD PYTHONPATH=atelier`, or use `make`, so outputs go to `./designs/<slug>/` and not into the submodule.
- Change the engine, skills or agents in the atelier repository (branch and PR there), then move the submodule pointer here. Do not edit files inside `atelier/` from this repository.
- Units: cm in pattern code, mm in embroidery and SVG output, metres in Blender. SI only. A4 paper.
- Every paragraph in markdown is one line (no hard wrap).
- Label claims: verified (source read or computed), recalled, or inferred. Record sources in docs/research/references.md.
- Embroidery must be original drawing on documented conventions; never copy designer pieces; never call an invented motif traditional.
- Child safety: EN 14682 (no neck cords under 7), no small hard parts at size 110, ribbons <= 35 cm, hem clearance >= 15 cm.
- Fibres: cotton, linen, wool, silk; list exceptions.
- Run `make test` after pattern changes; inspect preview PNGs after any visual change.
