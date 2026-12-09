#!/usr/bin/env bash
quickshell -p "${XDG_CONFIG_HOME:-$HOME/.config}/quickshell/spotfire" kill 2>/dev/null || pkill -x quickshell || true
