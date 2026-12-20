#!/usr/bin/env python3
"""Emit staged SolidCraft command scripts + analytic expectations for a plain Gridfinity bin.

    gridfinity_bin.py --cells 2x1 [--height 45] [--profile clearance|nominal]
                      [--scoop front|none] [--coupon] --out models/<project>/cad

Writes into --out:
    stage1-body.commands.json    body envelope, exterior R4 corners, one male foot per cell, joined
    stage2-cavity.commands.json  open-top pocket + inner corner fillets
    stage3-scoop.commands.json   half-round front finger scoop (only with --scoop front)
    coupon.commands.json         one-cell male-foot fit coupon (only with --coupon)
    expectations.json            volume + bbox after every stage, from closed-form geometry

Build and check each stage (see the gridfinity skill):
    solidcraft-cli run stage1-body.commands.json --save bin.sc
    solidcraft-cli run stage2-cavity.commands.json --in bin.sc --save bin.sc
    sc_expect.py bin.sc --expect expectations.json --stage stage2

This is the plain-bin baseline (no lips, no text, no magnets). Item pockets, dividers and
label recesses are added on top of the saved .sc as further stages.
"""
import argparse
import json
import math
from pathlib import Path

PITCH = 42.0
SLIDE = 0.25  # per-side clearance of the bin body inside its grid footprint

# Male foot sections (z, square size, corner radius), bottom to top. The waist runs straight
# between the 2nd and 3rd section. "nominal" mirrors the verified female socket; "clearance"
# is the community clearance profile — preferred until a printed coupon settles the fit.
PROFILES = {
    "nominal": [(0.0, 36.3, 1.15), (0.7, 37.7, 1.85), (2.5, 37.7, 1.85), (4.65, 42.0, 4.0)],
    "clearance": [(0.0, 35.6, 0.8), (0.8, 37.2, 1.6), (2.6, 37.2, 1.6), (4.75, 41.5, 3.75)],
}
OVERRUN = 1.0  # waist-sized core extruded from the foot top into the body, so the join is solid


def step(_cmd, **params):
    return {"command": _cmd, "params": params}


def rrect(name, cx, cy, z, size, radius):
    return [
        step("sketch.create", name=name,
             plane={"origin": [cx, cy, z], "x_dir": [1, 0, 0], "y_dir": [0, 1, 0]}),
        step("sketch.draw.dimensioned", command="sketch.rectangle.rounded",
             params={"p0": [-size / 2, -size / 2], "p1": [size / 2, size / 2], "radius": radius},
             as_drawn=True, locate=True),
        step("sketch.finish"),
    ]


def foot(body, cx, cy, prof):
    (z0, s0, r0), (z1, s1, r1), (z2, s2, r2), (z3, s3, r3) = prof
    n = body
    cmds = rrect(f"{n} tip", cx, cy, z0, s0, r0) + rrect(f"{n} waist", cx, cy, z1, s1, r1)
    cmds.append(step("solid.loft", sections=[{"sketch": f"{n} tip"}, {"sketch": f"{n} waist"}],
                     operation="new", body_name=n, name=f"{n} lower lead-in"))
    cmds += rrect(f"{n} shoulder", cx, cy, z2, s2, r2) + rrect(f"{n} mouth", cx, cy, z3, s3, r3)
    cmds += rrect(f"{n} core", cx, cy, z3, s1, r1)
    cmds += [
        step("solid.extrude", sketch=f"{n} waist", distance=z2 - z1, operation="join",
             targets=[n], name=f"{n} straight waist"),
        step("solid.loft", sections=[{"sketch": f"{n} shoulder"}, {"sketch": f"{n} mouth"}],
             operation="join", targets=[n], name=f"{n} upper lead-in"),
        step("solid.extrude", sketch=f"{n} core", distance=OVERRUN, operation="join",
             targets=[n], name=f"{n} core overrun"),
    ]
    return cmds


def rrect_area(s, r):
    return s * s - (4 - math.pi) * r * r


