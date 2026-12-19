"""Load exported STL/3MF meshes and compute independent checks (stdlib only).

Imported by validate_mesh.py and check_pockets.py; usable on its own:
    from meshlib import load_mesh, weld, topology, ray_z
"""
import math
import struct
import xml.etree.ElementTree as ET
import zipfile
from collections import Counter, defaultdict
from pathlib import Path

NS = {"m": "http://schemas.microsoft.com/3dmanufacturing/core/2015/02"}
PROD = "{http://schemas.microsoft.com/3dmanufacturing/production/2015/06}path"
IDENTITY = [1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0]


def _xf(p, t):
    x, y, z = p
    return (x * t[0] + y * t[3] + z * t[6] + t[9], x * t[1] + y * t[4] + z * t[7] + t[10],
            x * t[2] + y * t[5] + z * t[8] + t[11])


def _load_stl(path):
    b = path.read_bytes()
    vs, ts = [], []
    n = struct.unpack_from("<I", b, 80)[0] if len(b) >= 84 else -1
    if len(b) == 84 + 50 * n:  # binary
        for i in range(n):
            r = struct.unpack_from("<12fH", b, 84 + 50 * i)
            j = len(vs)
            vs += [r[3:6], r[6:9], r[9:12]]
            ts.append((j, j + 1, j + 2))
        return vs, ts, "millimeter (assumed: STL has no unit)"
    for line in b.decode("ascii", "replace").splitlines():  # ASCII STL
        w = line.split()
        if w[:1] == ["vertex"]:
            vs.append(tuple(float(v) for v in w[1:4]))
            if len(vs) % 3 == 0:
                ts.append((len(vs) - 3, len(vs) - 2, len(vs) - 1))
    return vs, ts, "millimeter (assumed: STL has no unit)"


def _load_3mf(path):
    """Every build item, following component references (Bambu/Orca split objects into files)."""
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:
            raise ValueError("corrupt 3MF archive")
        docs = {}

        def doc(name):
            if name not in docs:
                docs[name] = ET.fromstring(z.read(name))
            return docs[name]

        def resource(name, oid, chain, vs, ts):
            ob = next(o for o in doc(name).findall("m:resources/m:object", NS) if o.attrib["id"] == oid)
            mesh = ob.find("m:mesh", NS)
            if mesh is not None:
                base = len(vs)
                pts = [tuple(float(v.attrib[k]) for k in "xyz") for v in mesh.findall("m:vertices/m:vertex", NS)]
                for t in chain:
                    pts = [_xf(p, t) for p in pts]
                vs += pts
                ts += [tuple(base + int(t.attrib[k]) for k in ("v1", "v2", "v3"))
                       for t in mesh.findall("m:triangles/m:triangle", NS)]
                return
            for c in ob.findall("m:components/m:component", NS):
                child = c.attrib.get(PROD, "/" + name).lstrip("/")
                t = [float(v) for v in c.attrib.get("transform", " ".join(map(str, IDENTITY))).split()]
                resource(child, c.attrib["objectid"], [t] + chain, vs, ts)

        model = doc("3D/3dmodel.model")
        vs, ts = [], []
        for item in model.findall("m:build/m:item", NS):
            t = [float(v) for v in item.attrib.get("transform", " ".join(map(str, IDENTITY))).split()]
            resource("3D/3dmodel.model", item.attrib["objectid"], [t], vs, ts)
        return vs, ts, model.attrib.get("unit", "millimeter")


def load_mesh(path, recenter=False):
    """Return (vertices, triangles, unit). recenter: XY-center on the bbox and drop to z=0, which
    undoes a slicer re-centering an imported part on its plate."""
    path = Path(path)
    vs, ts, unit = _load_stl(path) if path.suffix.lower() == ".stl" else _load_3mf(path)
    if recenter and vs:
        x0 = (min(v[0] for v in vs) + max(v[0] for v in vs)) / 2
        y0 = (min(v[1] for v in vs) + max(v[1] for v in vs)) / 2
        z0 = min(v[2] for v in vs)
        vs = [(x - x0, y - y0, z - z0) for x, y, z in vs]
    return vs, ts, unit


