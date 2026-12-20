---
name: mesh-validation
description: "Use before delivering or uploading any part: export and independently validate the meshes."
version: 2.0.0
author: maker
license: MIT
metadata:
  hermes:
    tags: [mesh, stl, 3mf, verification]
---

# Mesh validation

Details: `docs/verification.md`. Scripts in `.agents/skills/mesh-validation/scripts/` (stdlib only).

1. Export exact STEP, the `.sc`, one-part STL and geometry-only 3MF (`--quality fine`). A geometry
   3MF is not a sliced project; don't call it one.
2. `validate_mesh.py part.stl part.3mf --volume <CAD mm3> --size X Y Z --report models/<p>/evidence/mesh.json`
3. Parts with pockets/mouths: `check_pockets.py part.stl --pockets pockets.json --report ...`
4. Keep reports and build scripts in `models/<p>/evidence/`; summarize them in the README with
   what is still unverified (`docs/claims.md`).
