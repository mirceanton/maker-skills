---
name: identification-marks
description: "Use when adding text, arrows or other marks to a part (when the user asks for them)."
version: 2.0.0
author: maker
license: MIT
metadata:
  hermes:
    tags: [engraving, text, solidcraft]
---

# Identification marks

Details and gotchas: `docs/identification-marks.md`.

- Only when asked (Gridfinity bins get no text by default).
- Deboss 0.4–0.6 mm on the face that prints **up**; never raised marks on the bed face.
- `sketch.text` + `solid.emboss {mode: "deboss"}`; bold needs a real `.ttf` in an allowed path.
- Verify on the exported mesh: recess-floor plot, removed volume = area × depth, other features unchanged.