def weld(vs, ts, tol=1e-4):
    """Merge coincident vertices (STL repeats them per triangle). Returns (points, triangles)."""
    digits = max(0, round(-math.log10(tol)))
    index, points, ids = {}, [], []
    for p in vs:
        key = tuple(round(c, digits) for c in p)
        if key not in index:
            index[key] = len(points)
            points.append(p)
        ids.append(index[key])
    return points, [tuple(ids[i] for i in t) for t in ts]


def topology(points, tris):
    """Manifold/orientation/component/volume report for a welded mesh."""
    edges, winding, adj = Counter(), Counter(), defaultdict(set)
    volume, degenerate = 0.0, 0
    for a, b, c in tris:
        if len({a, b, c}) != 3:
            degenerate += 1
            continue
        A, B, C = points[a], points[b], points[c]
        volume += (A[0] * (B[1] * C[2] - B[2] * C[1]) + A[1] * (B[2] * C[0] - B[0] * C[2])
                   + A[2] * (B[0] * C[1] - B[1] * C[0])) / 6
        for u, v in ((a, b), (b, c), (c, a)):
            e = (min(u, v), max(u, v))
            edges[e] += 1
            winding[e] += 1 if u < v else -1
            adj[u].add(v)
            adj[v].add(u)
    unseen, components = set(adj), 0
    while unseen:
        components += 1
        stack = [unseen.pop()]
        while stack:
            for v in adj[stack.pop()]:
                if v in unseen:
                    unseen.remove(v)
                    stack.append(v)
    lo = [min(p[i] for p in points) for i in range(3)]
    hi = [max(p[i] for p in points) for i in range(3)]
    return {
        "triangles": len(tris), "vertices": len(points), "components": components,
        "degenerate_triangles": degenerate,
        "open_or_nonmanifold_edges": sum(n != 2 for n in edges.values()),
        "inconsistent_winding_edges": sum(w != 0 for n, w in zip(edges.values(), winding.values()) if n == 2),
        "volume_mm3": volume, "bbox": {"min": lo, "max": hi},
        "size_mm": [h - l for l, h in zip(lo, hi)],
    }


def boundary_loops_at(points, tris, z, tol=1e-3):
    """Boundary loops of the faces lying flat at height z (e.g. the top face: 1 outer + N mouths)."""
    edges = Counter()
    for t in tris:
        if all(abs(points[k][2] - z) < tol for k in t) and len(set(t)) == 3:
            a, b, c = t
            for u, v in ((a, b), (b, c), (c, a)):
                edges[(min(u, v), max(u, v))] += 1
    adj = defaultdict(set)
    for (u, v), n in edges.items():
        if n == 1:
            adj[u].add(v)
            adj[v].add(u)
    unseen, loops = set(adj), 0
    while unseen:
        loops += 1
        stack = [unseen.pop()]
        while stack:
            for v in adj[stack.pop()]:
                if v in unseen:
                    unseen.remove(v)
                    stack.append(v)
    return loops


def ray_z(points, tris, x, y):
    """Sorted distinct z where a vertical line through (x, y) crosses the mesh."""
    hits = set()
    for a, b, c in tris:
        A, B, C = points[a], points[b], points[c]
        den = (B[1] - C[1]) * (A[0] - C[0]) + (C[0] - B[0]) * (A[1] - C[1])
        if abs(den) < 1e-12:
            continue
        u = ((B[1] - C[1]) * (x - C[0]) + (C[0] - B[0]) * (y - C[1])) / den
        v = ((C[1] - A[1]) * (x - C[0]) + (A[0] - C[0]) * (y - C[1])) / den
        w = 1 - u - v
        if min(u, v, w) >= -1e-9:
            hits.add(round(u * A[2] + v * B[2] + w * C[2], 4))
    return sorted(hits)
