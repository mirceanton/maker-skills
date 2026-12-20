---
name: modelhub
description: "Use to resume a project from ModelHub or upload an approved milestone to it."
version: 1.0.1
author: maker
license: MIT
metadata:
  hermes:
    tags: [modelhub, library, versioning]
---

# ModelHub

Conventions, upload/download contract and the file-type allowlist: `docs/modelhub.md`.

- One model per project; one version per **approved** milestone, never per iteration.
- Milestone = `.sc`, STEP, STL, 3MF for each part + renders + README.md.
- Ask the user before every write (create, upload, tag, project, pin) and show what will go up.
- Never delete, purge or sync the library unasked; never write to the NFS library mount.

## Upload

1. Mint: `modelhub_create_model_upload_url` (new) or `modelhub_create_upload_url {id, message}`.
2. `python3 .agents/skills/modelhub/scripts/mh_upload.py "<url>" [--title T --tag t] [--message M] files...`
3. Exit 2 = ModelHub skipped files (extension not allowed): tell the user which ones.
4. Verify with `modelhub_get_model`.

## Resume

`modelhub_get_model` → `modelhub_get_download_url {id, path}` → `curl -fsSL -o models/<p>/<file> "<url>"`.
