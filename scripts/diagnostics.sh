#!/usr/bin/env bash
# Prints environment info to paste back when reporting issues.
echo "== quickshell"; quickshell --version 2>&1 || echo "not found"
echo "== session"; echo "XDG_SESSION_TYPE=${XDG_SESSION_TYPE:-?} HYPRLAND=${HYPRLAND_INSTANCE_SIGNATURE:+set}"
echo "== python"; python3 --version
echo "== backend (live, 2 frames)"
python3 "$(dirname "$0")/../services/spotfire_backend.py" --mode live --count 2 --interval 0.5 | tail -1
echo "== fonts"; fc-list | grep -ciE "JetBrains Mono|Inter|Bahnschrift" || true
