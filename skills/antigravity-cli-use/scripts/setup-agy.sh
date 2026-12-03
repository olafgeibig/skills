#!/usr/bin/env bash
# Wires Antigravity CLI (agy) to a canonical personal skills directory and
# the TurboVault MCP server. Idempotent: safe to re-run to update paths/config.
#
# Why plugin + symlink: `agy plugin install` copies the plugin and rejects
# symlinks pointing outside it. Installing with a placeholder skill and then
# replacing the copied skills/ dir with a symlink lets agy load live edits
# without reinstalling. Only TurboVault is registered here; do not import all
# Hermes MCP servers blindly when work/machine MCPs must stay isolated.

set -euo pipefail

SKILLS_DIR=""
TURBOVAULT_BIN=""
TURBOVAULT_CONFIG=""
TURBOVAULT_PROFILE="production"
CACHE_DIR="${HOME}/.cache/agy-turbovault"
NO_CONFIRM_DESTRUCTIVE="false"

PLUGIN_NAME="hermes-skills"
SRC_DIR="${HERMES_HOME:-$HOME/.hermes}/agy-plugins/$PLUGIN_NAME"
INSTALLED_DIR="$HOME/.gemini/config/plugins/$PLUGIN_NAME"
MCP_NAME="turbovault"

usage() {
  cat <<'EOF'
Usage:
  setup-agy.sh --skills-dir <DIR> --turbovault-bin <BIN> [OPTIONS]

Required:
  --skills-dir <DIR>         Path to canonical personal skills directory
  --turbovault-bin <BIN>     Path to the turbovault executable

Optional:
  --turbovault-config <YAML> Path to TurboVault YAML config (--config <YAML>)
  --turbovault-profile <P>   TurboVault profile (default: production)
  --cache-dir <DIR>          Isolated XDG_CACHE_HOME for agy's turbovault
                             (default: $HOME/.cache/agy-turbovault)
  --no-confirm-destructive   Pass --no-confirm-destructive to turbovault
  -h, --help                 Show this help and exit
EOF
}

die() {
  echo "ERROR: $*" >&2
  exit 1
}

need_arg() {
  [ $# -ge 2 ] && [ -n "$2" ] || die "missing value for $1"
}

while [ $# -gt 0 ]; do
  case "$1" in
    --skills-dir)
      need_arg "$@"
      SKILLS_DIR="$2"
      shift 2
      ;;
    --skills-dir=*)
      SKILLS_DIR="${1#*=}"
      [ -n "$SKILLS_DIR" ] || die "missing value for --skills-dir"
      shift
      ;;
    --turbovault-bin)
      need_arg "$@"
      TURBOVAULT_BIN="$2"
      shift 2
      ;;
    --turbovault-bin=*)
      TURBOVAULT_BIN="${1#*=}"
      [ -n "$TURBOVAULT_BIN" ] || die "missing value for --turbovault-bin"
      shift
      ;;
    --turbovault-config)
      need_arg "$@"
      TURBOVAULT_CONFIG="$2"
      shift 2
      ;;
    --turbovault-config=*)
      TURBOVAULT_CONFIG="${1#*=}"
      [ -n "$TURBOVAULT_CONFIG" ] || die "missing value for --turbovault-config"
      shift
      ;;
    --turbovault-profile)
      need_arg "$@"
      TURBOVAULT_PROFILE="$2"
      shift 2
      ;;
    --turbovault-profile=*)
      TURBOVAULT_PROFILE="${1#*=}"
      [ -n "$TURBOVAULT_PROFILE" ] || die "missing value for --turbovault-profile"
      shift
      ;;
    --cache-dir)
      need_arg "$@"
      CACHE_DIR="$2"
      shift 2
      ;;
    --cache-dir=*)
      CACHE_DIR="${1#*=}"
      [ -n "$CACHE_DIR" ] || die "missing value for --cache-dir"
      shift
      ;;
    --no-confirm-destructive)
      NO_CONFIRM_DESTRUCTIVE="true"
      shift
      ;;
    -h|--help)
      usage
      exit 0
      ;;
    *)
      usage >&2
      die "unknown or unexpected argument: $1"
      ;;
  esac
done

