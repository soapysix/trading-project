#!/bin/bash
# Installs the vestbot service as a per-user launchd agent (macOS). Paper profile only.
# Usage: deploy/install_launchd.sh [install|uninstall]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PY="${VESTBOT_PYTHON:-$ROOT/.venv/bin/python}"
PLIST="$HOME/Library/LaunchAgents/com.vestbot.daemon.plist"
TARGET="gui/$(id -u)"
if [[ "${1:-install}" == "uninstall" ]]; then
  launchctl bootout "$TARGET/com.vestbot.daemon" 2>/dev/null || true
  rm -f "$PLIST"; echo "uninstalled"; exit 0
fi
[[ "$(uname)" == "Darwin" ]] || { echo "launchd is macOS only"; exit 1; }
[[ -x "$PY" ]] || { echo "python not found at $PY (create the venv or set VESTBOT_PYTHON)"; exit 1; }
mkdir -p "$ROOT/var" "$HOME/Library/LaunchAgents"
sed -e "s|__PYTHON__|$PY|g" -e "s|__ROOT__|$ROOT|g" "$ROOT/deploy/com.vestbot.daemon.plist.template" > "$PLIST"
launchctl bootout "$TARGET/com.vestbot.daemon" 2>/dev/null || true
launchctl bootstrap "$TARGET" "$PLIST"
echo "installed. It starts at login and restarts if it exits. Check with: bot health"
