#!/usr/bin/env python3
"""POST files to a ModelHub signed transfer URL and report what ModelHub actually kept.

    mh_upload.py URL [--title T] [--tag gridfinity]... [--source-url U] [--message M] FILE...

URL comes from modelhub_create_model_upload_url (new model: --title required) or
modelhub_create_upload_url (new version of an existing model; --message is the version message).
The signature in the URL is the only credential: no Authorization header is sent. URLs expire
after ~5 minutes — mint them right before calling this.

ModelHub keeps files by basename and silently skips extensions outside its allowlist. This prints
the JSON response and exits 2 when any file was skipped, so a skipped .sc or README is never
mistaken for a complete milestone.
"""
import argparse
import json
import mimetypes
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path


def multipart(fields, files):
    boundary = uuid.uuid4().hex
    out = bytearray()
    for name, value in fields:
        out += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n").encode()
    for path in files:
        ctype = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        out += (f"--{boundary}\r\nContent-Disposition: form-data; name=\"files\"; filename=\"{path.name}\"\r\n"
                f"Content-Type: {ctype}\r\n\r\n").encode()
        out += path.read_bytes() + b"\r\n"
    out += f"--{boundary}--\r\n".encode()
    return bytes(out), f"multipart/form-data; boundary={boundary}"


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("url")
    p.add_argument("files", nargs="+", type=Path)
    p.add_argument("--title")
    p.add_argument("--tag", action="append", default=[])
    p.add_argument("--source-url")
    p.add_argument("--message")
    a = p.parse_args()

    names = [f.name for f in a.files]
    dupes = {n for n in names if names.count(n) > 1}
    if dupes:
        sys.exit(f"duplicate basenames (ModelHub flattens paths): {sorted(dupes)}")
    fields = []
    if a.title:
        fields.append(("title", a.title))  # must precede the files
    fields += [("tags", t) for t in a.tag]
    if a.source_url:
        fields.append(("sourceUrl", a.source_url))
    if a.message:
        fields.append(("message", a.message))
    body, ctype = multipart(fields, a.files)
    req = urllib.request.Request(a.url, data=body, method="POST", headers={"Content-Type": ctype})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            resp = json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        print(e.read().decode(errors="replace"))
        sys.exit(f"HTTP {e.code}")
    print(json.dumps(resp, indent=2))
    skipped = resp.get("skippedFiles") or []
    if skipped:
        print(f"WARNING: ModelHub skipped {skipped} (extension not allowed) — tell the user.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
