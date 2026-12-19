#!/usr/bin/env python3
"""List the dimensions in a SolidCraft .sc design that are still plain numbers, not parameter expressions.

Usage: sc_audit.py design.sc [--all]

Reads document.json from the .sc archive (a zip) and prints, per feature, every value that drives
geometry but is a bare number (or a numeric string such as "90" or "3 mm"):
- sketch point coordinates with no expression, unless a constraint positions the point,
- sketch constraint/dimension values whose model parameter (dN) is a bare number,
- feature fields (distance, radius, diameter, depth, offsets, origins, ...) that are numbers.

Skipped, because they are not dimensions: edge/face picks, direction vectors, cached positions of
holes placed from a sketch, ids. Zero coordinates are skipped unless --all is given.
"""
import json
import re
import sys
import zipfile

SKIP = {"edges", "edge_refs", "faces", "face_refs", "edge_names", "face_names", "id", "counters", "pos",
        "dir", "dir1", "dir2", "direction", "normal", "x_dir", "y_dir", "min", "max", "a", "b", "p", "q",
        "sketch", "param_names", "body_names", "construction", "fixed", "suppressed", "features",
        "targets", "bodies", "created_bodies", "ids", "param", "type", "name", "convention", "operation"}
NUMERIC = re.compile(r"^\s*-?\d+(\.\d+)?\s*(mm|deg|in)?\s*$")


def is_literal(v):
    if isinstance(v, bool):
        return False
    if isinstance(v, (int, float)):
        return True
    return isinstance(v, str) and bool(NUMERIC.match(v))


def num(v):
    return float(re.match(r"\s*(-?\d+(\.\d+)?)", v).group(1)) if isinstance(v, str) else float(v)


def walk(obj, path, out, skip_zero):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in SKIP:
                continue
            if k == "position" and "points" in obj:
                continue  # cached from the sketch the hole is placed on
            walk(v, f"{path}.{k}" if path else k, out, skip_zero)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            walk(v, f"{path}[{i}]", out, skip_zero)
    elif is_literal(obj) and not (skip_zero and num(obj) == 0):
        out.append(f"{path} = {obj}")


def main():
    path = sys.argv[1]
    show_all = "--all" in sys.argv
    doc = json.loads(zipfile.ZipFile(path).read("document.json"))
    model = {p["name"]: p["expr"] for p in doc["params"] if p.get("model")}
    user = [p for p in doc["params"] if not p.get("model")]
    print(f"{len(user)} user parameters, {len(model)} model parameters, {len(doc['features'])} features")
    total = 0
    for f in doc["features"]:
        rows = []
        sk = f.get("sketch") if isinstance(f.get("sketch"), dict) else None
        if sk:
            constrained = set()
            for c in sk.get("constraints", []):
                for k in ("p", "q"):
                    if isinstance(c.get(k), int):
                        constrained.add(c[k])
                if "param" in c:
                    expr = model.get(c["param"], c.get("value"))
                    if is_literal(expr) and (show_all or num(expr) != 0):
                        rows.append(f"constraint {c['id']} {c['type']} = {expr}")
            for i, p in enumerate(sk.get("points", [])):
                if p["id"] == "origin":
                    continue
                ex = p.get("exprs", {})
                for axis, val in zip("xy", p["pos"]):
                    if axis in ex or (not p.get("fixed") and i in constrained):
                        continue
                    if show_all or abs(val) > 1e-9:
                        rows.append(f"point {p['id']}.{axis} = {val:g}")
            for c in sk.get("curves", []):
                walk({k: v for k, v in c.items() if k not in ("id",)}, f"curve {c['id']}", rows, not show_all)
        walk({k: v for k, v in f.items() if k != "sketch"}, "", rows, not show_all)
        if rows:
            total += len(rows)
            print(f"\n[{f['id']}] {f.get('name')} ({f.get('type')})")
            for r in rows:
                print("   ", r)
    print(f"\n{total} literal values")


if __name__ == "__main__":
    main()
