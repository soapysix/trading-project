#!/bin/bash
# Installs the vestbot service as a per-user launchd agent (macOS). Paper profile only.
# Also installs the daily ten-system paper run (09:17 local time).
# Usage: deploy/install_launchd.sh [install|uninstall]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
PY="${VESTBOT_PYTHON:-$ROOT/.venv/bin/python}"
PLIST="$HOME/Library/LaunchAgents/com.vestbot.daemon.plist"
PLIST2="$HOME/Library/LaunchAgents/com.vestbot.platform.plist"
TARGET="gui/$(id -u)"
if [[ "${1:-install}" == "uninstall" ]]; then
  launchctl bootout "$TARGET/com.vestbot.daemon" 2>/dev/null || true
  launchctl bootout "$TARGET/com.vestbot.platform" 2>/dev/null || true
  rm -f "$PLIST" "$PLIST2"; echo "uninstalled"; exit 0
fi
[[ "$(uname)" == "Darwin" ]] || { echo "launchd is macOS only"; exit 1; }
[[ -x "$PY" ]] || { echo "python not found at $PY (create the venv or set VESTBOT_PYTHON)"; exit 1; }
mkdir -p "$ROOT/var" "$HOME/Library/LaunchAgents"
sed -e "s|__PYTHON__|$PY|g" -e "s|__ROOT__|$ROOT|g" "$ROOT/deploy/com.vestbot.daemon.plist.template" > "$PLIST"
launchctl bootout "$TARGET/com.vestbot.daemon" 2>/dev/null || true
launchctl bootstrap "$TARGET" "$PLIST"
sed -e "s|__PYTHON__|$PY|g" -e "s|__ROOT__|$ROOT|g" "$ROOT/deploy/com.vestbot.platform.plist.template" > "$PLIST2"
launchctl bootout "$TARGET/com.vestbot.platform" 2>/dev/null || true
launchctl bootstrap "$TARGET" "$PLIST2"
echo "installed. It starts at login and restarts if it exits. Check with: bot health"
