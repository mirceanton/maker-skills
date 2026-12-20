#!/usr/bin/env python3
"""Prove every pocket really opens through the top face of an exported mesh. Exit 1 on failure.

    check_pockets.py part.stl --pockets pockets.json [--top 45] [--loops N] [--report evidence/pockets.json]
    check_pockets.py part.stl --pocket mouth,0,0,38.65 --pocket bit1,-20,10,12

pockets.json: [{"name": "bit1", "x": -20, "y": 10, "depth": 12}, ...] in CAD coordinates.

For each pocket a vertical ray through (x, y) must cross the mesh exactly twice: the part's
underside and the pocket floor at top - depth. A third crossing means a hidden internal void; a
crossing at the top means the mouth is capped (the "blank box" failure: section renders and CAD
volume both pass while the slicer shows a solid block). The top face must also have
1 + len(pockets) boundary loops (outer edge + one per mouth); pass --loops when a scoop or notch
merges a mouth with the outer edge, or when pockets share one mouth.

Pick (x, y) over solid underside (not over a gap between Gridfinity feet), and nudge it off exact
mesh vertices if a hit is missed.
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from meshlib import boundary_loops_at, load_mesh, ray_z, weld  # noqa: E402


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("mesh", type=Path)
    p.add_argument("--pockets", type=Path, help="JSON list of {name, x, y, depth}")
    p.add_argument("--pocket", action="append", default=[], help="name,x,y,depth (repeatable)")
    p.add_argument("--top", type=float, help="top face z (default: mesh max z)")
    p.add_argument("--loops", type=int, help="expected top boundary loops (default 1 + pockets)")
    p.add_argument("--recenter", action="store_true", help="for slicer-recentred files")
    p.add_argument("--tol", type=float, default=0.01, help="floor depth tolerance, mm")
    p.add_argument("--report", type=Path)
    a = p.parse_args()

    pockets = json.loads(a.pockets.read_text()) if a.pockets else []
    for spec in a.pocket:
        n, x, y, d = spec.split(",")
        pockets.append({"name": n, "x": float(x), "y": float(y), "depth": float(d)})
    if not pockets:
        p.error("give --pockets or --pocket")

    vs, ts, _ = load_mesh(a.mesh, recenter=a.recenter)
    pts, tris = weld(vs, ts)
    top = a.top if a.top is not None else max(q[2] for q in pts)
    want_loops = a.loops if a.loops is not None else 1 + len(pockets)
    loops = boundary_loops_at(pts, tris, top)

    results, ok = [], loops == want_loops
    for pk in pockets:
        hits = ray_z(pts, tris, pk["x"] + 0.0131, pk["y"] + 0.0173)  # off exact vertices/edges
        floor = top - pk["depth"]
        problems = []
        if any(abs(h - top) < 1e-3 for h in hits):
            problems.append("mouth capped at the top face")
        if not hits or abs(max(hits) - floor) > a.tol:
            problems.append(f"highest surface {max(hits) if hits else None} != floor {floor:.3f}")
        if len(hits) != 2:
            problems.append(f"{len(hits)} crossings {hits} (expected underside + floor)")
        ok &= not problems
        results.append({**pk, "crossings_z": hits, "floor_z": floor, "open": not problems, "problems": problems})

    report = {"file": str(a.mesh), "top_z": top, "top_boundary_loops": loops, "expected_loops": want_loops,
              "pockets": results, "ok": ok}
    text = json.dumps(report, indent=2)
    print(text)
    if a.report:
        a.report.parent.mkdir(parents=True, exist_ok=True)
        a.report.write_text(text + "\n")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
