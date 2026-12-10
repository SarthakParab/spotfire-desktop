#!/usr/bin/env bash
# Installs SPOTFIRE into ~/.config/quickshell/spotfire. Never touches Hyprland config.
set -euo pipefail
SRC="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DEST="${XDG_CONFIG_HOME:-$HOME/.config}/quickshell/spotfire"
NEED=(quickshell python)
MISSING=()
for p in "${NEED[@]}"; do pacman -Qi "$p" >/dev/null 2>&1 || MISSING+=("$p"); done
if ((${#MISSING[@]})); then
  echo "Missing packages: ${MISSING[*]}"
  echo "(quickshell may be in the AUR as quickshell-git, or in extra depending on date; verify with: pacman -Ss quickshell)"
  read -rp "Install via 'sudo pacman -S --needed' now? [y/N] " a
  [[ "$a" =~ ^[Yy]$ ]] && sudo pacman -S --needed "${MISSING[@]}" || { echo "Install them manually, then re-run."; exit 1; }
fi
if [[ -e "$DEST" ]]; then
  BK="$DEST.bak.$(date +%Y%m%d-%H%M%S)"; echo "Backing up existing install to $BK"; mv "$DEST" "$BK"
fi
mkdir -p "$DEST"
for item in shell.qml modules services config assets; do
  if [[ -e "$SRC/$item" ]]; then cp -r "$SRC/$item" "$DEST"/; fi
done
echo "Installed to $DEST. Run: $SRC/scripts/launch.sh"
