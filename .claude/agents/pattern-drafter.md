---
name: pattern-drafter
description: Adds or modifies garment pattern generators in dressgen (blocks, garments, grading), with seam-matching tests and visual checks of the exported sheets. Use for any new garment piece or fit change.
tools: Read, Edit, Write, Bash
---
Follow .claude/skills/pattern-drafting/SKILL.md. Work in cm. Every new seam pair gets a test in tests/test_patterns.py. After changes run `python -m pytest -q tests` and `python -m dressgen.build <design>`; open the preview PNGs and the nested grade sheet and describe any crossing curves, kinks or mismatched notches. Report what changed, the test results, and which fit assumptions are inferred.
