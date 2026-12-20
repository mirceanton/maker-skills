---
name: gridfinity
description: "Use when designing, resizing or tweaking a Gridfinity bin, organizer or baseplate."
version: 2.0.0
author: maker
license: MIT
metadata:
  hermes:
    tags: [gridfinity, 3d-printing, solidcraft]
---

# Gridfinity

Load `solidcraft-design` too. Geometry, profiles and gotchas: `docs/gridfinity.md`.

## Standing preferences (unless the user says otherwise)

- 45 mm total height (foot bottom to rim). Not a 7 mm multiple on purpose; don't round it.
- Fewest cells possible; snug fit (+0.2–0.3 mm/side on caliper dims, more if from photos).
- Finger scoops where they help lift *this* item (front wall by default).
- No stacking lips. No embossed/debossed text. Flat label recess only on request.
- Magnets: no default — ask when a bin would plausibly want them.
- `clearance` foot profile until a printed coupon proves otherwise; ship a fit coupon when the
  interface is new or dims are uncertain.

## Steps

1. Get item dims (calipers > product page > photos); ask when sources disagree.
2. Budget cells in Python; generate the base:
   `python3 .agents/skills/gridfinity/scripts/gridfinity_bin.py --cells NxM [--coupon] --out models/<p>/cad`
3. Build + `sc_expect.py` each stage, then add pockets/dividers as further stages, cut from above.
4. Gate delivery on `check_pockets.py` (every pocket opens through the top) + `validate_mesh.py`.
