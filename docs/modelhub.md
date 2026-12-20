# ModelHub reference

ModelHub (`https://modelhub.home.mirceanton.com`) is the durable library: every model is a git
repo on the NAS, each upload a new version. The MCP (`ModelHub` in this profile, tools
`modelhub_*`) reads and writes it.

## Conventions

- **One model per project.** All printable parts of a build (bins, coupon, panels) are files of
  one model, named for the project (e.g. "Billy Gridfinity"). ModelHub projects (pinned model
  groups) are for print batches, not for organizing a design.
- One **version per approved milestone**, with a message saying what changed and why. Never one
  per iteration.
- Tags: the system (`gridfinity`, `skadis`, `rack`, …) and the material once chosen
  (`pla`, `petg`).
- Uploads are flat: ModelHub keeps basenames only, so file names must be unique across the
  model (`bin-2x1.stl`, `bin-2x1.step`, `coupon.stl`, `iso.png`, …).

## Milestone contents

From `models/<project>/`: editable `.sc`, STEP, STL, geometry-only 3MF (`--quality fine`) for
every part, final renders (PNG), and `README.md` (what it is, actual clearances, material,
assumptions, verification summary, what is unverified).

**Allowlist:** ModelHub keeps model files (`stl 3mf obj step stp`), images and PDFs
(`png jpg jpeg webp gif pdf`), and documents (`sc md`: downloadable, no preview). The `.sc` and
`README.md` are attachments, so they never become the primary file. Any other extension is
**skipped silently**: `mh_upload.py` exits 2 and names the skipped files; tell the user which
files did not make it, and keep them in `models/<project>/`.

## Upload (new model or new version)

1. Show the user what will be uploaded (files, title/tags or version message) and get an
   explicit yes. Approvals are not enforced by tooling in this profile; this rule is.
2. Mint a signed URL right before use (it expires after ~5 min):
   - new model: `modelhub_create_model_upload_url`
   - new version: `modelhub_create_upload_url {id, message}`
3. `python3 .agents/skills/modelhub/scripts/mh_upload.py "<url>" [--title T --tag t ...] [--message M] files...`
   (no Authorization header — the signature is the credential).
4. Confirm with `modelhub_get_model` (files + `gitLog`), and report the version.

Do not paste transfer URLs into chat, files or skills; they are short-lived credentials.

## Resume a project

1. `modelhub_list_models` / `modelhub_get_model` to find it and its latest version.
2. `modelhub_get_download_url {id, path}` per file → `curl -fsSL -o models/<project>/<file> "<url>"`.
3. Reopen the `.sc` with `--in`; if only STEP exists, import it (parametric history is lost — say
   so). Check `models/<project>/` first: the local copy may be newer than ModelHub.

## Never

- Delete models, files or projects, purge trash, or `sync_library` without being asked.
- Upload in-progress iterations.
- Write into the NFS library mount (`/Volumes/3D_Printing`) directly; it is read-only for this
  pod and bypasses versioning.
