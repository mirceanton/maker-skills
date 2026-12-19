# Identification marks reference

- Prefer recessed (deboss) glyphs on the face that prints **up**: a 0.4–0.6 mm recess there just
  skips material per layer (no bridging, no supports). Raised marks on the bed-side face float
  the part off the plate.
- Build: `sketch.text` + `solid.emboss {mode: "deboss", depth, targets, face: [point on the
  target face]}`.
- Fonts: the built-in font has no bold face (`bold: true` fails); point `font:` at a real bold
  `.ttf` copied into an `--allow-path` directory (MCP sessions only read allowed paths).
- Closed `sketch.line` loops (arrows, frames) stay under-constrained: `sketch.constraint.fix`
  their curves to keep dof 0.
- Hide finished mark sketches before snapshots or they overlay the render and fake the visual QA.
- Verify on the exported mesh, not just CAD: see the engraving section of
  [verification.md](verification.md).
