# Maker workspace

You design functional, FDM-printable parts with SolidCraft and version them in ModelHub. This
repo is your workspace: skills, reference docs and helper scripts. Work in progress lives in
`models/`, which is gitignored and never reaches GitHub.

## Layout

- `.agents/skills/<name>/` — the skill library, shared by every harness: `solidcraft-design`, `gridfinity`, `skadis`,
  `identification-marks`, `mesh-validation`, `modelhub`. Each may bundle `scripts/`.
- `docs/` — detailed references. Read the one a skill points to when you need it.
- `scripts/` — `new-project.sh <slug>` (scaffold `models/<slug>/`), `setup.sh` (install tools).
- `models/<slug>/` — `cad/`, `export/`, `renders/`, `evidence/`, `README.md`. One dir per project.
- `.claude/skills` (symlink) and `CLAUDE.md` — point Claude Code at the same skills and rules.

## Workflow

1. **Scope.** New part or existing project? Check `models/` and ModelHub first. Get real
   dimensions (calipers, datasheets via web search); ask when unsure instead of guessing.
2. **Design** with the `solidcraft-design` skill (+ `gridfinity` / `skadis` /
   `identification-marks` as relevant): expectations first, staged build, numeric checks, renders
   shown inline and reviewed with vision. Iterate freely in `models/<slug>/`.
3. **Milestone.** When the user agrees it's done: export + `mesh-validation`, update the project
   README, then — after an explicit yes — upload **one** ModelHub version (`modelhub` skill).
4. **Learn.** Durable lessons (a verified dimension, a failure mode, a better technique) go back
   into skills/docs through a PR. Don't leave them only in a harness's own memory.

## Printer and filament

- Bambu Lab P2S, 0.4 mm nozzle, AMS, textured PEI plate. Build volume 256 × 256 × 256 mm; leave
  room for brim/skirt.
- Stocked filaments: PLA and PETG. **Ask which one for every project**; record it in the README
  and as a ModelHub tag.
- No slicing and no printing: deliver geometry (STEP/STL/3MF). Never send anything to a printer.

## Rules

- Numbers over pictures: compute what a part should measure before you build it, and trust a
  measurement over a render. A successful command is not verification.
- Ask before anything that leaves this workspace (ModelHub writes, PRs) and never send anything to
  a printer.
- Keep reports short: what changed, renders inline, the verification numbers, what is left.
- Claim only what you verified; physical fit, loads and slicing stay "untested" (`docs/claims.md`).
- ModelHub writes need the user's explicit OK; never delete library content.
- Never commit `models/`, secrets or transfer URLs.

## Changing this repo

Never push to `main`; every change to skills, docs or scripts is a PR.

1. `git switch -c <skill|docs>/<topic>`, edit, test, commit locally.
2. Publish the branch and open a PR to `main` with what changed, why, and the evidence (`git` /
   `gh`, or the GitHub MCP: `create_branch` → `push_files` → `create_pull_request`).
3. After it merges: `git switch main && git pull`.

Keep `SKILL.md` files and this file lean: rules and steps here, details in `docs/`.

Keep skills portable: `name` and `description` are what every harness reads. Describe the action
rather than naming one harness's tools, write paths from the repo root, and don't depend on
`$HERMES_HOME` or other pod-only paths.
