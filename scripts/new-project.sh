#!/usr/bin/env bash
# Scaffold models/<project>/ (gitignored working dir) with the standard layout and a README stub.
#   scripts/new-project.sh billy-gridfinity
set -euo pipefail
slug="${1:?usage: new-project.sh <project-slug>}"
[[ "$slug" =~ ^[a-z0-9][a-z0-9-]*$ ]] || { echo "slug must be lowercase a-z0-9-" >&2; exit 1; }
root="$(cd "$(dirname "$0")/.." && pwd)/models/$slug"
if [[ -e "$root" ]]; then echo "$root already exists"; exit 0; fi
mkdir -p "$root"/{cad,export,renders,evidence}
cat > "$root/README.md" <<MD
# ${slug}

What it is and what it holds.

- ModelHub model: _(not uploaded yet)_
- Material: _(ask the user)_ · Printer: Bambu Lab P2S, 0.4 mm nozzle
- Parts: _(file → purpose, quantity)_

## Dimensions and clearances

## Verification

_(sc_expect / validate_mesh / check_pockets results; evidence in evidence/)_

## Not verified

Physical fit, loads and slicing have not been tested unless stated here.
MD
echo "$root"
