#!/usr/bin/env python3
"""Measure a SolidCraft design and compare it with expected numbers. Exit 1 on any mismatch.

    sc_expect.py design.sc --volume 19079.96 [--bbox xmin ymin zmin xmax ymax zmax] [--bodies 1]
    sc_expect.py design.sc --expect expectations.json --stage stage2
    sc_expect.py measure.json --volume ...        (an `eval --json-out` result instead of a .sc)

An expectations.json stage is {"volume_mm3": V, "bbox": {"min": [...], "max": [...]}, "bodies": N}.
Volume is compared with --rtol (default 1e-4), bbox with --atol mm (default 0.01). The report
(expected, actual, pass/fail per check) prints as JSON so it can be kept as evidence.

The CLI is found as $SOLIDCRAFT_CLI, then `solidcraft-cli` on PATH, then $HERMES_HOME/bin, then
the macOS app bundle.
"""
import argparse
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

MAC_APP = "/Applications/SolidCraft.app/Contents/MacOS/solidcraft-cli"


def cli():
    home_bin = os.path.join(os.environ.get("HERMES_HOME", "/nonexistent"), "bin", "solidcraft-cli")
    for c in (os.environ.get("SOLIDCRAFT_CLI"), shutil.which("solidcraft-cli"), home_bin, MAC_APP):
        if c and Path(c).exists():
            return c
    sys.exit("solidcraft-cli not found: set SOLIDCRAFT_CLI or put it on PATH")


def measure(path):
    if path.suffix == ".json":
        return json.loads(path.read_text())
    with tempfile.TemporaryDirectory() as tmp:
        out = Path(tmp) / "measure.json"
        subprocess.run([cli(), "eval", str(path), "--json-out", str(out), "--quiet"], check=True)
        return json.loads(out.read_text())


def solids(m):
    bodies = m.get("bodies", [])
    return [b for b in bodies if b.get("volume_mm3", 0) > 0 and b.get("visible", True) is not False]


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("design", type=Path)
    p.add_argument("--volume", type=float)
    p.add_argument("--bbox", type=float, nargs=6)
    p.add_argument("--bodies", type=int)
    p.add_argument("--expect", type=Path, help="expectations.json")
    p.add_argument("--stage", help="stage key inside --expect")
    p.add_argument("--rtol", type=float, default=1e-4)
    p.add_argument("--atol", type=float, default=0.01)
    a = p.parse_args()

    want = {}
    if a.expect:
        want = json.loads(a.expect.read_text())[a.stage]
    if a.volume is not None:
        want["volume_mm3"] = a.volume
    if a.bbox:
        want["bbox"] = {"min": a.bbox[:3], "max": a.bbox[3:]}
    if a.bodies is not None:
        want["bodies"] = a.bodies

    bodies = solids(measure(a.design))
    vol = sum(b["volume_mm3"] for b in bodies)
    lo = [min(b["bbox"]["min"][i] for b in bodies) for i in range(3)] if bodies else None
    hi = [max(b["bbox"]["max"][i] for b in bodies) for i in range(3)] if bodies else None
    checks = {"closed": {"actual": all(b.get("closed", True) for b in bodies), "ok": None}}
    checks["closed"]["ok"] = checks["closed"]["actual"]
    if "volume_mm3" in want:
        checks["volume_mm3"] = {"expected": want["volume_mm3"], "actual": vol,
                                "ok": math.isclose(vol, want["volume_mm3"], rel_tol=a.rtol)}
    if "bbox" in want and bodies:
        ok = all(abs(x - y) <= a.atol for x, y in zip(lo + hi, want["bbox"]["min"] + want["bbox"]["max"]))
        checks["bbox"] = {"expected": want["bbox"], "actual": {"min": lo, "max": hi}, "ok": ok}
    if "bodies" in want:
        checks["bodies"] = {"expected": want["bodies"], "actual": len(bodies), "ok": len(bodies) == want["bodies"]}
    report = {"design": str(a.design), "stage": a.stage, "ok": all(c["ok"] for c in checks.values()),
              "checks": checks}
    print(json.dumps(report, indent=2))
    sys.exit(0 if report["ok"] else 1)


if __name__ == "__main__":
    main()
