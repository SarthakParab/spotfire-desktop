#!/usr/bin/env bash
# Usage: launch.sh [sim|live] [scenario]   (defaults: sim normal)
set -euo pipefail
export SPOTFIRE_MODE="${1:-sim}" SPOTFIRE_SCENARIO="${2:-normal}"
DIR="${XDG_CONFIG_HOME:-$HOME/.config}/quickshell/spotfire"
[[ -d "$DIR" ]] || DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec quickshell -p "$DIR"
