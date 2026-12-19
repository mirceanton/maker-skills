#!/usr/bin/env python3
"""Helpers for editing a SolidCraft .sc design at the document.json level, then rebuilding it.

A .sc file is a zip of container.json, document.json and cache/. A zip holding only container.json
and document.json opens fine: SolidCraft rebuilds the cache from the feature list. So a patch script
can load the document, rewrite expressions or append features, write a cache-less .sc, and let
`rebuild()` open and save it through the MCP server (which also measures every body).
"""
import json
import os
import subprocess
import sys
import tempfile
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
CONTAINER = {"format": "solidcraft-container/1"}


def load(sc_path):
    return json.loads(zipfile.ZipFile(sc_path).read("document.json"))


def user_params(doc):
    return {p["name"]: p for p in doc["params"] if not p.get("model")}


def set_param(doc, name, expr, unit="mm"):
    """Add a user parameter, or change its expression if it exists."""
    p = user_params(doc).get(name)
    if p:
        p["expr"] = expr
        return
    doc["params"].append({"expr": expr, "model": False, "name": name, "unit": unit})


def feature(doc, name):
    hits = [f for f in doc["features"] if f.get("name") == name]
    if len(hits) != 1:
        raise KeyError(f"{len(hits)} features named {name!r}")
    return hits[0]


def add_feature(doc, f, before=None):
    """Append a feature (or insert it before the feature named `before`), giving it a fresh id."""
    f = dict(f)
    f["id"] = doc["next_id"]
    doc["next_id"] += 1
    f.setdefault("suppressed", False)
    if before is None:
        doc["features"].append(f)
    else:
        i = doc["features"].index(feature(doc, before))
        doc["features"].insert(i, f)
    return f


def write_bare(doc, out_path):
    """Write a .sc holding only the document; SolidCraft rebuilds the cache on open."""
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("container.json", json.dumps(CONTAINER))
        z.writestr("document.json", json.dumps(doc, indent=1))


def rebuild(bare_path, out_path, extra_calls=()):
    """Open the cache-less .sc headless, measure it, run any extra calls, and save it to out_path."""
    folder = os.path.dirname(os.path.abspath(out_path))
    calls = [{"tool": "open", "args": {"path": os.path.abspath(bare_path)}, "max": 4000},
             {"tool": "measure", "args": {}, "max": 20000},
             *extra_calls,
             {"tool": "save", "args": {"path": os.path.abspath(out_path)}}]
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as t:
        json.dump(calls, t)
    subprocess.run([sys.executable, "-I", os.path.join(HERE, "sc_client.py"), t.name, folder], check=True)
    os.unlink(t.name)
