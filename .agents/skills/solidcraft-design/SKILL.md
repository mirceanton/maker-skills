---
name: solidcraft-design
description: "Use for any printable part designed or edited in SolidCraft: build, measure, render, export."
version: 2.0.0
author: maker
license: MIT
metadata:
  hermes:
    tags: [cad, solidcraft, 3d-printing]
---

# SolidCraft design

Details: `docs/solidcraft.md` (CLI, MCP, geometry rules, traps), `docs/verification.md`.

## Steps

1. Work in `models/<project>/` (`scripts/new-project.sh <project>`). Resume from there or
   ModelHub (`modelhub` skill) before starting anything new.
2. Read the installed CLI's guide once per session: `solidcraft-cli skill solidcraft-modeling reference.md`.
3. Compute expectations (volume, bbox, counts, clearances) in Python **before** modeling.
4. Build in small stages (`run ... --in part.sc --save part.sc`), one uncertain boolean/blend per
   stage, named features, parametric sizes.
5. After every stage: `.agents/skills/solidcraft-design/scripts/sc_expect.py part.sc --volume V --bbox ...` must pass.
6. Snapshot meaningful stages and look at them with vision; ask about the specific risks.
7. Export STEP, STL, 3MF (`--quality fine`) and run the `mesh-validation` skill before calling
   anything done.

## Scripts (`.agents/skills/solidcraft-design/scripts/`)

- `sc_expect.py` — measure a `.sc` and compare with expected volume/bbox/bodies.
- `sc_client.py` — run a list of MCP tool calls in one headless session.
- `sc_patch.py` / `sc_audit.py` — patch a `.sc` document; list non-parametric dimensions.
