#!/usr/bin/env bash
# Verbindet Antigravity (agy) mit Olafs kanonischem Skill-Verzeichnis und MCP-Servern.
# Idempotent: mehrfaches Ausführen ist unschädlich.
#
#   setup-agy.sh [SKILLS_DIR]
#
# Warum dieser Umweg: `agy plugin install` KOPIERT das Plugin und lehnt Symlinks
# ab, die aus dem Plugin-Verzeichnis herauszeigen. Eine Kopie würde bei jeder
# Skill-Änderung veralten. Deshalb: Plugin normal installieren, danach den
# kopierten skills/-Ordner durch einen Symlink auf das kanonische Verzeichnis
# ersetzen. Der Loader folgt dem Symlink zur Laufzeit (verifiziert: ein neu
# angelegter Skill erscheint ohne Reinstall).

set -euo pipefail

SKILLS_DIR="${1:-$HOME/work/agent-skills/personal/skills/skills}"
PLUGIN_NAME="hermes-skills"
SRC_DIR="$HOME/.hermes/agy-plugins/$PLUGIN_NAME"
INSTALLED_DIR="$HOME/.gemini/config/plugins/$PLUGIN_NAME"
MCP_NAME="turbovault"
MCP_BIN="$HOME/.local/bin/turbovault"

die() { echo "FEHLER: $*" >&2; exit 1; }

command -v agy >/dev/null || die "agy nicht im PATH"
[ -d "$SKILLS_DIR" ] || die "Skill-Verzeichnis fehlt: $SKILLS_DIR"

# --- 1. Plugin-Quelle (nur Manifest, die Skills kommen per Symlink) ------------
mkdir -p "$SRC_DIR/skills/.placeholder"
if [ ! -f "$SRC_DIR/plugin.json" ]; then
  cat > "$SRC_DIR/plugin.json" <<EOF
{
  "name": "$PLUGIN_NAME",
  "version": "1.0.0",
  "description": "Kanonische Hermes-Skills aus $SKILLS_DIR"
}
EOF
fi
# install braucht mindestens eine Komponente, sonst ist nichts zu installieren
if [ ! -f "$SRC_DIR/skills/.placeholder/SKILL.md" ]; then
  cat > "$SRC_DIR/skills/.placeholder/SKILL.md" <<'EOF'
---
name: placeholder
description: Wird nach der Installation durch einen Symlink ersetzt.
---
# Platzhalter
EOF
fi

# --- 2. Plugin installieren, falls nicht vorhanden ---------------------------
if agy plugin list 2>/dev/null | grep -q "^- $PLUGIN_NAME "; then
  echo "Plugin $PLUGIN_NAME: bereits installiert"
else
  echo "Plugin $PLUGIN_NAME: installiere ..."
  agy plugin install "$SRC_DIR" >/dev/null
fi

# --- 3. skills/ auf das kanonische Verzeichnis umbiegen ----------------------
if [ -L "$INSTALLED_DIR/skills" ]; then
  current="$(readlink "$INSTALLED_DIR/skills")"
  if [ "$current" = "$SKILLS_DIR" ]; then
    echo "Symlink: korrekt -> $SKILLS_DIR"
  else
    echo "Symlink: zeigt auf $current, korrigiere ..."
    ln -sfn "$SKILLS_DIR" "$INSTALLED_DIR/skills"
  fi
else
  rm -rf "$INSTALLED_DIR/skills"
  ln -sfn "$SKILLS_DIR" "$INSTALLED_DIR/skills"
  echo "Symlink: gesetzt -> $SKILLS_DIR"
fi

# --- 4. MCP-Server registrieren ---------------------------------------------
if agy mcp list 2>/dev/null | grep -q "^$MCP_NAME "; then
  echo "MCP $MCP_NAME: bereits konfiguriert"
else
  [ -x "$MCP_BIN" ] || die "turbovault-Binary fehlt: $MCP_BIN"
  agy mcp add "$MCP_NAME" -- "$MCP_BIN" --profile production >/dev/null
  echo "MCP $MCP_NAME: hinzugefügt"
fi

# --- 5. Status ---------------------------------------------------------------
echo
echo "Skills im Plugin: $(agy plugin validate "$INSTALLED_DIR" --json 2>/dev/null \
  | python3 -c 'import json,sys; print(json.load(sys.stdin)["components"]["skills"])' 2>/dev/null || echo '?')"
agy plugin list
agy mcp list
