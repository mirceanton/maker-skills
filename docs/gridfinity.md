# Gridfinity reference

## Interface geometry

- 42 mm pitch. Bin body = 42·n − 0.5 mm (0.25 mm slide clearance per side), exterior vertical
  corners R4 (rounded before shelling).
- Female socket (baseplate), verified: 36.3/R1.15 at z0 → 37.7/R1.85 at z0.7 and z2.5 →
  42/R4 at z4.65. Model it as a real mating solid, not a decorative lattice.
- Male foot, two profiles in use. **Neither is physically confirmed yet**; the fit coupon decides:
  - `nominal`: mirror of the socket (above). A 42.0 mouth is zero-clearance in the cell.
  - `clearance` (**default for new bins**): 35.6/R0.8 at z0 → 37.2/R1.6 at z0.8 → straight
    waist to z2.6 → 41.5/R3.75 at z4.75.
- Feet: one per cell, built as loft (tip→waist) + straight waist + loft (shoulder→mouth), plus a
  waist-sized core extruded 1 mm into the body so the join is solid; all feet joined in one
  `solid.combine`. Foot bottom at Z=0; total height measured from foot bottom to rim.
- Supply a one-cell **male-foot** fit coupon (`gridfinity_bin.py --coupon`) whenever the base
  interface is new or dimensions are uncertain. (A female-socket floor coupon tests baseplates,
  not bins.)

## Baseline bin (verified against closed-form volumes)

Wall 1.6, pocket floor 1.6 above the foot top, pocket inner corners R2.4, front scoop R6 with
its axis at H − 4, cutter spanning past both wall faces. Rim comfort fillet ≈ R0.5 with
`tangent_chain: false` if wanted (larger radii fail next to a scoop).

```sh
python3 .agents/skills/gridfinity/scripts/gridfinity_bin.py --cells 2x1 --coupon --out models/<p>/cad
```

emits stage scripts + `expectations.json`; build each stage and check it with `sc_expect.py`.
Item pockets, dividers and label recesses are added as further stages on the saved `.sc`. Body
sizes in the generated script are literal numbers (only `H_total` and `wall` are parameters):
regenerate to resize.

## Layout budgeting

- Fewest cells: item + clearance + 2 walls + slide gap must fit n × 42 with room to spare. A grid
  that "nearly fits" fails.
- Drawer/shelf grids: budget columns together with every independent bin's two walls and sliding
  gaps; derive from the measured clear opening, not the furniture's outer width. For a
  no-border interior, put nominal grid mouths at the straight inner-wall coordinates.
- A narrower variant of an established drawer family keeps that family's height, wall styling and
  mating profile instead of the generic 45 mm. Resize scoop and label recess independently; when
  the scoop radius changes, derive edge picks from the new arc bottom (centre z − radius).
  Validate single-column socket access and the separating lattice on the exported mesh.

## Item pockets

- Prefer caliper numbers; cross-check product pages. If sources disagree, ask before modeling.
  Capture max L/W/H and anything needing relief (protrusions, cables, caps).
- Clearance: +0.2–0.3 mm per side on caliper dims; more (and say so) when dims came from photos or
  rulers.
- Leveling tools of different lengths: insertion depth = nominal length − desired exposed length;
  check the material left above the foot shoulders before cutting deeper. Depth-only revisions
  keep the printed-fit XY geometry; diff a per-pocket manifest. A thin top coupon validates
  openings/alignment, not full insertion.
- Hex-shank bits: hex pockets (see [solidcraft.md](solidcraft.md)); 1/4" bits ≈ 6.7 mm AF.
- Every pocket must break through the top: cutter ≥ 1 mm past the rim, and gate delivery on
  `check_pockets.py`.