def loft_volume(sa, ra, sb, rb, h):
    """Exact for a linear loft between rounded squares (area is quadratic in height: Simpson)."""
    return h * (rrect_area(sa, ra) + rrect_area(sb, rb) + 4 * rrect_area((sa + sb) / 2, (ra + rb) / 2)) / 6


def foot_volume(prof):
    """Foot volume below its top face (the core overrun sits inside the body, so it adds nothing)."""
    (z0, s0, r0), (z1, s1, r1), (z2, s2, r2), (z3, s3, r3) = prof
    return (loft_volume(s0, r0, s1, r1, z1 - z0) + rrect_area(s1, r1) * (z2 - z1)
            + loft_volume(s2, r2, s3, r3, z3 - z2))


def corner_waste(r, h):
    return 4 * (r * r - math.pi * r * r / 4) * h


def build(a):
    nx, ny = a.nx, a.ny
    prof = PROFILES[a.profile]
    foot_h = prof[-1][0]
    H, wall, floor = a.height, a.wall, a.floor
    wx, wy = PITCH * nx - 2 * SLIDE, PITCH * ny - 2 * SLIDE
    body_h = H - foot_h
    cav_z0 = foot_h + floor
    cwx, cwy = wx - 2 * wall, wy - 2 * wall
    assert cav_z0 > foot_h + OVERRUN, "floor must clear the foot core overrun"

    cells = [((i - (nx - 1) / 2) * PITCH, (j - (ny - 1) / 2) * PITCH) for j in range(ny) for i in range(nx)]
    feet = [f"Foot {k + 1}" for k in range(len(cells))]

    stage1 = [
        step("parameters.add", name="H_total", expression=f"{H} mm", unit="mm", favorite=True,
             comment="Foot bottom (z=0) to rim."),
        step("parameters.add", name="wall", expression=f"{wall} mm", unit="mm", favorite=True,
             comment="Wall thickness."),
        step("solid.box", length=wx, width=wy, height="H_total - " + str(foot_h),
             center=[0, 0, f"{foot_h} + (H_total - {foot_h}) / 2"], operation="new",
             body_name="Bin", name="Bin body envelope"),
        step("solid.fillet", body="Bin", radius=a.r_out, name=f"Exterior vertical corners R{a.r_out:g}",
             edges=[[sx * wx / 2, sy * wy / 2, foot_h + body_h / 2] for sx in (1, -1) for sy in (1, -1)]),
    ]
    for name, (cx, cy) in zip(feet, cells):
        stage1 += foot(name, cx, cy, prof)
    stage1.append(step("solid.combine", target="Bin", tools=feet, operation="join",
                       keep_tools=False, name="Join gridfinity feet"))

    stage2 = [
        step("solid.box", name="Pocket cavity", corner=[-cwx / 2, -cwy / 2, cav_z0],
             length=cwx, width=cwy, height=H + 1 - cav_z0, operation="cut", targets=["Bin"]),
        step("solid.fillet", body="Bin", radius=a.r_in, name=f"Pocket inner corners R{a.r_in:g}",
             edges=[[sx * cwx / 2, sy * cwy / 2, (cav_z0 + H) / 2] for sx in (1, -1) for sy in (1, -1)]),
    ]

    v_body = wx * wy * body_h - corner_waste(a.r_out, body_h)
    v1 = v_body + len(cells) * foot_volume(prof)
    v2 = v1 - cwx * cwy * (H - cav_z0) + corner_waste(a.r_in, H - cav_z0)
    half = [max(wx, PITCH * nx - PITCH + prof[-1][1]) / 2, max(wy, PITCH * ny - PITCH + prof[-1][1]) / 2]
    bbox = {"min": [-half[0], -half[1], 0.0], "max": [half[0], half[1], H]}
    expect = {
        "params": vars(a) | {"foot_profile": prof, "body_mm": [wx, wy], "cavity_mm": [cwx, cwy],
                             "cavity_floor_z": cav_z0},
        "stage1": {"volume_mm3": v1, "bbox": bbox, "bodies": 1},
        "stage2": {"volume_mm3": v2, "bbox": bbox, "bodies": 1},
    }
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    stages = [("stage1-body", stage1), ("stage2-cavity", stage2)]

    if a.scoop == "front":
        r, zc = a.scoop_r, H - 4.0
        cap = zc + r - H  # height of the circle segment above the rim (air, removes nothing)
        assert 0 < cap < r and zc - r > cav_z0 and r + a.r_in < cwx / 2, "scoop does not fit this bin"
        a_cap = r * r * math.acos((r - cap) / r) - (r - cap) * math.sqrt(2 * r * cap - cap * cap)
        stages.append(("stage3-scoop", [
            step("solid.cylinder", radius=r, height=8, base=[0, -wy / 2 - 4, zc], axis="Y",
                 operation="cut", targets=["Bin"], name="Front finger scoop"),
        ]))
        expect["stage3"] = {"volume_mm3": v2 - (math.pi * r * r - a_cap) * wall, "bbox": bbox, "bodies": 1}

    if a.coupon:
        plate_h, grip_r = 5.35, 8.0
        cw = PITCH - 2 * SLIDE
        coupon = [
            step("solid.box", length=cw, width=cw, height=plate_h, center=[0, 0, foot_h + plate_h / 2],
                 operation="new", body_name="Coupon", name="Coupon plate"),
            step("solid.fillet", body="Coupon", radius=a.r_out, name="Coupon corners",
                 edges=[[sx * cw / 2, sy * cw / 2, foot_h + plate_h / 2] for sx in (1, -1) for sy in (1, -1)]),
        ] + foot("Coupon foot", 0, 0, prof) + [
            step("solid.combine", target="Coupon", tools=["Coupon foot"], operation="join",
                 keep_tools=False, name="Join coupon foot"),
            step("solid.cylinder", radius=grip_r, height=plate_h + 2, base=[0, 0, foot_h - 0.5], axis="Z",
                 operation="cut", targets=["Coupon"], name="Grip hole"),
        ]
        stages.append(("coupon", coupon))
        ch = max(cw, prof[-1][1]) / 2
        expect["coupon"] = {
            "volume_mm3": cw * cw * plate_h - corner_waste(a.r_out, plate_h) + foot_volume(prof)
            - math.pi * grip_r ** 2 * (plate_h + 0.5),
            "bbox": {"min": [-ch, -ch, 0.0], "max": [ch, ch, foot_h + plate_h]}, "bodies": 1,
        }

    for name, cmds in stages:
        (out / f"{name}.commands.json").write_text(json.dumps({"commands": cmds}, indent=1) + "\n")
    (out / "expectations.json").write_text(json.dumps(expect, indent=2) + "\n")
    return expect


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cells", default="1x1", help="grid cells as XxY, e.g. 3x2")
    p.add_argument("--height", type=float, default=45.0, help="foot bottom to rim, mm (default 45)")
    p.add_argument("--wall", type=float, default=1.6)
    p.add_argument("--floor", type=float, default=1.6, help="pocket floor above the foot top")
    p.add_argument("--r-out", type=float, default=4.0, help="exterior vertical corner radius")
    p.add_argument("--r-in", type=float, default=2.4, help="pocket inner corner radius")
    p.add_argument("--profile", choices=sorted(PROFILES), default="clearance")
    p.add_argument("--scoop", choices=["front", "none"], default="front")
    p.add_argument("--scoop-r", type=float, default=6.0)
    p.add_argument("--coupon", action="store_true", help="also emit a one-cell male-foot fit coupon")
    p.add_argument("--out", required=True)
    a = p.parse_args()
    a.nx, a.ny = (int(v) for v in a.cells.lower().split("x"))
    print(json.dumps({k: v for k, v in build(a).items() if k != "params"}, indent=2))


if __name__ == "__main__":
    main()
