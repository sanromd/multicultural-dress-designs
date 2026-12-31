# Project rules — multicultural dress designs

- Read NOTES.md first (handoff state), then docs/decisions.md.
- Keep only current, correct values and decisions in files, docs, design outputs, and PR descriptions. Remove a superseded value, a fixed fault, or an old decision when it changes; do not log history or keep a journal. Git history keeps the past.
- Fix every fault that the seamstress-consultant agent, the design-critic agent, or any review finds; do not leave it as a flagged note. Ask the client only about a client item or a choice between designs.
- Keep no lessons-learned notebook or other working notes about Claude's process in this repository.
- The engine, Blender scene, tests, skills and agents live in the `atelier/` git submodule (github.com/sanromd/folk-dress-atelier). The web app is atelier-studio (github.com/sanromd/atelier-studio), which uses the same engine. Run `git submodule update --init` after cloning.
- `.claude/skills` and `.claude/agents` are links into `atelier/.claude/`. Where a skill names `dressgen/`, `blender/`, `data/` or `tests/`, read `atelier/dressgen/` and so on. `designs/`, `docs/decisions.md` and `docs/research/references.md` are in this repository.
- Run engine commands from this repository root with `DRESSGEN_PROJECT=$PWD PYTHONPATH=atelier`, or use `make`, so outputs go to `./designs/<slug>/` and not into the submodule.
- Change the engine, skills or agents in the atelier repository (branch and PR there), then move the submodule pointer here. Do not edit files inside `atelier/` from this repository.
- Units: cm in pattern code, mm in embroidery and SVG output, metres in Blender. SI only. A4 paper.
- Every paragraph in markdown is one line (no hard wrap).
- Label claims: verified (source read or computed), recalled, or inferred. Record sources in docs/research/references.md.
- Embroidery must be original drawing on documented conventions; never copy designer pieces; never call an invented motif traditional.
- Child safety: EN 14682 (no neck cords under 7), no small hard parts at size 110, ribbons <= 35 cm, hem clearance >= 15 cm.
- Fibres: cotton, linen, wool, silk; list exceptions.
- Done means: `make test` passes, you inspected the preview PNGs after any visual change, and the seamstress-consultant agent reviewed every pattern, embroidery, or booklet change and fixed what it found.
- Higgsfield generation spends paid credits: run the matching `estimate_*_cost` tool, show the owner the credit cost, and generate only after the owner's yes. `.claude/settings.json` asks before each Higgsfield call and denies edits to `atelier/` and .claude/settings*.json.
- Do not put a child's name or photo in the repository; it is public. Call the child "the wearer".
