# Verification reference

A successful command is not verification. Every claim about a part rests on numbers computed
independently of SolidCraft, then on the exported mesh.

## CAD stages

- Before modeling, compute expected volume, bbox and feature counts in Python (closed forms:
  rounded rectangle area = s² − (4 − π)r²; linear lofts between rounded rectangles are exact with
  Simpson's rule). Builders write these to `expectations.json`.
- After each stage: `sc_expect.py part.sc --expect expectations.json --stage <stage>`
  (or `--volume/--bbox/--bodies`). Volume is exact to ~1e-6 for these primitives; a mismatch
  means a feature missed, not "tessellation".
- Predict each cut from the material **actually present** at that stage. A cut into an
  already-hollow body removes only what is left, so a naive expectation can pass while the
  feature does nothing. A cut that leaves the volume unchanged missed; a join that adds a body
  did not touch.
- Walk driving parameters to their range ends and back; compare each state with analytic
  geometry and bbox, not just `errors: []`. Never save test variants over the deliverable.
- Layout: check gaps from sorted per-body bboxes and interference (overlap volume), not a
  perspective render.
- Count pocket centres from the script/topology, not from an occluded picture.

## Exported meshes (`.agents/skills/mesh-validation/scripts/`)

`validate_mesh.py part.stl part.3mf --volume V --size X Y Z [--report evidence/mesh.json]`
checks: mm units, one connected component, no degenerate triangles, every edge shared by
exactly two triangles, consistent orientation, positive volume, mesh volume ≈ CAD volume
(rtol 0.002 for fine tessellation), bbox size ≈ CAD bbox. Floating-point seams may need
`--weld 1e-3`. Validate the STL **and** the 3MF; they are tessellated separately.

`check_pockets.py part.stl --pockets pockets.json [--loops N]` proves pockets open through the
top: a vertical ray at each pocket centre must cross exactly twice (underside + floor at
top − depth) with no surface at the top, and the top face must have 1 + N boundary loops.
This is the gate against the **blank-box failure**: pockets drilled into a solid deck stayed
sealed under the top face while closed-solid, volume and section-render checks all passed; only
the slicer showed a solid block. Run it on every organizer with pockets. A scoop or notch that
merges a mouth with the outer edge reduces the loop count: pass `--loops`.

## Engraving / marks

On the exported mesh: plot only triangles lying on the recess-floor z and look at that image
(letters keep their counters, arrows point the right way); removed volume = Σ mark-profile area ×
depth; feature counts and world coordinates unchanged from the pre-mark design.

## Evidence

Keep `expectations.json`, the `sc_expect`/`validate_mesh`/`check_pockets` reports and the build
scripts in `models/<project>/evidence/` (local, not uploaded). The project README summarizes the
results and states actual clearances, manufacturing assumptions and what is **not** verified
(physical fit, loads, slicing).
