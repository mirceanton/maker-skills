# SolidCraft reference

Mechanics and hard-won gotchas for building parts with SolidCraft. The workflow itself is in
`.agents/skills/solidcraft-design/SKILL.md`; checks are in [verification.md](verification.md).

## Runtime

- The CLI is `$SOLIDCRAFT_CLI` (installed per profile by `scripts/setup.sh` into
  `$HERMES_HOME/bin/solidcraft-cli`, which is **not** on PATH: call it as `"$SOLIDCRAFT_CLI"`). On
  macOS it is `/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli`. Scripts in this repo
  find it via `$SOLIDCRAFT_CLI`, `PATH`, `$HERMES_HOME/bin`, then the macOS bundle.
- Discover before building: `solidcraft-cli --help`, `solidcraft-cli commands [ID]` (command
  catalog with exact params) and the bundled guides: `solidcraft-cli skill solidcraft-modeling
  reference.md`, `solidcraft-cli skill solidcraft-checking`. Never guess params from another CAD
  engine; they change between versions.
- Headless rendering uses the CPU rasterizer (`snapshot`). The path-traced `render` needs a GPU
  and is not available in the pod.
- Install tools with mise scoped to the profile (`MISE_DATA_DIR`/`MISE_CONFIG_DIR`/`MISE_CACHE_DIR`
  under `$HERMES_HOME`). Resolve the binary with `mise which` and call it by path; avoid bare
  `mise exec` (it can auto-install unrelated tools from inherited configs). No root, no writes to
  the read-only root filesystem.

## Two ways to drive it

**CLI script mode (default).** Each invocation is a fresh process; state lives in `.sc` files.

```sh
solidcraft-cli run stage1.commands.json --save part.sc               # new design
solidcraft-cli run stage2.commands.json --in part.sc --save part.sc  # next stage
solidcraft-cli eval part.sc --json-out measure.json                  # bodies[].volume_mm3/bbox/closed
solidcraft-cli run --in part.sc --out part.step --out part.stl --out part.3mf --quality fine
solidcraft-cli snapshot part.sc --out iso.png --view iso             # also front|top|bottom, --section z=N
solidcraft-cli script part.sc --out part.commands.json               # replayable script
```

- Command scripts are `{"commands": [{"command": "<id>", "params": {...}}]}`.
- A failed `run` writes nothing (the previous `--save` stays intact), so risky stages (blends,
  booleans) are safe to try. A fresh process without `--in` starts empty.
- `--param NAME=EXPR` only overrides existing named parameters.
- `script` export omits appearances and print-face assignments (the `.sc` keeps them). Replay it
  before claiming reproducibility.
- `.agents/skills/solidcraft-design/scripts/sc_expect.py` wraps `eval` and compares volume/bbox/body count.

**Headless MCP session.** For many dependent calls (topology picks, measure, screenshots) in one
process: `.agents/skills/solidcraft-design/scripts/sc_client.py calls.json outdir` runs
`solidcraft-cli mcp --headless` with `[{"tool": ..., "args": ...}]`, prints text results and
saves images to `outdir`. Manual protocol: JSON-RPC `initialize` (protocol `2025-06-18`), then
`notifications/initialized`, then `tools/list`; fail on JSON-RPC errors or `isError`.
`--allow-path DIR` must cover every file the session touches (fonts too). Start with
`skill_reference {skill:"solidcraft-modeling", file:"SKILL.md"}`. Never discard a connected
user's unsaved design; use a new headless process.

**Patching a `.sc` directly.** A `.sc` is a zip of `container.json` + `document.json` (+ cache).
`sc_patch.py` edits expressions or inserts features at the document level and rebuilds through
MCP; `sc_audit.py design.sc` lists dimensions that are still bare numbers instead of parameter
expressions.

## Geometry rules (mm, Z up)

- Center the XY footprint, bottom at Z=0. Parametrize sizes and positions (`solid.box` takes
  expressions in length/width/height and center/corner). Name every body, sketch and feature
  uniquely; keep count parameters whole numbers; write supported ranges into parameter comments.
- Round exterior vertical edges **before** shelling. `solid.shell` direction `inside` removes the
  top face; use the wall thickness for the base when suitable. Build inside features after the
  shell, then holes/cuts through walls. Blind holes and holes through one wall need a depth.
- Put uncertain booleans and blends in their own stage. Inspect topology once to pick real edges
  for small fillets/chamfers; never reuse edge indices from an earlier topology state.
- Rounded rectangle sketch: `sketch.create` (plane origin/x_dir/y_dir) →
  `sketch.draw.dimensioned` with `command: "sketch.rectangle.rounded"`, `params: {p0, p1, radius}`,
  `as_drawn: true, locate: true` → `sketch.finish`.
- Closed `sketch.line` loops stay under-constrained: `sketch.constraint.fix` their curves to reach
  dof 0.
- Half-round open-top finger scoop: a cylinder along Y centred on the wall's top edge, cutter
  extended past both wall faces (avoids a bridged closed handle).
- Pockets in an open-top organizer: keep the deck solid and cut **from above** (cutter starts
  above the top face, or extrude `direction: negative` from a sketch above it). Do not hollow
  first and then drill: pockets end up sealed under the top.
- Hex-shank tools need hex pockets on across-flats (AF + 0.2–0.35 mm); a round hole must exceed
  across-corners = AF × 1.155 or the tool cannot drop in, and it spins.
- Removable divider panels: size against the actual channel root span and slot width, verify as
  separate solids with interference checks, export thin panels flat and separately.

## Known traps

- `solid.move` can silently no-op before `solid.pattern.rectangular`. Place the source at its
  final position via sketch-plane origins, or emit one named copy per position from a script;
  assert bbox extent/symmetry after pattern + join.
- Reusing a builder for a second part: rename the body **and** the combine `tools` list together
  ("unknown body" otherwise).
- Rim fillets next to a scoop: tangent propagation limits the radius (~0.5 mm with
  `tangent_chain: false`); larger radii error out.
- Imported assemblies: `inspect_design` can report definition-local bounds; use `measure` /
  `inspect.measure` and `inspect.interference` (check `unchecked`, `truncated`, overlap volume).
- Snapshot renders overlay the origin axis triad; it can read as a stray nub in vision QA.
  Judge from several views plus numbers.
- Hide finished helper sketches (`browser.visibility {visible: false, items: [...]}`) before
  snapshots so they don't overlay the model.
- Reference model supplied by the user (3MF): read its mesh bbox and embedded previews
  (`Auxiliaries/Model Pictures/`) to match the style before building.

## Rendering and vision QA

- Render after each meaningful stage: iso + the views that expose the risk (bottom for feet,
  front for scoops, top for pocket mouths). Orbit camera: eye = target + d·(−sin yaw·cos pitch,
  −cos yaw·cos pitch, sin pitch); yaw 0 looks from −Y.
- Look at the image with vision and ask about specific risks (gaps, overhangs, pockets breaking
  through, engraving orientation). Section views can both hide bad cuts and fake good ones: the
  numbers decide, the picture only raises questions.
