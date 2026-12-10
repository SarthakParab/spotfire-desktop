#!/usr/bin/env bash
# Usage: launch.sh [sim|live] [scenario]
# Arguments override config/settings.json; with no arguments settings.json decides.
set -euo pipefail
[[ -n "${1:-}" ]] && export SPOTFIRE_MODE="$1"
[[ -n "${2:-}" ]] && export SPOTFIRE_SCENARIO="$2"
DIR="${XDG_CONFIG_HOME:-$HOME/.config}/quickshell/spotfire"
[[ -d "$DIR" ]] || DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec quickshell -p "$DIR"