[ -n "$SKILLS_DIR" ] || { usage >&2; die "--skills-dir is required"; }
[ -n "$TURBOVAULT_BIN" ] || { usage >&2; die "--turbovault-bin is required"; }

command -v agy >/dev/null || die "agy not found in PATH"
[ -d "$SKILLS_DIR" ] || die "skills directory not found: $SKILLS_DIR"
[ -x "$TURBOVAULT_BIN" ] || die "turbovault binary not found or not executable: $TURBOVAULT_BIN"

SKILLS_DIR="$(cd "$SKILLS_DIR" && pwd -P)"
TURBOVAULT_BIN="$(cd "$(dirname "$TURBOVAULT_BIN")" && pwd -P)/$(basename "$TURBOVAULT_BIN")"

if [ -n "$TURBOVAULT_CONFIG" ]; then
  [ -f "$TURBOVAULT_CONFIG" ] || die "turbovault config not found: $TURBOVAULT_CONFIG"
  TURBOVAULT_CONFIG="$(cd "$(dirname "$TURBOVAULT_CONFIG")" && pwd -P)/$(basename "$TURBOVAULT_CONFIG")"
fi

mkdir -p "$CACHE_DIR"
CACHE_DIR="$(cd "$CACHE_DIR" && pwd -P)"

# --- 1. Plugin source (manifest + placeholder; skills come via symlink) -------
mkdir -p "$SRC_DIR/skills/.placeholder"
cat > "$SRC_DIR/plugin.json" <<EOF
{
  "name": "$PLUGIN_NAME",
  "version": "1.0.0",
  "description": "Canonical personal Hermes skills"
}
EOF
if [ ! -f "$SRC_DIR/skills/.placeholder/SKILL.md" ]; then
  cat > "$SRC_DIR/skills/.placeholder/SKILL.md" <<'EOF'
---
name: placeholder
description: Replaced by a symlink to the canonical skills directory after install.
---
# Placeholder
EOF
fi

# --- 2. Install plugin if absent ---------------------------------------------
if agy plugin list 2>/dev/null | grep -qE "(^|- )$PLUGIN_NAME([[:space:]]|$)"; then
  echo "Plugin $PLUGIN_NAME: already installed"
else
  echo "Plugin $PLUGIN_NAME: installing ..."
  agy plugin install "$SRC_DIR" >/dev/null
fi

# --- 3. Point skills/ symlink at canonical skills directory ------------------
if [ -L "$INSTALLED_DIR/skills" ]; then
  current="$(readlink "$INSTALLED_DIR/skills")"
  if [ "$current" = "$SKILLS_DIR" ]; then
    echo "Symlink: ok -> $SKILLS_DIR"
  else
    echo "Symlink: updating $current -> $SKILLS_DIR"
    ln -sfn "$SKILLS_DIR" "$INSTALLED_DIR/skills"
  fi
else
  rm -rf "$INSTALLED_DIR/skills"
  ln -sfn "$SKILLS_DIR" "$INSTALLED_DIR/skills"
  echo "Symlink: set -> $SKILLS_DIR"
fi

# --- 4. Register / update TurboVault MCP only --------------------------------
TV_ARGS=("--profile" "$TURBOVAULT_PROFILE")
if [ -n "$TURBOVAULT_CONFIG" ]; then
  TV_ARGS+=("--config" "$TURBOVAULT_CONFIG")
fi
if [ "$NO_CONFIRM_DESTRUCTIVE" = "true" ]; then
  TV_ARGS+=("--no-confirm-destructive")
fi

agy mcp add --env "XDG_CACHE_HOME=$CACHE_DIR" "$MCP_NAME" -- "$TURBOVAULT_BIN" "${TV_ARGS[@]}" >/dev/null
echo "MCP $MCP_NAME: configured ($TURBOVAULT_BIN ${TV_ARGS[*]}, XDG_CACHE_HOME=$CACHE_DIR)"

# --- 5. Status ---------------------------------------------------------------
echo
echo "Skills in plugin: $(agy plugin validate "$INSTALLED_DIR" --json 2>/dev/null \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["components"]["skills"])' 2>/dev/null || echo '?')"
agy plugin list
agy mcp list
