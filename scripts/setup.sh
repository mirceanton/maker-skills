#!/usr/bin/env bash
# One-time (and upgrade) setup of the maker profile's tools, scoped to the profile.
# Run from the workspace clone inside the Hermes pod:  scripts/setup.sh
# Installs solidcraft-cli with mise under $HERMES_HOME, links it into $HERMES_HOME/bin and sets
# SOLIDCRAFT_CLI in the profile .env (Hermes does not put the profile bin/ on PATH).
set -euo pipefail
SOLIDCRAFT_VERSION="${SOLIDCRAFT_VERSION:-0.68.0}"
home="${HERMES_HOME:?run inside the Hermes maker profile (HERMES_HOME is unset)}"
case "$(uname -s)-$(uname -m)" in
  Linux-x86_64) asset="solidcraft-cli-${SOLIDCRAFT_VERSION}-linux-x86_64.tar.gz" ;;
  Linux-aarch64) asset="solidcraft-cli-${SOLIDCRAFT_VERSION}-linux-aarch64.tar.gz" ;;
  *) echo "unsupported platform; on macOS use /Applications/SolidCraft.app" >&2; exit 1 ;;
esac
export MISE_DATA_DIR="$home/.local/share/mise" MISE_CONFIG_DIR="$home/.config/mise" MISE_CACHE_DIR="$home/.cache/mise"
mkdir -p "$MISE_CONFIG_DIR/conf.d" "$home/bin"
cat > "$MISE_CONFIG_DIR/conf.d/solidcraft.toml" <<TOML
[tools]
"github:tangency-labs/solidcraft" = { version = "${SOLIDCRAFT_VERSION}", asset_pattern = "${asset}" }
TOML
mise install --yes
cli="$(mise which solidcraft-cli)"
ln -sfn "$cli" "$home/bin/solidcraft-cli"
"$cli" --version
# Expose the path to the agent's processes (profile .env; not a secret, never committed).
touch "$home/.env"
grep -q '^SOLIDCRAFT_CLI=' "$home/.env" || echo "SOLIDCRAFT_CLI=$home/bin/solidcraft-cli" >> "$home/.env"
echo "SOLIDCRAFT_CLI=$home/bin/solidcraft-cli"
