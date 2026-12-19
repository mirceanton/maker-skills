#!/usr/bin/env python3
"""Independently validate exported meshes (STL / geometry 3MF). Exit 1 on any failure.

    validate_mesh.py part.stl part.3mf --volume 33814.93 [--size 83.5 41.5 45] [--rtol 0.002]
                     [--components 1] [--weld 1e-4] [--report evidence/mesh.json]

Checks: mm units (3MF), one connected component (or --components N), no degenerate triangles,
every edge shared by exactly two triangles, consistent orientation, positive volume, and —
when given — mesh volume vs the CAD volume and bbox size vs the CAD bbox. Raise --weld when
floating-point seams leave near-coincident vertices unmerged. Use --recenter for files a slicer
re-centred on its plate.
"""
import argparse
import hashlib
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meshlib import load_mesh, topology, weld  # noqa: E402


def check(path, a):
    vs, ts, unit = load_mesh(path, recenter=a.recenter)
    t = topology(*weld(vs, ts, a.weld))
    failures = []
    if not unit.startswith("millimeter"):
        failures.append(f"unit is {unit}, not millimeter")
    if t["components"] != a.components:
        failures.append(f"{t['components']} components, expected {a.components}")
    for k in ("degenerate_triangles", "open_or_nonmanifold_edges", "inconsistent_winding_edges"):
        if t[k]:
            failures.append(f"{t[k]} {k.replace('_', ' ')}")
    if t["volume_mm3"] <= 0:
        failures.append("non-positive volume (inverted normals?)")
    if a.volume is not None and not math.isclose(t["volume_mm3"], a.volume, rel_tol=a.rtol):
        failures.append(f"volume {t['volume_mm3']:.3f} != expected {a.volume:.3f} (rtol {a.rtol})")
    if a.size and any(abs(x - y) > a.atol for x, y in zip(t["size_mm"], a.size)):
        failures.append(f"size {[round(s, 3) for s in t['size_mm']]} != expected {a.size}")
    return {"file": str(path), "sha256": hashlib.sha256(Path(path).read_bytes()).hexdigest(),
            "unit": unit, **t, "ok": not failures, "failures": failures}


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("meshes", nargs="+", type=Path)
    p.add_argument("--volume", type=float, help="CAD volume in mm3")
    p.add_argument("--size", type=float, nargs=3, help="CAD bbox size x y z in mm")
    p.add_argument("--components", type=int, default=1)
    p.add_argument("--rtol", type=float, default=0.002, help="volume tolerance (tessellation)")
    p.add_argument("--atol", type=float, default=0.01, help="bbox tolerance, mm")
    p.add_argument("--weld", type=float, default=1e-4, help="vertex weld tolerance, mm")
    p.add_argument("--recenter", action="store_true")
    p.add_argument("--report", type=Path, help="also write the JSON report here (evidence)")
    a = p.parse_args()
    reports = [check(m, a) for m in a.meshes]
    text = json.dumps(reports, indent=2)
    print(text)
    if a.report:
        a.report.parent.mkdir(parents=True, exist_ok=True)
        a.report.write_text(text + "\n")
    sys.exit(0 if all(r["ok"] for r in reports) else 1)


if __name__ == "__main__":
    main()
